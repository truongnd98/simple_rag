from app.domain.ports.cache import SemanticCache
from app.domain.ports.llm import LLMProvider
from app.domain.schemas.document import RAGResponse, SearchResult
from app.services.embedding.embedder import EmbeddingService
from app.services.retriever.retriever import RetrieverService

SYSTEM_PROMPT = (
    "You are a helpful assistant. Answer the user's question using only the provided context. "
    "If the answer is not in the context, say you don't know."
)


class RAGService:
    def __init__(
        self,
        retriever: RetrieverService,
        llm: LLMProvider,
        embedding_svc: EmbeddingService,
        cache: SemanticCache | None = None,
    ) -> None:
        self._retriever = retriever
        self._llm = llm
        self._embedding = embedding_svc
        self._cache = cache

    async def query(
        self,
        question: str,
        top_k: int = 5,
        department: str | None = None,
        classification: str | None = None,
    ) -> RAGResponse:
        # Embed once — shared by cache lookup and retrieval
        embedding = await self._embedding.embed_query(question)

        # Semantic cache check
        if self._cache:
            cached = await self._cache.get(embedding, department, classification)
            if cached is not None:
                return cached

        # Retrieve relevant chunks using pre-computed embedding
        sources: list[SearchResult] = await self._retriever.search_by_vector(
            vector=embedding,
            top_k=top_k,
            department=department,
            classification=classification,
        )

        context = "\n\n".join(f"[{i+1}] {s.text}" for i, s in enumerate(sources))
        user_prompt = f"Context:\n{context}\n\nQuestion: {question}"

        answer = await self._llm.complete(SYSTEM_PROMPT, user_prompt)
        response = RAGResponse(answer=answer, sources=sources)

        # Store in cache
        if self._cache:
            await self._cache.set(embedding, department, classification, response)

        return response
