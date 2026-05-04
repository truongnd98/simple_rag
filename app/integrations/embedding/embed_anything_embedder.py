import asyncio
from functools import partial

import embed_anything
from embed_anything import EmbeddingModel, TextEmbedConfig

from app.core.config import settings
from app.domain.ports.embedding import EmbeddingProvider


class EmbedAnythingEmbedder(EmbeddingProvider):
    def __init__(self) -> None:
        self._model = EmbeddingModel.from_pretrained_hf(settings.embedding_model)
        self._config = TextEmbedConfig(
            chunk_size=settings.chunk_size,
            batch_size=32,
        )

    async def embed(self, texts: list[str]) -> list[list[float]]:
        loop = asyncio.get_running_loop()
        result = await loop.run_in_executor(
            None,
            partial(embed_anything.embed_query, texts, embedder=self._model),
        )
        return [d.embedding for d in result]

    async def embed_file(self, file_path: str) -> list[tuple[str, list[float]]]:
        loop = asyncio.get_running_loop()
        result = await loop.run_in_executor(
            None,
            partial(
                embed_anything.embed_file,
                file_path,
                embedder=self._model,
                config=self._config,
            ),
        )
        if not result:
            return []
        return [
            (d.text or "", d.embedding)
            for d in result
            if d.text and d.text.strip()
        ]
