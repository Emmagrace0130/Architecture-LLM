from datetime import datetime, timezone

import stripe
from fastapi import APIRouter, Depends, HTTPException, Request
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import Settings, get_settings
from app.db.session import get_sessionmaker
from app.models.plan import GeneratedPlan

router = APIRouter(prefix="/api/v1/payments", tags=["payments"])


@router.post("/webhook")
async def stripe_webhook(
    request: Request, settings: Settings = Depends(get_settings)
):
    payload = await request.body()
    sig_header = request.headers.get("stripe-signature")
    if not settings.stripe_webhook_secret:
        raise HTTPException(status_code=400, detail="Stripe webhook is not configured")

    try:
        event = stripe.Webhook.construct_event(
            payload, sig_header, settings.stripe_webhook_secret
        )
    except (ValueError, stripe.SignatureVerificationError) as exc:
        raise HTTPException(status_code=400, detail="Invalid webhook payload") from exc

    if event["type"] == "checkout.session.completed":
        session_obj = event["data"]["object"]
        plan_id = (session_obj.get("metadata") or {}).get("plan_id")
        if plan_id:
            async with get_sessionmaker()() as db_session:
                await _unlock_plan(db_session, plan_id, session_obj.get("payment_intent"))

    return {"received": True}


async def _unlock_plan(
    session: AsyncSession, plan_id: str, payment_intent_id: str | None
) -> None:
    result = await session.execute(
        select(GeneratedPlan).where(GeneratedPlan.id == plan_id)
    )
    plan = result.scalar_one_or_none()
    if plan is None or plan.unlocked:
        return
    plan.unlocked = True
    plan.stripe_payment_intent_id = payment_intent_id
    plan.unlocked_at = datetime.now(timezone.utc)
    await session.commit()
