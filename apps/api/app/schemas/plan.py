from datetime import datetime

from pydantic import BaseModel, ConfigDict


class GeneratePlanRequest(BaseModel):
    prompt: str
    project_id: str


class GeneratedPlanRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    project_id: str | None = None
    prompt: str
    brief: dict
    program: dict
    adjacency: dict | None = None
    validation: dict
    compliance: dict
    svg_watermarked: str
    svg_clean: str | None = None
    unlocked: bool
    price_cents: int
    currency: str
    created_at: datetime


class CheckoutSessionRead(BaseModel):
    checkout_url: str
    session_id: str
