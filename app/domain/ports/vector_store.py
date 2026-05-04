from app.domain.models.document import Chunk


class VectorStore:
    async def ensure_collection(self) -> None:
        raise NotImplementedError

    async def upsert(self, chunks: list[Chunk], vectors: list[list[float]]) -> None:
        raise NotImplementedError

    async def search(
        self,
        vector: list[float],
        top_k: int = 5,
        department: str | None = None,
        classification: str | None = None,
    ) -> list[dict]:
        raise NotImplementedError

    async def delete_by_doc(self, doc_id: str) -> None:
        raise NotImplementedError
