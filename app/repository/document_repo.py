from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession

from app.domain.models.document import Chunk, Document


class DocumentRepository:
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def save_document(self, doc: Document) -> None:
        await self._session.execute(
            text("INSERT INTO documents (id, title, created_at) VALUES (:id, :title, :created_at)"),
            {"id": doc.id, "title": doc.title, "created_at": doc.created_at},
        )

    async def save_chunks(self, chunks: list[Chunk]) -> None:
        await self._session.execute(
            text("INSERT INTO chunks (id, doc_id, content) VALUES (:id, :doc_id, :content)"),
            [{"id": c.id, "doc_id": c.doc_id, "content": c.text} for c in chunks],
        )

    async def commit(self) -> None:
        await self._session.commit()

    async def delete_chunks_by_doc(self, doc_id: str) -> None:
        await self._session.execute(
            text("DELETE FROM chunks WHERE doc_id = :doc_id"), {"doc_id": doc_id}
        )
