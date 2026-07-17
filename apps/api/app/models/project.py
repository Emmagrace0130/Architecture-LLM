import uuid
from datetime import datetime, timezone

from sqlalchemy import JSON, DateTime, ForeignKey, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base


def _uuid() -> str:
    return uuid.uuid4().hex


def _now() -> datetime:
    return datetime.now(timezone.utc)


class Project(Base):
    __tablename__ = "projects"

    id: Mapped[str] = mapped_column(String(32), primary_key=True, default=_uuid)
    name: Mapped[str] = mapped_column(String(200))
    jurisdiction: Mapped[str | None] = mapped_column(String(200), nullable=True)
    building_type: Mapped[str | None] = mapped_column(String(200), nullable=True)
    stories: Mapped[int] = mapped_column(default=1)
    target_area_sf: Mapped[float | None] = mapped_column(nullable=True)
    # Full ProjectBrief (and any extra fields) kept as JSON.
    brief: Mapped[dict] = mapped_column(JSON, default=dict)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_now)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=_now, onupdate=_now
    )

    artifacts: Mapped[list["ProjectArtifact"]] = relationship(
        back_populates="project",
        cascade="all, delete-orphan",
        order_by="ProjectArtifact.created_at",
    )


class ProjectArtifact(Base):
    """A generated artifact for a project: program | adjacency | layout |
    compliance. Kept as JSON with history (one row per generation)."""

    __tablename__ = "project_artifacts"

    id: Mapped[str] = mapped_column(String(32), primary_key=True, default=_uuid)
    project_id: Mapped[str] = mapped_column(
        ForeignKey("projects.id", ondelete="CASCADE"), index=True
    )
    kind: Mapped[str] = mapped_column(String(40), index=True)
    data: Mapped[dict] = mapped_column(JSON)
    note: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_now)

    project: Mapped[Project] = relationship(back_populates="artifacts")
