# FILE:                  backend/app/voice_rag/models.py
# PURPOSE:               SQLAlchemy 2.0 async ORM models for official RAG source documents, pgvector chunks, chat sessions, and cited messages.
# FEATURES:              Voice assistant (F5), Grounded RAG chatbot (F6)
# TECH:                  SQLAlchemy 2.0, PostgreSQL `UUID`, `TIMESTAMPTZ`, `JSONB`, `pgvector.sqlalchemy.Vector(EMBEDDING_DIM)`.
# CONTENTS TO IMPLEMENT:
#   - `RagDocument` (`rag_documents`): `id` UUID PK, `title`, `source_org` (INCOIS/IMD/Karnataka Fisheries/Coast Guard), `doc_type`, `language`, `source_url`, `published_at`, `indexed_at`, `content_hash` unique
#   - `RagChunk` (`rag_chunks`): `id` UUID PK, `document_id` FK(`rag_documents.id` ondelete CASCADE), `chunk_index` int, `content` text, `language`, `embedding` Vector(EMBEDDING_DIM) with HNSW/IVFFlat cosine index
#   - `ChatSession` (`chat_sessions`): `id` UUID PK, `user_id` nullable FK(`users.id`), `channel` (`WEB`/`WHATSAPP`), `language`, `started_at` TIMESTAMPTZ
#   - `ChatMessage` (`chat_messages`): `id` UUID PK, `session_id` FK(`chat_sessions.id`), `role` (`USER`/`ASSISTANT`), `content`, `intent`, `citations_jsonb` JSONB, `audio_path` str|None, `created_at` TIMESTAMPTZ
# INPUTS:                Imported by `alembic/env.py`, `voice_rag/rag.py`, and `scripts/ingest_rag_docs.py`.
# OUTPUTS:               Persistent vector corpus and multi-channel conversation logs.
# CONNECTS TO:           app/core/database.py, app/users/models.py, app/voice_rag/rag.py, app/voice_rag/service.py.
# DATA NOTES:            `EMBEDDING_DIM` in `Vector(...)` must match the configured `sentence-transformers` multilingual model (`EMBEDDING_MODEL`).
# GOTCHAS:               Only index verified official documents (INCOIS advisories, seasonal ban notices, CRZ rules, welfare schemes, helplines)—never unverified web scrapes.
# TODO:                  1) Define all 4 SQLAlchemy 2.0 ORM classes and pgvector cosine index.
