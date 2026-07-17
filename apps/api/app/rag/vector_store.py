import hashlib
import uuid

from qdrant_client import QdrantClient
from qdrant_client.http import models as qm

from app.core.config import Settings
from app.schemas.code_chunk import CodeChunk, RetrievedPassage

# Stable namespace so re-ingesting the same document+section overwrites the
# same point (idempotent ingestion) rather than duplicating it.
_POINT_NAMESPACE = uuid.UUID("6f6b1d1e-3c2a-4a1b-9e8d-000000000002")


def text_hash(text: str) -> str:
    return "sha256:" + hashlib.sha256(text.encode("utf-8")).hexdigest()


class VectorStore:
    """Wraps Qdrant. Uses an embedded on-disk store locally, or a server
    when QDRANT_URL is set (Windows/Docker)."""

    def __init__(self, settings: Settings):
        if settings.qdrant_url:
            self._client = QdrantClient(url=settings.qdrant_url)
        else:
            self._client = QdrantClient(path=settings.qdrant_path)
        self._collection = settings.qdrant_collection
        self._dim = settings.embedding_dim

    def ensure_collection(self) -> None:
        if not self._client.collection_exists(self._collection):
            self._client.create_collection(
                collection_name=self._collection,
                vectors_config=qm.VectorParams(
                    size=self._dim, distance=qm.Distance.COSINE
                ),
            )

    def _point_id(self, chunk: CodeChunk) -> str:
        key = f"{chunk.document_id}:{chunk.section or ''}:{text_hash(chunk.content)}"
        return str(uuid.uuid5(_POINT_NAMESPACE, key))

    def upsert(self, chunks: list[CodeChunk], vectors: list[list[float]]) -> int:
        points = []
        for chunk, vector in zip(chunks, vectors, strict=True):
            payload = chunk.model_dump()
            payload["retrieved_text_hash"] = text_hash(chunk.content)
            points.append(
                qm.PointStruct(
                    id=self._point_id(chunk), vector=vector, payload=payload
                )
            )
        self._client.upsert(collection_name=self._collection, points=points)
        return len(points)

    def search(
        self,
        vector: list[float],
        *,
        top_k: int,
        jurisdiction: str | None = None,
        code_family: str | None = None,
        active_only: bool = True,
    ) -> list[RetrievedPassage]:
        must: list[qm.FieldCondition] = []
        if jurisdiction:
            must.append(
                qm.FieldCondition(
                    key="jurisdiction", match=qm.MatchValue(value=jurisdiction)
                )
            )
        if code_family:
            must.append(
                qm.FieldCondition(
                    key="code_family", match=qm.MatchValue(value=code_family)
                )
            )
        if active_only:
            # Reject superseded documents (spec section 10, step 7).
            must.append(
                qm.FieldCondition(key="status", match=qm.MatchValue(value="active"))
            )

        query_filter = qm.Filter(must=must) if must else None
        results = self._client.query_points(
            collection_name=self._collection,
            query=vector,
            limit=top_k,
            query_filter=query_filter,
            with_payload=True,
        ).points

        passages: list[RetrievedPassage] = []
        for r in results:
            payload = dict(r.payload or {})
            payload.pop("retrieved_text_hash", None)
            passages.append(
                RetrievedPassage(score=r.score, chunk=CodeChunk(**payload))
            )
        return passages
