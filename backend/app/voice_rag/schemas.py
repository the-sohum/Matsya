# FILE:                  backend/app/voice_rag/schemas.py
# PURPOSE:               Pydantic v2 schemas for voice queries, STT, TTS, cached audio metadata, and grounded RAG chat responses with citations.
# FEATURES:              Voice assistant (F5), RAG chatbot (F6)
# TECH:                  Pydantic v2 (`BaseModel`, `UUID`, `datetime`).
# CONTENTS TO IMPLEMENT:
#   - `SttResponseOut`: `transcript: str`, `detected_language: str`, `provider: str`
#   - `TtsRequestIn`: `text: str`, `language: Literal["kn", "en", "hi"]`
#   - `TtsResponseOut`: `audio_id: str`, `audio_url: str`, `mime_type: str`, `provider: str`
#   - `CitationOut`: `document_id: UUID`, `title: str`, `source_org: str`, `source_url: str | None`, `excerpt: str`
#   - `ChatQueryIn`: `query: str`, `language: str | None`, `site_id: UUID | None`, `session_id: UUID | None`
#   - `ChatAnswerOut`: `session_id: UUID`, `answer: str`, `intent: str`, `citations: list[CitationOut]`, `is_deterministic_status: bool`, `audio_url: str | None`, `disclaimer: str | None`
# INPUTS:                HTTP multipart audio uploads, JSON chat/TTS requests, and service outputs.
# OUTPUTS:               Typed API responses for Web App voice/chat UI and WhatsApp assistant service.
# CONNECTS TO:           app/voice_rag/router.py, app/voice_rag/service.py, app/voice_rag/rag.py.
# DATA NOTES:            Language codes: `kn` (Kannada primary), `en`, `hi`; note `kok` (Konkani) stretch & `tcy` (Tulu) roadmap in comments.
# GOTCHAS:               Ensure `citations` is always populated for `general_rag` answers; if zero relevant chunks match, return an explicit "not found in official docs" response.
# TODO:                  1) Define Pydantic v2 DTOs for STT, TTS, Voice Query, and Cited Chat.
