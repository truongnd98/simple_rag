from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.routes import router
from app.core.config import settings
from app.integrations.cache.redis_semantic_cache import RedisSemanticCache
from app.integrations.embedding.embed_anything_embedder import EmbedAnythingEmbedder
from app.integrations.llm.claude_llm import ClaudeLLM
from app.integrations.vector_db.qdrant_client import QdrantStore
from app.services.embedding.embedder import EmbeddingService
from app.services.rag.rag_service import RAGService
from app.services.retriever.retriever import RetrieverService


@asynccontextmanager
async def lifespan(app: FastAPI):
    embedder = EmbedAnythingEmbedder()
    vector_store = QdrantStore()
    llm = ClaudeLLM()
    embedding_svc = EmbeddingService(embedder)
    cache = RedisSemanticCache(
        redis_url=settings.redis_url,
        threshold=settings.semantic_cache_threshold,
        ttl=settings.semantic_cache_ttl,
    )

    await vector_store.ensure_collection()

    app.state.embedding_svc = embedding_svc
    app.state.vector_store = vector_store
    app.state.llm = llm
    app.state.cache = cache
    app.state.retriever = RetrieverService(embedding_svc, vector_store)
    app.state.rag = RAGService(app.state.retriever, llm, embedding_svc, cache)

    yield


app = FastAPI(title="Knowledge Base RAG", lifespan=lifespan)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)
app.include_router(router)
