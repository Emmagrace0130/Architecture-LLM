from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class ProjectCreate(BaseModel):
    name: str
    jurisdiction: str | None = None
    building_type: str | None = None
    stories: int = 1
    target_area_sf: float | None = None
    brief: dict = Field(default_factory=dict)


class ProjectUpdate(BaseModel):
    name: str | None = None
    jurisdiction: str | None = None
    building_type: str | None = None
    stories: int | None = None
    target_area_sf: float | None = None
    brief: dict | None = None


class ArtifactCreate(BaseModel):
    kind: str  # program | adjacency | layout | compliance
    data: dict
    note: str | None = None


class ArtifactRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    project_id: str
    kind: str
    data: dict
    note: str | None = None
    created_at: datetime


class ProjectRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    name: str
    jurisdiction: str | None = None
    building_type: str | None = None
    stories: int
    target_area_sf: float | None = None
    brief: dict
    created_at: datetime
    updated_at: datetime


class ProjectDetail(ProjectRead):
    artifacts: list[ArtifactRead] = Field(default_factory=list)
