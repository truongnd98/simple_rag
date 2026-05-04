from app.domain.schemas.document import RAGResponse


class SemanticCache:
    async def get(
        self,
        embedding: list[float],
        department: str | None,
        classification: str | None,
    ) -> RAGResponse | None:
        raise NotImplementedError

    async def set(
        self,
        embedding: list[float],
        department: str | None,
        classification: str | None,
        response: RAGResponse,
    ) -> None:
        raise NotImplementedError
