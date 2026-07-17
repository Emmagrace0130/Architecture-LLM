from fastapi import APIRouter, Depends

from app.core.config import Settings, get_settings
from app.llm.ollama_client import OllamaClient

router = APIRouter(tags=["health"])


@router.get("/healthz")
async def healthz():
    return {"status": "ok"}


@router.get("/healthz/llm")
async def healthz_llm(settings: Settings = Depends(get_settings)):
    client = OllamaClient(settings)
    try:
        models = await client.list_models()
        return {
            "status": "ok",
            "ollama_base_url": settings.ollama_base_url,
            "default_model": settings.ollama_model,
            "model_available": settings.ollama_model in models,
            "model_count": len(models),
        }
    finally:
        await client.aclose()
