from dataclasses import dataclass, field
from datetime import UTC, datetime


@dataclass
class Document:
    id: str
    title: str
    content: str
    created_at: datetime = field(default_factory=lambda: datetime.now(UTC))


@dataclass
class Chunk:
    id: str
    doc_id: str
    text: str
    order: int
    department: str = ""
    classification: str = "internal"
    tags: list[str] = field(default_factory=list)
