import uuid

from qdrant_client import AsyncQdrantClient
from qdrant_client.models import Distance, FieldCondition, Filter, MatchValue, PointStruct, VectorParams

from app.core.config import settings
from app.domain.models.document import Chunk
from app.domain.ports.vector_store import VectorStore

# Namespace for deterministic UUID generation from chunk string IDs
_NS = uuid.UUID("6ba7b810-9dad-11d1-80b4-00c04fd430c8")


class QdrantStore(VectorStore):
    VECTOR_SIZE = 384  # all-MiniLM-L6-v2; update if switching models

    def __init__(self) -> None:
        self._client = AsyncQdrantClient(host=settings.qdrant_host, port=settings.qdrant_port)
        self.collection = settings.qdrant_collection

    async def ensure_collection(self) -> None:
        existing = await self._client.get_collections()
        names = [c.name for c in existing.collections]
        if self.collection not in names:
            await self._client.create_collection(
                self.collection,
                vectors_config=VectorParams(size=self.VECTOR_SIZE, distance=Distance.COSINE),
            )

    async def upsert(self, chunks: list[Chunk], vectors: list[list[float]]) -> None:
        points = [
            PointStruct(
                id=str(uuid.uuid5(_NS, chunk.id)),
                vector=vector,
                payload={
                    "chunk_id": chunk.id,
                    "doc_id": chunk.doc_id,
                    "text": chunk.text,
                    "order": chunk.order,
                    "department": chunk.department,
                    "classification": chunk.classification,
                    "tags": chunk.tags,
                    "embedding_model": settings.embedding_model,
                    "embedding_version": settings.embedding_version,
                },
            )
            for chunk, vector in zip(chunks, vectors)
        ]
        await self._client.upsert(collection_name=self.collection, points=points)

    async def search(
        self,
        vector: list[float],
        top_k: int = 5,
        department: str | None = None,
        classification: str | None = None,
    ) -> list[dict]:
        conditions = []
        if department:
            conditions.append(FieldCondition(key="department", match=MatchValue(value=department)))
        if classification:
            conditions.append(FieldCondition(key="classification", match=MatchValue(value=classification)))

        query_filter = Filter(must=conditions) if conditions else None

        response = await self._client.query_points(
            collection_name=self.collection,
            query=vector,
            query_filter=query_filter,
            limit=top_k,
            with_payload=True,
        )
        return [{"id": r.id, "score": r.score, **r.payload} for r in response.points]

    async def delete_by_doc(self, doc_id: str) -> None:
        from qdrant_client.models import FilterSelector
        await self._client.delete(
            collection_name=self.collection,
            points_selector=FilterSelector(
                filter=Filter(must=[FieldCondition(key="doc_id", match=MatchValue(value=doc_id))])
            ),
        )
