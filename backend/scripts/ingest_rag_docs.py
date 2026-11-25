# FILE:                  backend/scripts/ingest_rag_docs.py
# PURPOSE:               CLI script to chunk, embed with `sentence-transformers`, and index official marine safety documents into `rag_documents` and `rag_chunks`.
# FEATURES:              RAG chatbot (F6)
# TECH:                  `asyncio`, `argparse`, `GroundedRagService` (`app/voice_rag/rag.py`).
# CONTENTS TO IMPLEMENT:
#   - `async def ingest_directory(docs_dir: Path, source_org: str, doc_type: str, language: str) -> int`
#   - Reads `.md` / `.txt` / `.pdf` official documents (INCOIS advisories, seasonal fishing bans, CRZ rules, welfare schemes, helplines)
#   - Computes content hash for idempotency and calls `GroundedRagService.index_document(...)`
#   - `main()` CLI entrypoint (`python -m scripts.ingest_rag_docs --dir ...`)
# INPUTS:                Local directory of verified official documents and `EMBEDDING_MODEL` / `DATABASE_URL` env vars.
# OUTPUTS:               Indexed `rag_documents` and `rag_chunks` rows with `VECTOR(EMBEDDING_DIM)` embeddings.
# CONNECTS TO:           app/voice_rag/rag.py, app/voice_rag/models.py, app/core/database.py.
# DATA NOTES:            Only index verified official documents with explicit `source_org` and `source_url` metadata for F6 citations.
# GOTCHAS:               Deduplicate via `rag_documents.content_hash` so re-running the script updates or skips unchanged documents cleanly.
# TODO:                  1) Implement CLI argument parsing and document reader 2) Call `GroundedRagService.index_document` idempotently.
