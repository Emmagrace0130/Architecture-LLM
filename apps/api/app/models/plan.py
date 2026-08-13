import uuid
from datetime import datetime, timezone

from sqlalchemy import JSON, Boolean, DateTime, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base


def _uuid() -> str:
    return uuid.uuid4().hex


def _now() -> datetime:
    return datetime.now(timezone.utc)


class GeneratedPlan(Base):
    """A single chat-generated floor plan: an immutable, individually
    purchasable snapshot. Regenerating from a new prompt creates a new row —
    this one is never mutated except to flip `unlocked` after payment."""

    __tablename__ = "generated_plans"

    id: Mapped[str] = mapped_column(String(32), primary_key=True, default=_uuid)
    user_id: Mapped[str] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), index=True
    )
    project_id: Mapped[str | None] = mapped_column(
        ForeignKey("projects.id", ondelete="SET NULL"), nullable=True, index=True
    )
    # Not a DB-enforced FK: Conversation.current_plan_id already points the
    # other way (-> generated_plans.id), and SQLite can't create two tables
    # with a mutual FK cycle via a single create_all() pass. This column is
    # for traceability/filtering only.
    conversation_id: Mapped[str | None] = mapped_column(
        String(32), nullable=True, index=True
    )

    prompt: Mapped[str] = mapped_column(Text)
    brief: Mapped[dict] = mapped_column(JSON)
    program: Mapped[dict] = mapped_column(JSON)
    adjacency: Mapped[dict | None] = mapped_column(JSON, nullable=True)
    geometry: Mapped[dict] = mapped_column(JSON)
    validation: Mapped[dict] = mapped_column(JSON)
    compliance: Mapped[dict] = mapped_column(JSON)

    svg_clean: Mapped[str] = mapped_column(Text)
    svg_watermarked: Mapped[str] = mapped_column(Text)

    price_cents: Mapped[int] = mapped_column(Integer, default=1900)
    currency: Mapped[str] = mapped_column(String(3), default="usd")

    unlocked: Mapped[bool] = mapped_column(Boolean, default=False)
    stripe_checkout_session_id: Mapped[str | None] = mapped_column(
        String(120), nullable=True, index=True
    )
    stripe_payment_intent_id: Mapped[str | None] = mapped_column(
        String(120), nullable=True
    )

    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_now)
    unlocked_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )
