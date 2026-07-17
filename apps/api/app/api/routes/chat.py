from fastapi import APIRouter, Depends

from app.core.config import Settings, get_settings
from app.llm.ollama_client import OllamaClient
from app.schemas.chat import ChatRequest, ChatResponse

router = APIRouter(prefix="/api/v1/chat", tags=["chat"])


@router.post("/query", response_model=ChatResponse)
async def chat_query(
    request: ChatRequest, settings: Settings = Depends(get_settings)
) -> ChatResponse:
    client = OllamaClient(settings)
    try:
        model = request.model or settings.ollama_model
        content = await client.chat(
            messages=[m.model_dump() for m in request.messages], model=model
        )
        return ChatResponse(content=content, model=model)
    finally:
        await client.aclose()
