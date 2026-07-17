from app.core.config import Settings
from app.llm.ollama_client import OllamaClient
from app.rag.vector_store import VectorStore
from app.schemas.code_chunk import CodeChunk


async def ingest_chunks(chunks: list[CodeChunk], settings: Settings) -> int:
    """Embed chunks via Ollama and upsert them into the vector store."""
    if not chunks:
        return 0

    store = VectorStore(settings)
    store.ensure_collection()

    client = OllamaClient(settings)
    try:
        # Embed the section title + content so headings help retrieval.
        texts = [
            f"{c.title}\n{c.content}" if c.title else c.content for c in chunks
        ]
        vectors = await client.embed(texts)
    finally:
        await client.aclose()

    return store.upsert(chunks, vectors)
