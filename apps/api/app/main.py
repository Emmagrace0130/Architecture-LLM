from contextlib import asynccontextmanager

from fastapi import Depends, FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.deps import require_user
from app.api.routes import (
    admin,
    auth,
    chat,
    code,
    compliance,
    conversations,
    floorplan,
    health,
    plans,
    projects,
    stripe_webhook,
)
from app.core.config import get_settings
from app.db.session import get_sessionmaker, init_db
from app.services.auth import bootstrap_user

settings = get_settings()


@asynccontextmanager
async def lifespan(app: FastAPI):
    await init_db()
    if settings.auth_bootstrap_email and settings.auth_bootstrap_password:
        async with get_sessionmaker()() as session:
            await bootstrap_user(
                session,
                settings.auth_bootstrap_email,
                settings.auth_bootstrap_password,
            )
    yield


app = FastAPI(title="Architecture AI API", version="0.1.0", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Open: health checks, login, and the Stripe webhook (Stripe calls this
# directly and authenticates via signature, not a user JWT).
app.include_router(health.router)
app.include_router(auth.router)
app.include_router(stripe_webhook.router)

# Everything else requires a valid token.
protected = [Depends(require_user)]
app.include_router(chat.router, dependencies=protected)
app.include_router(code.router, dependencies=protected)
app.include_router(admin.router, dependencies=protected)
app.include_router(floorplan.router, dependencies=protected)
app.include_router(compliance.router, dependencies=protected)
app.include_router(projects.router, dependencies=protected)
app.include_router(plans.router, dependencies=protected)
app.include_router(conversations.router, dependencies=protected)
