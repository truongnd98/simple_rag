from app.domain.schemas.document import SearchResult
from app.domain.ports.vector_store import VectorStore
from app.services.embedding.embedder import EmbeddingService


class RetrieverService:
    def __init__(self, embedding_service: EmbeddingService, vector_store: VectorStore) -> None:
        self._embedding = embedding_service
        self._store = vector_store

    async def search(
        self,
        query: str,
        top_k: int = 5,
        department: str | None = None,
        classification: str | None = None,
    ) -> list[SearchResult]:
        vector = await self._embedding.embed_query(query)
        return await self.search_by_vector(vector, top_k, department, classification)

    async def search_by_vector(
        self,
        vector: list[float],
        top_k: int = 5,
        department: str | None = None,
        classification: str | None = None,
    ) -> list[SearchResult]:
        raw = await self._store.search(
            vector=vector,
            top_k=top_k,
            department=department,
            classification=classification,
        )
        return [
            SearchResult(
                chunk_id=str(r["id"]),
                doc_id=r["doc_id"],
                text=r["text"],
                score=r["score"],
            )
            for r in raw
        ]
