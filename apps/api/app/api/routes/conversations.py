from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import require_user
from app.api.routes.plans import plan_to_read
from app.core.config import Settings, get_settings
from app.db.session import get_session
from app.floorplan.generate import advance_conversation
from app.models.user import User
from app.schemas.conversation import (
    ConversationMessageRequest,
    ConversationRead,
    ConversationTurnRead,
)
from app.services import conversations as conversations_svc
from app.services import projects as projects_svc
from app.services.plan_generation import generate_plan_from_requirements

router = APIRouter(
    prefix="/api/v1/projects/{project_id}/conversation", tags=["conversation"]
)


async def _get_project_and_conversation(session, project_id: str, user: User):
    project = await projects_svc.get_project(session, project_id)
    if project is None:
        raise HTTPException(status_code=404, detail="Project not found")
    conversation = await conversations_svc.get_or_create(
        session, project=project, user=user
    )
    if conversation.user_id != user.id:
        raise HTTPException(status_code=403, detail="Not your conversation")
    return project, conversation


@router.get("", response_model=ConversationRead)
async def get_conversation(
    project_id: str,
    session: AsyncSession = Depends(get_session),
    user: User = Depends(require_user),
) -> ConversationRead:
    _, conversation = await _get_project_and_conversation(session, project_id, user)
    return ConversationRead(
        id=conversation.id,
        messages=conversation.messages,
        requirements=conversation.requirements,
        current_plan_id=conversation.current_plan_id,
    )


@router.post("/messages", response_model=ConversationTurnRead, status_code=201)
async def post_message(
    project_id: str,
    data: ConversationMessageRequest,
    session: AsyncSession = Depends(get_session),
    settings: Settings = Depends(get_settings),
    user: User = Depends(require_user),
) -> ConversationTurnRead:
    project, conversation = await _get_project_and_conversation(
        session, project_id, user
    )

    result = await advance_conversation(
        conversation.messages, conversation.requirements, data.message, settings
    )
    conversation.messages = [
        *conversation.messages,
        {"role": "user", "content": data.message},
        {"role": "assistant", "content": result.question or "(generated plan)"},
    ]
    conversation.requirements = result.requirements.model_dump()

    plan_read = None
    if result.action == "generate":
        plan = await generate_plan_from_requirements(
            session,
            user=user,
            project=project,
            requirements=result.requirements,
            prompt=data.message,
            settings=settings,
            conversation_id=conversation.id,
        )
        conversation.current_plan_id = plan.id
        plan_read = plan_to_read(plan)

    session.add(conversation)
    await session.commit()
    await session.refresh(conversation)

    return ConversationTurnRead(
        conversation_id=conversation.id,
        action=result.action,
        question=result.question,
        requirements=conversation.requirements,
        plan=plan_read,
    )
