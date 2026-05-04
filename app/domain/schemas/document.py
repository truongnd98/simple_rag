from pydantic import BaseModel, Field


class DocumentUploadRequest(BaseModel):
    title: str
    content: str = ""
    department: str = ""
    classification: str = "internal"
    tags: list[str] = Field(default_factory=list)


class DocumentUploadResponse(BaseModel):
    doc_id: str
    chunk_count: int


class SearchRequest(BaseModel):
    query: str
    department: str | None = None
    classification: str | None = None
    top_k: int = 5


class SearchResult(BaseModel):
    chunk_id: str
    doc_id: str
    text: str
    score: float


class SearchResponse(BaseModel):
    results: list[SearchResult]


class RAGRequest(BaseModel):
    query: str
    department: str | None = None
    classification: str | None = None
    top_k: int = 5


class RAGResponse(BaseModel):
    answer: str
    sources: list[SearchResult]
