from app.domain.ports.embedding import EmbeddingProvider


class EmbeddingService:
    def __init__(self, embedder: EmbeddingProvider) -> None:
        self._embedder = embedder

    async def embed_query(self, query: str) -> list[float]:
        vectors = await self._embedder.embed([query])
        return vectors[0]

    async def embed_file_path(self, path: str) -> list[tuple[str, list[float]]]:
        """Returns (chunk_text, vector) pairs for a file path."""
        return await self._embedder.embed_file(path)
