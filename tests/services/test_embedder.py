from unittest.mock import AsyncMock

import pytest

from app.services.embedding.embedder import EmbeddingService


@pytest.fixture
def service():
    mock_embedder = AsyncMock()
    mock_embedder.embed.return_value = [[0.1] * 384]
    return EmbeddingService(mock_embedder)


def test_preprocess_strips_html(service):
    result = service.preprocess("<p>Hello  world</p>")
    assert result == "Hello world"


def test_chunk_splits_text(service):
    words = " ".join(["word"] * 500)
    chunks = service.chunk("doc1", words, "eng", "internal", [])
    assert len(chunks) > 1
    for i, c in enumerate(chunks):
        assert c.doc_id == "doc1"
        assert c.order == i


@pytest.mark.asyncio
async def test_embed_chunks_batches(service):
    service._embedder.embed.return_value = [[0.1] * 384]
    chunks = service.chunk("doc1", " ".join(["word"] * 100), "eng", "internal", [])
    vectors = await service.embed_chunks(chunks)
    assert len(vectors) == len(chunks)
    assert len(vectors[0]) == 384
