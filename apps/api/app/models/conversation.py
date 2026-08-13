import uuid
from datetime import datetime, timezone

from sqlalchemy import JSON, DateTime, ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base


def _uuid() -> str:
    return uuid.uuid4().hex


def _now() -> datetime:
    return datetime.now(timezone.utc)


class Conversation(Base):
    """The single evolving intake conversation for a project: raw message
    history + merged structured requirements + a pointer to whichever
    GeneratedPlan is currently 'live'. One row per project (1:1)."""

    __tablename__ = "conversations"

    id: Mapped[str] = mapped_column(String(32), primary_key=True, default=_uuid)
    project_id: Mapped[str] = mapped_column(
        ForeignKey("projects.id", ondelete="CASCADE"), unique=True, index=True
    )
    user_id: Mapped[str] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), index=True
    )

    # Raw transcript: list[{"role": "user"|"assistant", "content": str}].
    messages: Mapped[list] = mapped_column(JSON, default=list)

    # Accumulated/merged structured requirements (DesignRequirements shape).
    requirements: Mapped[dict] = mapped_column(JSON, default=dict)

    current_plan_id: Mapped[str | None] = mapped_column(
        ForeignKey("generated_plans.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )

    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_now)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=_now, onupdate=_now
    )
