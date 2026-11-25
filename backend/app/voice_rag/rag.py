# FILE:                  backend/app/voice_rag/rag.py
# PURPOSE:               Grounded Retrieval-Augmented Generation (RAG) engine querying `pgvector` official document chunks and generating cited answers via Anthropic SDK.
# FEATURES:              RAG chatbot (F6)
# TECH:                  `sentence-transformers` (multilingual embeddings), `pgvector` cosine distance query, `anthropic` (`AsyncAnthropic`) SDK.
# CONTENTS TO IMPLEMENT:
#   - `class GroundedRagService`:
#     * `async def index_document(db, title, source_org, doc_type, language, source_url, published_at, raw_text) -> RagDocument`
#       (chunks text with overlap, computes embeddings via `EMBEDDING_MODEL`, stores `RagDocument` + `RagChunk` rows)
#     * `async def retrieve_chunks(db, query: str, top_k: int = 5, language: str | None = None) -> list[tuple[RagChunk, RagDocument, float]]`
#     * `async def answer_question(db, query: str, lang: str, retrieved: ...) -> tuple[str, list[CitationOut]]`
#       (strict system prompt: answer ONLY from provided official excerpts, ALWAYS cite `title` & `source_org`, REFUSE sea-condition/weather forecasting questions and redirect to deterministic status)
# INPUTS:                User knowledge query (`GENERAL_RAG`), `ANTHROPIC_API_KEY`, `EMBEDDING_MODEL`, `EMBEDDING_DIM` from `Settings`.
# OUTPUTS:               Plain-language localized answer with mandatory official `CitationOut` list.
# CONNECTS TO:           app/voice_rag/models.py, app/voice_rag/service.py, backend/scripts/ingest_rag_docs.py, app/admin/router.py.
# DATA NOTES:            Indexed corpus covers INCOIS advisories, seasonal fishing-ban notifications, CRZ rules, fisheries welfare schemes, and official helplines.
# GOTCHAS:               CRITICAL GUARDRAIL: If `retrieve_chunks` returns below-threshold similarity or `ANTHROPIC_API_KEY` is missing, return a deterministic fallback message—NEVER hallucinate rules or sea safety advice.
# TODO:                  1) Implement chunking & embedding indexer 2) Implement `pgvector` cosine top-k retrieval
#                        3) Implement Anthropic grounded prompt enforcing citations and strict refusal of weather/Go-NoGo predictions.
