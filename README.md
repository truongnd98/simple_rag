# 📘 Knowledge Base System (RAG) - Project Documentation

---

# 1. Overview

Knowledge Base System là một hệ thống cho phép:

* Lưu trữ tài liệu nội bộ
* Tìm kiếm ngữ nghĩa (semantic search)
* Hỏi đáp thông minh (RAG - Retrieval Augmented Generation)

---

## 🎯 Goals

* Xây dựng hệ thống MVP nhanh
* Dễ mở rộng thành microservices
* Tối ưu cho RAG (accuracy + performance)

---

# 2. Architecture

## Current (MVP)

```id="arch01"
FastAPI (Python)
   │
   ├── Embedding Module
   ├── Retriever Module
   ├── RAG Module
   ├── Ingestion Module
   │
   ├── Vector DB (Qdrant)
   └── Metadata DB (Postgres)
```

---

## Future (Scalable)

```id="arch02"
Core Service (Go)
   ↓
AI Service (Python)
   ↓
Vector DB + Metadata DB
```

---

# 3. Project Structure

```id="proj01"
rag-system/
│
├── app/
│   ├── api/
│   │   └── routes.py
│   │
│   ├── core/
│   │   └── config.py
│   │
│   ├── domain/
│   │   ├── models/
│   │   └── schemas/
│   │
│   ├── services/
│   │   ├── embedding/
│   │   ├── retriever/
│   │   ├── rag/
│   │   ├── ingestion/
│   │   └── metadata/
│   │
│   ├── repository/
│   │   └── *.py
│   │
│   ├── integrations/
│   │   ├── vector_db/
│   │   ├── llm/
│   │   └── embedding/
│   │
│   └── main.py
│
├── configs/
├── tests/
├── requirements.txt
└── README.md
```

---

# 4. Core Modules

---

## 4.1 Embedding Module

Handles:

* text preprocessing
* chunking
* embedding generation

### Flow

```id="flow01"
text → clean → chunk → embed → vector
```

---

## 4.2 Retriever Module (CORE)

Handles:

* vector search
* filtering
* ranking

### Flow

```id="flow02"
query → embed → search → filter → rank → results
```

---

## 4.3 RAG Module

Handles:

* context building
* LLM interaction
* answer generation

### Flow

```id="flow03"
query → retrieve → context → LLM → answer
```

---

## 4.4 Ingestion Module

Handles:

* document upload
* parsing
* indexing

### Flow

```id="flow04"
upload → parse → chunk → embed → store
```

---

# 5. Data Layer

---

## Vector Database

Uses **Qdrant**

Stores:

* embeddings
* chunk metadata

---

## Metadata Database

Uses PostgreSQL

Stores:

* documents
* chunks
* metadata

---

# 6. API Design

---

## Upload Document

```http id="api01"
POST /documents
```

---

## Search

```http id="api02"
POST /search
```

---

## RAG Query

```http id="api03"
POST /rag
```

---

# 7. Key Design Principles

---

## 1. Modular Architecture

* dễ maintain
* dễ tách service

---

## 2. Separation of Concerns

| Layer       | Responsibility   |
| ----------- | ---------------- |
| API         | request handling |
| Service     | business logic   |
| Repository  | data access      |
| Integration | external systems |

---

## 3. Stateless AI Components

* embedding không lưu state
* dễ scale

---

## 4. Retrieval-first Design

* Retriever là core
* RAG phụ thuộc retriever

---

# 8. MVP Scope

---

## Build

* embedding
* retriever
* rag_service
* ingestion pipeline

---

## Skip

* RBAC
* queue system
* hybrid search
* multi-model

---

# 9. Future Enhancements

---

## 9.1 RBAC

* filter theo user
* secure data access

---

## 9.2 Hybrid Search

* vector + keyword

---

## 9.3 Microservices

* embedding-service
* retriever-service
* chat-service

---

## 9.4 Async Processing

* queue (Kafka / Redis)

---

# 10. Performance Considerations

---

## Embedding

* batch processing
* avoid re-embedding

---

## Retrieval

* limit top-k
* optimize vector DB queries

---

## RAG

* reduce prompt size
* caching

---

# 11. Common Pitfalls

---

## ❌ Embed full document

→ mất context chính xác

---

## ❌ Không chunk

→ search kém

---

## ❌ Không có filter layer

→ khó mở rộng

---

## ❌ Nhét logic vào 1 file

→ khó maintain

---

# 12. Key Insights

---

👉 Chất lượng RAG phụ thuộc:

* chunking
* retrieval
* context building

---

👉 Không phụ thuộc:

* số lượng service
* framework

---

# 13. Conclusion

Hệ thống này:

* đơn giản cho MVP
* chuẩn kiến trúc
* dễ scale thành production

---

## 🚀 Next Steps

* build retriever chuẩn
* optimize chunking
* improve prompt

---
