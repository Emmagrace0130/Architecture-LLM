from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_session
from app.schemas.project import (
    ArtifactCreate,
    ArtifactRead,
    ProjectCreate,
    ProjectDetail,
    ProjectRead,
    ProjectUpdate,
)
from app.services import projects as svc

router = APIRouter(prefix="/api/v1/projects", tags=["projects"])


async def _get_or_404(session: AsyncSession, project_id: str, *, with_artifacts=False):
    project = await svc.get_project(session, project_id, with_artifacts=with_artifacts)
    if project is None:
        raise HTTPException(status_code=404, detail="Project not found")
    return project


@router.post("", response_model=ProjectRead, status_code=201)
async def create_project(
    data: ProjectCreate, session: AsyncSession = Depends(get_session)
) -> ProjectRead:
    return await svc.create_project(session, data)


@router.get("", response_model=list[ProjectRead])
async def list_projects(session: AsyncSession = Depends(get_session)):
    return await svc.list_projects(session)


@router.get("/{project_id}", response_model=ProjectDetail)
async def get_project(project_id: str, session: AsyncSession = Depends(get_session)):
    return await _get_or_404(session, project_id, with_artifacts=True)


@router.patch("/{project_id}", response_model=ProjectRead)
async def update_project(
    project_id: str,
    data: ProjectUpdate,
    session: AsyncSession = Depends(get_session),
):
    project = await _get_or_404(session, project_id)
    return await svc.update_project(session, project, data)


@router.delete("/{project_id}", status_code=204)
async def delete_project(project_id: str, session: AsyncSession = Depends(get_session)):
    project = await _get_or_404(session, project_id)
    await svc.delete_project(session, project)


@router.post("/{project_id}/artifacts", response_model=ArtifactRead, status_code=201)
async def add_artifact(
    project_id: str,
    data: ArtifactCreate,
    session: AsyncSession = Depends(get_session),
):
    await _get_or_404(session, project_id)
    return await svc.add_artifact(session, project_id, data)


@router.get("/{project_id}/artifacts", response_model=list[ArtifactRead])
async def list_artifacts(
    project_id: str,
    kind: str | None = Query(default=None),
    session: AsyncSession = Depends(get_session),
):
    await _get_or_404(session, project_id)
    return await svc.list_artifacts(session, project_id, kind=kind)
