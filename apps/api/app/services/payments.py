import stripe

from app.core.config import Settings
from app.models.plan import GeneratedPlan


async def create_checkout_session(plan: GeneratedPlan, settings: Settings):
    stripe.api_key = settings.stripe_secret_key
    success_url = settings.stripe_success_url.replace("{plan_id}", plan.id)
    return await stripe.checkout.Session.create_async(
        mode="payment",
        line_items=[
            {
                "price_data": {
                    "currency": plan.currency,
                    "product_data": {
                        "name": f"BAUMHAUS floor plan unlock ({plan.id[:8]})",
                    },
                    "unit_amount": plan.price_cents,
                },
                "quantity": 1,
            }
        ],
        success_url=success_url,
        cancel_url=settings.stripe_cancel_url,
        metadata={"plan_id": plan.id, "user_id": plan.user_id},
    )


async def retrieve_checkout_session(session_id: str, settings: Settings):
    stripe.api_key = settings.stripe_secret_key
    return await stripe.checkout.Session.retrieve_async(session_id)
