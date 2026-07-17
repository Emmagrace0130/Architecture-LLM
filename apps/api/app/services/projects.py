from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models.project import Project, ProjectArtifact
from app.schemas.project import ArtifactCreate, ProjectCreate, ProjectUpdate


async def create_project(session: AsyncSession, data: ProjectCreate) -> Project:
    project = Project(
        name=data.name,
        jurisdiction=data.jurisdiction,
        building_type=data.building_type,
        stories=data.stories,
        target_area_sf=data.target_area_sf,
        brief=data.brief,
    )
    session.add(project)
    await session.commit()
    await session.refresh(project)
    return project


async def list_projects(session: AsyncSession) -> list[Project]:
    result = await session.execute(select(Project).order_by(Project.updated_at.desc()))
    return list(result.scalars().all())


async def get_project(
    session: AsyncSession, project_id: str, *, with_artifacts: bool = False
) -> Project | None:
    stmt = select(Project).where(Project.id == project_id)
    if with_artifacts:
        stmt = stmt.options(selectinload(Project.artifacts))
    result = await session.execute(stmt)
    return result.scalar_one_or_none()


async def update_project(
    session: AsyncSession, project: Project, data: ProjectUpdate
) -> Project:
    for field, value in data.model_dump(exclude_unset=True).items():
        setattr(project, field, value)
    await session.commit()
    await session.refresh(project)
    return project


async def delete_project(session: AsyncSession, project: Project) -> None:
    await session.delete(project)
    await session.commit()


async def add_artifact(
    session: AsyncSession, project_id: str, data: ArtifactCreate
) -> ProjectArtifact:
    artifact = ProjectArtifact(
        project_id=project_id, kind=data.kind, data=data.data, note=data.note
    )
    session.add(artifact)
    await session.commit()
    await session.refresh(artifact)
    return artifact


async def list_artifacts(
    session: AsyncSession, project_id: str, *, kind: str | None = None
) -> list[ProjectArtifact]:
    stmt = select(ProjectArtifact).where(ProjectArtifact.project_id == project_id)
    if kind:
        stmt = stmt.where(ProjectArtifact.kind == kind)
    stmt = stmt.order_by(ProjectArtifact.created_at.desc())
    result = await session.execute(stmt)
    return list(result.scalars().all())
