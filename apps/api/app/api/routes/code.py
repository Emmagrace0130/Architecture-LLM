from fastapi import APIRouter, Depends

from app.core.config import Settings, get_settings
from app.rag.answer import answer_code_question
from app.rag.retriever import retrieve
from app.schemas.code_chunk import (
    CodeAnswerRequest,
    CodeAnswerResponse,
    CodeSearchRequest,
    CodeSearchResponse,
)

router = APIRouter(prefix="/api/v1/code", tags=["code"])


@router.post("/search", response_model=CodeSearchResponse)
async def code_search(
    request: CodeSearchRequest, settings: Settings = Depends(get_settings)
) -> CodeSearchResponse:
    passages = await retrieve(
        request.query,
        settings,
        jurisdiction=request.jurisdiction,
        code_family=request.code_family,
        top_k=request.top_k,
    )
    return CodeSearchResponse(query=request.query, passages=passages)


@router.post("/answer", response_model=CodeAnswerResponse)
async def code_answer(
    request: CodeAnswerRequest, settings: Settings = Depends(get_settings)
) -> CodeAnswerResponse:
    return await answer_code_question(
        request.query,
        settings,
        jurisdiction=request.jurisdiction,
        code_family=request.code_family,
        top_k=request.top_k,
    )
