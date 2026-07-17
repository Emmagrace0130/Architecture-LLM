from fastapi import APIRouter, Depends
from pydantic import BaseModel

from app.core.config import Settings, get_settings
from app.rag.chunker import chunk_by_section
from app.rag.ingest import ingest_chunks

router = APIRouter(prefix="/api/v1/admin", tags=["admin"])


class IngestTextRequest(BaseModel):
    document_id: str
    text: str
    jurisdiction: str | None = None
    authority: str | None = None
    code_family: str | None = None
    code_edition: str | None = None
    effective_date: str | None = None
    source_url: str | None = None


class IngestResponse(BaseModel):
    document_id: str
    chunks_created: int
    chunks_ingested: int


@router.post("/documents/ingest-text", response_model=IngestResponse)
async def ingest_text(
    request: IngestTextRequest, settings: Settings = Depends(get_settings)
) -> IngestResponse:
    chunks = chunk_by_section(
        request.text,
        document_id=request.document_id,
        jurisdiction=request.jurisdiction,
        authority=request.authority,
        code_family=request.code_family,
        code_edition=request.code_edition,
        effective_date=request.effective_date,
        source_url=request.source_url,
    )
    ingested = await ingest_chunks(chunks, settings)
    return IngestResponse(
        document_id=request.document_id,
        chunks_created=len(chunks),
        chunks_ingested=ingested,
    )
