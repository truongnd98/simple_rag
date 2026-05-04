import os
import tempfile
import uuid

from fastapi import HTTPException

from app.domain.models.document import Chunk, Document
from app.domain.ports.vector_store import VectorStore
from app.domain.schemas.document import DocumentUploadRequest, DocumentUploadResponse
from app.repository.document_repo import DocumentRepository
from app.services.embedding.embedder import EmbeddingService


class IngestionService:
    def __init__(
        self,
        embedding_service: EmbeddingService,
        vector_store: VectorStore,
        doc_repo: DocumentRepository,
    ) -> None:
        self._embedding = embedding_service
        self._store = vector_store
        self._repo = doc_repo

    async def ingest(self, request: DocumentUploadRequest) -> DocumentUploadResponse:
        """Raw text: write to temp .txt then embed via EmbedAnything."""
        with tempfile.NamedTemporaryFile(
            mode="w", suffix=".txt", delete=False, encoding="utf-8"
        ) as f:
            f.write(request.content)
            tmp_path = f.name
        try:
            return await self._ingest_path(request, tmp_path)
        finally:
            os.unlink(tmp_path)

    async def ingest_file(
        self, request: DocumentUploadRequest, file_path: str
    ) -> DocumentUploadResponse:
        """File path: embed directly via EmbedAnything."""
        return await self._ingest_path(request, file_path)

    async def _ingest_path(
        self, request: DocumentUploadRequest, path: str
    ) -> DocumentUploadResponse:
        doc_id = str(uuid.uuid4())

        pairs = await self._embedding.embed_file_path(path)
        if not pairs:
            raise HTTPException(status_code=422, detail="No content could be extracted from the document.")

        chunks = [
            Chunk(
                id=f"{doc_id}_{i:04d}",
                doc_id=doc_id,
                text=text,
                order=i,
                department=request.department,
                classification=request.classification,
                tags=request.tags,
            )
            for i, (text, _) in enumerate(pairs)
        ]
        vectors = [vec for _, vec in pairs]
        full_text = " ".join(text for text, _ in pairs)
        doc = Document(id=doc_id, title=request.title, content=full_text)

        await self._repo.save_document(doc)
        await self._repo.save_chunks(chunks)
        await self._store.upsert(chunks, vectors)
        await self._repo.commit()

        return DocumentUploadResponse(doc_id=doc_id, chunk_count=len(chunks))
