class EmbeddingProvider:
    async def embed(self, texts: list[str]) -> list[list[float]]:
        raise NotImplementedError

    async def embed_file(self, file_path: str) -> list[tuple[str, list[float]]]:
        """Parse + chunk + embed a file. Returns (chunk_text, vector) pairs."""
        raise NotImplementedError
