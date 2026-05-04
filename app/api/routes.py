import os
import tempfile
from pathlib import Path

from fastapi import APIRouter, Depends, Form, HTTPException, Request, UploadFile
from sqlalchemy.ext.asyncio import AsyncSession

from app.domain.schemas.document import (
    DocumentUploadRequest,
    DocumentUploadResponse,
    RAGRequest,
    RAGResponse,
    SearchRequest,
    SearchResponse,
)
from app.repository.db import get_session
from app.repository.document_repo import DocumentRepository
from app.services.ingestion.ingestion_service import IngestionService
from app.services.rag.rag_service import RAGService
from app.services.retriever.retriever import RetrieverService

router = APIRouter()

# File types EmbedAnything handles natively
_NATIVE_TYPES = {".pdf", ".docx", ".txt", ".md"}
# Plain-text types: read as UTF-8, write as .txt
_TEXT_TYPES = {".csv", ".rst", ".json"}
_ALL_SUPPORTED = _NATIVE_TYPES | _TEXT_TYPES | {".html", ".htm"}


def _get_ingestion_service(
    request: Request, session: AsyncSession = Depends(get_session)
) -> IngestionService:
    return IngestionService(
        request.app.state.embedding_svc,
        request.app.state.vector_store,
        DocumentRepository(session),
    )


@router.post("/documents", response_model=DocumentUploadResponse)
async def upload_document(
    body: DocumentUploadRequest,
    svc: IngestionService = Depends(_get_ingestion_service),
) -> DocumentUploadResponse:
    return await svc.ingest(body)


@router.post("/documents/file", response_model=DocumentUploadResponse)
async def upload_document_file(
    file: UploadFile,
    title: str = Form(""),
    department: str = Form(""),
    classification: str = Form("internal"),
    tags: str = Form(""),
    svc: IngestionService = Depends(_get_ingestion_service),
) -> DocumentUploadResponse:
    filename = file.filename or "upload.txt"
    ext = Path(filename).suffix.lower()

    if ext not in _ALL_SUPPORTED:
        raise HTTPException(
            status_code=422,
            detail=f"Unsupported file type '{ext}'. Supported: {', '.join(sorted(_ALL_SUPPORTED))}",
        )

    data = await file.read()

    # HTML → strip tags → write as .txt
    if ext in (".html", ".htm"):
        from bs4 import BeautifulSoup
        text = BeautifulSoup(data, "html.parser").get_text("\n", strip=True)
        write_ext, write_data = ".txt", text.encode("utf-8")
    # Plain-text variants → write as .txt so EmbedAnything accepts them
    elif ext in _TEXT_TYPES:
        write_ext, write_data = ".txt", data
    else:
        write_ext, write_data = ext, data

    with tempfile.NamedTemporaryFile(suffix=write_ext, delete=False) as tmp:
        tmp.write(write_data)
        tmp_path = tmp.name

    tag_list = [t.strip() for t in tags.split(",") if t.strip()]
    req = DocumentUploadRequest(
        title=title or Path(filename).stem,
        content="",
        department=department,
        classification=classification,
        tags=tag_list,
    )
    try:
        return await svc.ingest_file(req, tmp_path)
    finally:
        os.unlink(tmp_path)


@router.post("/search", response_model=SearchResponse)
async def search(body: SearchRequest, request: Request) -> SearchResponse:
    retriever: RetrieverService = request.app.state.retriever
    results = await retriever.search(
        query=body.query,
        top_k=body.top_k,
        department=body.department,
        classification=body.classification,
    )
    return SearchResponse(results=results)


@router.post("/rag", response_model=RAGResponse)
async def rag_query(body: RAGRequest, request: Request) -> RAGResponse:
    rag: RAGService = request.app.state.rag
    return await rag.query(
        question=body.query,
        top_k=body.top_k,
        department=body.department,
        classification=body.classification,
    )
