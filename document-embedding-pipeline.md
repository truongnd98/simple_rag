# 📘 Knowledge Base - Document Embedding Pipeline

## 1. Overview

This document describes the architecture and implementation of the **Document Embedding Pipeline** used in the Knowledge Base system.

The pipeline is responsible for:

* Ingesting documents
* Processing and chunking content
* Generating embeddings
* Storing vectors and metadata
* Enabling semantic search and RAG

---

## 2. Architecture

```
[ Upload API ]
        ↓
[ Parser ]
        ↓
[ Preprocessing ]
        ↓
[ Chunking ]
        ↓
[ Embedding Service ]
        ↓
[ Vector DB ] + [ Metadata DB ]
```

---

## 3. Components

### 3.1 API Layer

Handles document upload.

**Endpoint:**

```
POST /documents
```

**Request:**

```json
{
  "title": "Refund Policy",
  "content": "..."
}
```

---

### 3.2 Parser

Responsible for extracting text from:

* PDF
* DOCX
* HTML
* Plain text

**Output:**

```json
{
  "doc_id": "uuid",
  "title": "Refund Policy",
  "content": "full text"
}
```

---

### 3.3 Preprocessing

Cleans and normalizes text.

**Steps:**

* Remove HTML tags
* Normalize unicode (NFC)
* Remove extra whitespace
* Optional: lowercase

---

### 3.4 Chunking

Splits document into smaller pieces.

**Default configuration:**

* Chunk size: 300–500 tokens
* Overlap: 50–100 tokens

**Output:**

```json
{
  "chunk_id": "doc1_001",
  "doc_id": "doc1",
  "text": "...",
  "order": 1
}
```

**Best practice:**

* Prefer semantic chunking (by heading/paragraph)
* Avoid splitting mid-sentence

---

### 3.5 Embedding Service

Generates vector embeddings from text.

**Interface:**

```go
type Embedder interface {
    Embed(texts []string) ([][]float32, error)
}
```

**Request:**

```json
{
  "texts": ["chunk1", "chunk2"]
}
```

**Response:**

```json
{
  "vectors": [[...], [...]]
}
```

---

### 3.6 Vector Storage

Uses **Qdrant**.

**Schema:**

```json
{
  "id": "chunk_id",
  "vector": [...],
  "payload": {
    "doc_id": "doc1",
    "department": "finance",
    "classification": "internal",
    "tags": ["refund"]
  }
}
```

---

### 3.7 Metadata Storage

Uses PostgreSQL.

**documents table:**

```sql
CREATE TABLE documents (
  id TEXT PRIMARY KEY,
  title TEXT,
  created_at TIMESTAMP
);
```

**chunks table:**

```sql
CREATE TABLE chunks (
  id TEXT PRIMARY KEY,
  doc_id TEXT,
  content TEXT
);
```

---

## 4. End-to-End Pipeline

```
1. Upload document
2. Parse content
3. Preprocess text
4. Chunk text
5. Generate embeddings
6. Store vectors + metadata
```

---

## 5. Pseudocode

```python
def process_document(file):
    doc = parse(file)

    clean_text = preprocess(doc.content)

    chunks = chunk(clean_text)

    embeddings = embed([c.text for c in chunks])

    for i, chunk in enumerate(chunks):
        save_vector(
            id=chunk.id,
            vector=embeddings[i],
            payload=chunk.metadata
        )

        save_chunk_metadata(chunk)
```

---

## 6. Metadata Design

Each chunk must include metadata:

```json
{
  "doc_id": "doc1",
  "department": "finance",
  "classification": "internal",
  "tags": ["refund"]
}
```

**Purpose:**

* Access control (RBAC)
* Filtering
* Search ranking

---

## 7. Security Model

### Rule:

> Filtering must happen **before retrieval**

**Example filter:**

```json
{
  "department": "finance",
  "classification": "internal"
}
```

---

## 8. Performance Optimization

### 8.1 Batch Embedding

* Process 10–100 chunks per request

### 8.2 Parallel Processing

* Worker pool
* Async ingestion

### 8.3 Deduplication

* Hash chunk content
* Skip duplicates

---

## 9. Versioning

Always store embedding metadata:

```json
{
  "embedding_model": "text-embedding-3-small",
  "embedding_version": "v1"
}
```

---

## 10. Error Handling

* Retry embedding (max 3 times)
* Queue retry for DB failure
* Ensure idempotency

---

## 11. Re-index Strategy

### When document updates:

```
delete old chunks → re-chunk → re-embed
```

### When model changes:

```
re-embed all data
```

---

## 12. Monitoring

Track:

* Embedding latency
* Chunk count per document
* Insert rate
* Error rate

---

## 13. MVP vs Production

### MVP

* Single embedding model
* Simple chunking
* One vector collection

### Production

* Multi-model embedding
* Hybrid search
* RBAC filtering
* Async ingestion pipeline

---

## 14. Key Insights

* Embedding quality depends on:

  * Chunking strategy
  * Metadata quality
  * Model selection

* Do NOT:

  * Embed full documents
  * Skip metadata
  * Filter after retrieval

---

## 15. Conclusion

This pipeline enables:

* Scalable document ingestion
* Efficient semantic search
* Reliable RAG integration

It is designed to be:

* Modular
* Scalable
* Production-ready
