from typing import Literal

from pydantic import BaseModel

from app.schemas.plan import GeneratedPlanRead


class ConversationMessageRequest(BaseModel):
    message: str


class ConversationTurnRead(BaseModel):
    conversation_id: str
    action: Literal["ask", "generate"]
    question: str | None = None
    requirements: dict
    plan: GeneratedPlanRead | None = None


class ConversationRead(BaseModel):
    id: str
    messages: list[dict]
    requirements: dict
    current_plan_id: str | None = None
