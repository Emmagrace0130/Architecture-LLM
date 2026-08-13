from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.conversation import Conversation
from app.models.project import Project
from app.models.user import User


async def get_or_create(
    session: AsyncSession, *, project: Project, user: User
) -> Conversation:
    result = await session.execute(
        select(Conversation).where(Conversation.project_id == project.id)
    )
    conversation = result.scalar_one_or_none()
    if conversation is not None:
        return conversation

    initial_requirements = {
        "project_name": project.name,
        "jurisdiction": project.jurisdiction,
        "building_type": project.building_type,
        "stories": project.stories,
        "target_area_sf": project.target_area_sf,
    }
    initial_requirements = {k: v for k, v in initial_requirements.items() if v}
    conversation = Conversation(
        project_id=project.id, user_id=user.id, requirements=initial_requirements
    )
    session.add(conversation)
    await session.commit()
    await session.refresh(conversation)
    return conversation
