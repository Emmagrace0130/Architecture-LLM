from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException, Response
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import require_user
from app.core.config import Settings, get_settings
from app.db.session import get_session
from app.floorplan.pdf import render_pdf
from app.models.plan import GeneratedPlan
from app.models.user import User
from app.schemas.plan import CheckoutSessionRead, GeneratePlanRequest, GeneratedPlanRead
from app.services import payments as payments_svc
from app.services import projects as projects_svc
from app.services.plan_generation import generate_plan_from_prompt

router = APIRouter(prefix="/api/v1/plans", tags=["plans"])


def _count_rooms(program: dict) -> tuple[int, int]:
    beds = baths = 0
    for space in program.get("spaces", []):
        key = f"{space.get('id', '')} {space.get('name', '')}".lower()
        count = space.get("count", 1) or 1
        if "bed" in key:
            beds += count
        elif "bath" in key:
            baths += count
    return beds, baths


def plan_to_read(plan: GeneratedPlan) -> GeneratedPlanRead:
    return GeneratedPlanRead(
        id=plan.id,
        project_id=plan.project_id,
        prompt=plan.prompt,
        brief=plan.brief,
        program=plan.program,
        adjacency=plan.adjacency,
        validation=plan.validation,
        compliance=plan.compliance,
        svg_watermarked=plan.svg_watermarked,
        svg_clean=plan.svg_clean if plan.unlocked else None,
        unlocked=plan.unlocked,
        price_cents=plan.price_cents,
        currency=plan.currency,
        created_at=plan.created_at,
    )


async def _get_owned_plan_or_404(
    session: AsyncSession, plan_id: str, user: User
) -> GeneratedPlan:
    result = await session.execute(
        select(GeneratedPlan).where(GeneratedPlan.id == plan_id)
    )
    plan = result.scalar_one_or_none()
    if plan is None:
        raise HTTPException(status_code=404, detail="Plan not found")
    if plan.user_id != user.id:
        raise HTTPException(status_code=403, detail="Not your plan")
    return plan


@router.get("", response_model=list[GeneratedPlanRead])
async def list_plans(
    session: AsyncSession = Depends(get_session),
    user: User = Depends(require_user),
) -> list[GeneratedPlanRead]:
    result = await session.execute(
        select(GeneratedPlan)
        .where(GeneratedPlan.user_id == user.id)
        .order_by(GeneratedPlan.created_at.desc())
    )
    return [plan_to_read(plan) for plan in result.scalars().all()]


@router.post("", response_model=GeneratedPlanRead, status_code=201)
async def generate_plan(
    data: GeneratePlanRequest,
    session: AsyncSession = Depends(get_session),
    settings: Settings = Depends(get_settings),
    user: User = Depends(require_user),
) -> GeneratedPlanRead:
    project = await projects_svc.get_project(session, data.project_id)
    if project is None:
        raise HTTPException(status_code=404, detail="Project not found")
    plan = await generate_plan_from_prompt(
        session, user=user, project=project, prompt=data.prompt, settings=settings
    )
    return plan_to_read(plan)


@router.get("/{plan_id}", response_model=GeneratedPlanRead)
async def get_plan(
    plan_id: str,
    session_id: str | None = None,
    session: AsyncSession = Depends(get_session),
    settings: Settings = Depends(get_settings),
    user: User = Depends(require_user),
) -> GeneratedPlanRead:
    plan = await _get_owned_plan_or_404(session, plan_id, user)

    # Just back from Stripe Checkout: self-heal instead of waiting on the
    # webhook, since local/dev environments may not have it configured.
    if session_id and not plan.unlocked and settings.stripe_secret_key:
        checkout_session = await payments_svc.retrieve_checkout_session(
            session_id, settings
        )
        if checkout_session.payment_status == "paid":
            plan.unlocked = True
            plan.stripe_payment_intent_id = checkout_session.payment_intent
            plan.unlocked_at = datetime.now(timezone.utc)
            await session.commit()
            await session.refresh(plan)

    return plan_to_read(plan)


@router.post("/{plan_id}/checkout", response_model=CheckoutSessionRead)
async def checkout(
    plan_id: str,
    session: AsyncSession = Depends(get_session),
    settings: Settings = Depends(get_settings),
    user: User = Depends(require_user),
) -> CheckoutSessionRead:
    plan = await _get_owned_plan_or_404(session, plan_id, user)
    if plan.unlocked:
        raise HTTPException(status_code=409, detail="Plan is already unlocked")
    if not settings.stripe_secret_key:
        raise HTTPException(status_code=400, detail="Stripe is not configured")

    checkout_session = await payments_svc.create_checkout_session(plan, settings)
    plan.stripe_checkout_session_id = checkout_session.id
    await session.commit()
    return CheckoutSessionRead(
        checkout_url=checkout_session.url, session_id=checkout_session.id
    )


@router.get("/{plan_id}/pdf")
async def get_plan_pdf(
    plan_id: str,
    session: AsyncSession = Depends(get_session),
    user: User = Depends(require_user),
) -> Response:
    plan = await _get_owned_plan_or_404(session, plan_id, user)
    if not plan.unlocked:
        raise HTTPException(status_code=402, detail="Unlock this plan to download a PDF")

    beds, baths = _count_rooms(plan.program)
    pdf_bytes = render_pdf(
        plan.svg_clean,
        project_name=plan.brief.get("project_name", "BAUMHAUS Plan"),
        sqft=plan.brief.get("target_area_sf"),
        beds=beds,
        baths=baths,
        stories=plan.brief.get("stories", 1),
    )
    return Response(
        content=pdf_bytes,
        media_type="application/pdf",
        headers={"Content-Disposition": f'attachment; filename="baumhaus-plan-{plan.id[:8]}.pdf"'},
    )
