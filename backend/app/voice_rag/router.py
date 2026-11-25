# FILE:                  backend/app/voice_rag/router.py
# PURPOSE:               FastAPI `/api/v1/assistant/*` router for voice queries, standalone STT, standalone TTS, cached audio file serving, and cited RAG text chat.
# FEATURES:              Voice assistant (F5), RAG chatbot (F6)
# TECH:                  FastAPI `APIRouter(prefix="/api/v1/assistant")`, `UploadFile` (`python-multipart`), `FileResponse`, CORS via `CORS_ORIGINS`.
# CONTENTS TO IMPLEMENT:
#   - `POST /api/v1/assistant/voice` -> `ChatAnswerOut` (accepts `multipart/form-data` audio file + optional `lang_hint`, `site_id`, `want_tts_reply`)
#   - `POST /api/v1/assistant/stt` -> `SttResponseOut` (accepts uploaded audio file)
#   - `POST /api/v1/assistant/tts` -> `TtsResponseOut` (accepts `TtsRequestIn`)
#   - `GET /api/v1/assistant/audio/{audio_id}` -> audio binary stream (`FileResponse` with `Cache-Control` from `AUDIO_CACHE_DIR`)
#   - `POST /api/v1/assistant/chat` -> `ChatAnswerOut` (accepts `ChatQueryIn`)
# INPUTS:                Browser audio uploads (`audio/webm`, `audio/ogg`, `audio/wav`), text chat queries, optional JWT auth.
# OUTPUTS:               Transcribed text, synthesized audio streams, and cited chat answers.
# CONNECTS TO:           app/voice_rag/service.py, app/voice_rag/speech.py, app/voice_rag/schemas.py, app/main.py.
# DATA NOTES:            Sanitize `audio_id` strictly (alphanumeric/UUID/SHA256 hex only) before joining with `AUDIO_CACHE_DIR` to prevent path traversal.
# GOTCHAS:               Enforce maximum audio upload size & duration limit to avoid memory exhaustion or upstream STT timeouts.
# TODO:                  1) Implement all 5 `/api/v1/assistant/*` endpoints with safe file path validation and OpenAPI multipart docs.
