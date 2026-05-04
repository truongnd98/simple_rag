import asyncio
import json
import uuid

import numpy as np
import redis.asyncio as aioredis
from redis.commands.search.field import TagField, VectorField
from redis.commands.search.index_definition import IndexDefinition, IndexType
from redis.commands.search.query import Query

from app.domain.ports.cache import SemanticCache
from app.domain.schemas.document import RAGResponse

EMBEDDING_DIM = 384
INDEX_NAME = "semcache_idx"
KEY_PREFIX = "semcache:"


class RedisSemanticCache(SemanticCache):
    def __init__(self, redis_url: str, threshold: float = 0.92, ttl: int = 3600) -> None:
        self._client: aioredis.Redis = aioredis.from_url(redis_url, decode_responses=False)
        self._threshold = threshold
        self._ttl = ttl
        self._initialized = False
        self._lock = asyncio.Lock()

    async def _ensure_index(self) -> None:
        if self._initialized:
            return
        async with self._lock:
            if self._initialized:
                return
            try:
                await self._client.ft(INDEX_NAME).info()
            except Exception:
                schema = (
                    VectorField(
                        "embedding",
                        "HNSW",
                        {
                            "TYPE": "FLOAT32",
                            "DIM": EMBEDDING_DIM,
                            "DISTANCE_METRIC": "COSINE",
                            "INITIAL_CAP": 1000,
                        },
                    ),
                    TagField("department_tag"),
                    TagField("classification_tag"),
                )
                await self._client.ft(INDEX_NAME).create_index(
                    schema,
                    definition=IndexDefinition(
                        prefix=[KEY_PREFIX], index_type=IndexType.HASH
                    ),
                )
            self._initialized = True

    async def get(
        self,
        embedding: list[float],
        department: str | None,
        classification: str | None,
    ) -> RAGResponse | None:
        await self._ensure_index()

        query_vec = np.array(embedding, dtype=np.float32).tobytes()

        # Build pre-filter (only when value is provided)
        filters: list[str] = []
        if department:
            filters.append(f"@department_tag:{{{_tag(department)}}}")
        if classification:
            filters.append(f"@classification_tag:{{{_tag(classification)}}}")
        pre_filter = " ".join(filters) if filters else "*"

        q = (
            Query(f"({pre_filter})=>[KNN 1 @embedding $vec AS __score]")
            .sort_by("__score")
            .return_fields("__score", "result")
            .dialect(2)
        )

        try:
            results = await self._client.ft(INDEX_NAME).search(q, {"vec": query_vec})
        except Exception:
            return None

        if not results.docs:
            return None

        doc = results.docs[0]
        # COSINE distance: 0 = identical, 2 = opposite → similarity = 1 - distance
        distance = float(getattr(doc, "__score", 2.0))
        similarity = 1.0 - distance

        if similarity >= self._threshold:
            return RAGResponse(**json.loads(doc.result))

        return None

    async def set(
        self,
        embedding: list[float],
        department: str | None,
        classification: str | None,
        response: RAGResponse,
    ) -> None:
        await self._ensure_index()

        entry_id = str(uuid.uuid4())
        key = f"{KEY_PREFIX}{entry_id}"
        emb_bytes = np.array(embedding, dtype=np.float32).tobytes()

        pipe = self._client.pipeline()
        pipe.hset(
            key,
            mapping={
                "embedding": emb_bytes,
                "department_tag": department or "",
                "classification_tag": classification or "",
                "result": response.model_dump_json(),
            },
        )
        pipe.expire(key, self._ttl)
        await pipe.execute()


def _tag(value: str) -> str:
    """Escape special characters for RediSearch TAG queries."""
    for ch in r",-.<>{}[]\"':;!@#$%^&*()~|":
        value = value.replace(ch, f"\\{ch}")
    return value
