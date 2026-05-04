import asyncpg
import pgvector.asyncpg

from app.core.config import settings
from app.domain.models.document import Chunk
from app.domain.ports.vector_store import VectorStore

_CREATE_EXTENSION = "CREATE EXTENSION IF NOT EXISTS vector"

_CREATE_TABLE = """
CREATE TABLE IF NOT EXISTS vectors (
    id              TEXT PRIMARY KEY,
    doc_id          TEXT NOT NULL,
    text            TEXT NOT NULL,
    order_num       INT  NOT NULL DEFAULT 0,
    department      TEXT NOT NULL DEFAULT '',
    classification  TEXT NOT NULL DEFAULT 'internal',
    tags            TEXT[] NOT NULL DEFAULT '{}',
    embedding_model TEXT NOT NULL DEFAULT '',
    embedding_version TEXT NOT NULL DEFAULT '',
    embedding       vector(384)
)
"""

_CREATE_INDEX = """
CREATE INDEX IF NOT EXISTS vectors_embedding_idx
    ON vectors USING hnsw (embedding vector_cosine_ops)
"""

_UPSERT = """
INSERT INTO vectors
    (id, doc_id, text, order_num, department, classification, tags,
     embedding_model, embedding_version, embedding)
VALUES ($1, $2, $3, $4, $5, $6, $7, $8, $9, $10)
ON CONFLICT (id) DO UPDATE SET
    embedding       = EXCLUDED.embedding,
    text            = EXCLUDED.text,
    embedding_model = EXCLUDED.embedding_model,
    embedding_version = EXCLUDED.embedding_version
"""

# Pre-filter happens in WHERE before ORDER BY — never filter after retrieval.
_SEARCH = """
SELECT id, doc_id, text, department, classification, tags,
       1 - (embedding <=> $1) AS score
FROM vectors
WHERE ($2::text IS NULL OR department = $2)
  AND ($3::text IS NULL OR classification = $3)
ORDER BY embedding <=> $1
LIMIT $4
"""

_DELETE_BY_DOC = "DELETE FROM vectors WHERE doc_id = $1"


class PgVectorStore(VectorStore):
    def __init__(self) -> None:
        self._dsn = settings.postgres_dsn.replace(
            "postgresql+asyncpg://", "postgresql://"
        )
        self._pool: asyncpg.Pool | None = None

    async def _get_pool(self) -> asyncpg.Pool:
        if self._pool is None:
            self._pool = await asyncpg.create_pool(
                self._dsn, init=pgvector.asyncpg.register_vector
            )
        return self._pool

    async def ensure_collection(self) -> None:
        pool = await self._get_pool()
        async with pool.acquire() as conn:
            await conn.execute(_CREATE_EXTENSION)
            await conn.execute(_CREATE_TABLE)
            await conn.execute(_CREATE_INDEX)

    async def upsert(self, chunks: list[Chunk], vectors: list[list[float]]) -> None:
        pool = await self._get_pool()
        async with pool.acquire() as conn:
            await conn.executemany(
                _UPSERT,
                [
                    (
                        chunk.id,
                        chunk.doc_id,
                        chunk.text,
                        chunk.order,
                        chunk.department,
                        chunk.classification,
                        chunk.tags,
                        settings.embedding_model,
                        settings.embedding_version,
                        vector,
                    )
                    for chunk, vector in zip(chunks, vectors)
                ],
            )

    async def search(
        self,
        vector: list[float],
        top_k: int = 5,
        department: str | None = None,
        classification: str | None = None,
    ) -> list[dict]:
        pool = await self._get_pool()
        async with pool.acquire() as conn:
            rows = await conn.fetch(_SEARCH, vector, department, classification, top_k)
        return [dict(row) for row in rows]

    async def delete_by_doc(self, doc_id: str) -> None:
        pool = await self._get_pool()
        async with pool.acquire() as conn:
            await conn.execute(_DELETE_BY_DOC, doc_id)
