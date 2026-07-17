from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.routes import admin, chat, code, compliance, floorplan, health
from app.core.config import get_settings

settings = get_settings()

app = FastAPI(title="Architecture AI API", version="0.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(health.router)
app.include_router(chat.router)
app.include_router(code.router)
app.include_router(admin.router)
app.include_router(floorplan.router)
app.include_router(compliance.router)
