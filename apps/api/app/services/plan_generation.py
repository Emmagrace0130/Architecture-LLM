from sqlalchemy.ext.asyncio import AsyncSession

from app.compliance.engine import evaluate
from app.core.config import Settings
from app.floorplan.generate import (
    extract_brief_from_prompt,
    generate_adjacency,
    generate_space_program,
)
from app.floorplan.solver import solve_layout
from app.floorplan.svg import render_svg
from app.floorplan.validate import validate_layout
from app.models.plan import GeneratedPlan
from app.models.project import Project
from app.models.user import User
from app.schemas.floorplan import DesignRequirements, ProjectBrief

WATERMARK_TEXT = "BAUMHAUS"


async def generate_plan_from_brief(
    session: AsyncSession,
    *,
    user: User,
    project: Project,
    brief: ProjectBrief,
    prompt: str,
    settings: Settings,
    conversation_id: str | None = None,
) -> GeneratedPlan:
    program = await generate_space_program(brief, settings)
    try:
        adjacency = await generate_adjacency(brief, program, settings)
    except Exception:
        # Adjacency is a nice-to-have hint for the solver; tolerate LLM
        # failure here the same way FloorPlanPage.tsx does client-side.
        adjacency = None

    geometry = solve_layout(program, aspect_ratio=1.5)
    validation = validate_layout(geometry, program)
    compliance = evaluate(brief, program, geometry)

    svg_clean = render_svg(geometry)
    svg_watermarked = render_svg(geometry, watermark=WATERMARK_TEXT)

    plan = GeneratedPlan(
        user_id=user.id,
        project_id=project.id,
        conversation_id=conversation_id,
        prompt=prompt,
        brief=brief.model_dump(),
        program=program.model_dump(),
        adjacency=adjacency.model_dump() if adjacency else None,
        geometry=geometry.model_dump(),
        validation=validation.model_dump(),
        compliance=compliance.model_dump(),
        svg_clean=svg_clean,
        svg_watermarked=svg_watermarked,
        price_cents=settings.stripe_price_usd_cents,
    )
    session.add(plan)
    await session.commit()
    await session.refresh(plan)
    return plan


async def generate_plan_from_prompt(
    session: AsyncSession,
    *,
    user: User,
    project: Project,
    prompt: str,
    settings: Settings,
) -> GeneratedPlan:
    known_facts = {
        "project_name": project.name,
        "jurisdiction": project.jurisdiction,
        "building_type": project.building_type,
        "stories": project.stories,
        "target_area_sf": project.target_area_sf,
    }
    brief = await extract_brief_from_prompt(prompt, settings, known_facts=known_facts)
    return await generate_plan_from_brief(
        session, user=user, project=project, brief=brief, prompt=prompt, settings=settings
    )


async def generate_plan_from_requirements(
    session: AsyncSession,
    *,
    user: User,
    project: Project,
    requirements: DesignRequirements,
    prompt: str,
    settings: Settings,
    conversation_id: str | None = None,
) -> GeneratedPlan:
    brief = requirements.to_brief()
    return await generate_plan_from_brief(
        session,
        user=user,
        project=project,
        brief=brief,
        prompt=prompt,
        settings=settings,
        conversation_id=conversation_id,
    )
