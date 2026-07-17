from app.core.config import Settings
from app.llm.ollama_client import OllamaClient
from app.rag.vector_store import VectorStore
from app.schemas.code_chunk import RetrievedPassage


async def retrieve(
    query: str,
    settings: Settings,
    *,
    jurisdiction: str | None = None,
    code_family: str | None = None,
    top_k: int | None = None,
) -> list[RetrievedPassage]:
    client = OllamaClient(settings)
    try:
        vectors = await client.embed([query])
    finally:
        await client.aclose()

    store = VectorStore(settings)
    store.ensure_collection()
    return store.search(
        vectors[0],
        top_k=top_k or settings.retrieval_top_k,
        jurisdiction=jurisdiction,
        code_family=code_family,
    )
