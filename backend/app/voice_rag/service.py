# FILE:                  backend/app/voice_rag/service.py
# PURPOSE:               Unified voice and text assistant orchestrator routing deterministic safety/EO queries to Track 1-3 services and knowledge queries to grounded RAG.
# FEATURES:              Voice assistant (F5), RAG chatbot (F6), Fish/Bloom/Status WhatsApp Q&A (F10, F15, F23)
# TECH:                  Combines `SpeechPipeline`, `IntentClassifier`, `GroundedRagService`, `AdvisoryService`, `FishIndexService`, `BloomWatchService`, `SafeRoutingService`.
# CONTENTS TO IMPLEMENT:
#   - `class VoiceRagAssistantService`:
#     * `async def handle_text_query(db, query: str, lang: str, channel: str, user: User | None, site_id: UUID | None, session_id: UUID | None, with_tts: bool = False) -> ChatAnswerOut`
#       - Classifies intent via `IntentClassifier`
#       - `STATUS_CHECK` -> queries `AdvisoryService` (`status_cache`) and formats via `advisory/templates.py` (`is_deterministic_status=True`)
#       - `FISH_ZONE_QUERY` -> queries `FishIndexService` (F10 + F11) with non-official disclaimer
#       - `BLOOM_QUERY` -> queries `BloomWatchService` (F15) with `"possible bloom detected by satellite"` / `"no clear pass"` copy rules
#       - `SOS` / `SAFE_ROUTE` / `ACCOUNT_ACTION` -> returns guided action instructions / Track 3 routing
#       - `GENERAL_RAG` -> invokes `GroundedRagService.answer_question` with citations
#       - Persists `ChatSession` & `ChatMessage`; optionally synthesizes TTS via `SpeechPipeline`
#     * `async def handle_voice_query(db, audio_bytes: bytes, mime_type: str, lang_hint: str | None, ...) -> ChatAnswerOut`
# INPUTS:                Web API `/api/v1/assistant/*` requests and WhatsApp `flows_safety.py` Q&A calls.
# OUTPUTS:               `ChatAnswerOut` (text, optional `audio_url`, citations, deterministic status flag) and persisted `chat_messages`.
# CONNECTS TO:           app/voice_rag/speech.py, app/voice_rag/intent.py, app/voice_rag/rag.py, app/advisory/service.py, app/satellite/fish_index.py, app/satellite/bloom.py, app/whatsapp/flows_safety.py.
# DATA NOTES:            Sea-condition questions MUST ALWAYS quote stored deterministic status (`status_cache`) and NEVER generate LLM weather opinions.
# GOTCHAS:               If a user asks a hybrid question (e.g., "Can I fish at Malpe and what is the monsoon ban?"), prioritize deterministic status safety first.
# TODO:                  1) Implement intent-based routing across Track 1, Track 2, Track 3, and `rag.py` 2) Implement `handle_voice_query` chaining STT -> text pipeline -> optional TTS.
