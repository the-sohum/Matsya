# FILE:                  backend/app/voice_rag/speech.py
# PURPOSE:               Speech-to-Text (STT), Text-to-Speech (TTS), and translation pipeline using Bhashini APIs with open-source AI4Bharat fallbacks and audio cache.
# FEATURES:              Voice assistant (F5), WhatsApp voice notes (F23)
# TECH:                  `httpx` (Bhashini ULCA/pipeline APIs), `AI4Bharat IndicConformer` (STT fallback), `IndicTrans2` (translation fallback), `ffmpeg` (ogg/opus <-> wav), `AUDIO_CACHE_DIR`.
# CONTENTS TO IMPLEMENT:
#   - `class BhashiniSttProvider(STTProvider)` & `class IndicConformerSttFallback(STTProvider)`
#   - `class BhashiniTtsProvider(TTSProvider)` & local fallback TTS provider
#   - `class BhashiniTranslationProvider(TranslationProvider)` & `class IndicTrans2Fallback(TranslationProvider)`
#   - `class SpeechPipeline`:
#     * `async def transcribe_audio(audio_bytes: bytes, mime_type: str, lang_hint: str | None) -> TranscriptResult`
#       (normalizes WhatsApp `.ogg`/`.opus` or browser `.webm` via `ffmpeg`, tries Bhashini, falls back to IndicConformer)
#     * `async def synthesize_speech(text: str, lang: str) -> tuple[str, Path]` (writes cached audio under `AUDIO_CACHE_DIR` keyed by hash(text+lang))
#     * `async def translate_text(text: str, source_lang: str, target_lang: str) -> str`
# INPUTS:                `BHASHINI_USER_ID`, `BHASHINI_API_KEY`, `AUDIO_CACHE_DIR` from `Settings`; raw audio bytes.
# OUTPUTS:               Transcribed text, cached audio file IDs/bytes, and translated text across `kn`, `en`, `hi` (`kok` stretch, `tcy` roadmap).
# CONNECTS TO:           app/core/protocols.py, app/voice_rag/service.py, app/voice_rag/router.py, app/whatsapp/state_machine.py, app/jobs/safety_jobs.py (audio cleanup).
# DATA NOTES:            WhatsApp voice notes arrive as `audio/ogg; codecs=opus`; browser `MediaRecorder` often sends `audio/webm` or `audio/mp4`.
# GOTCHAS:               Bhashini endpoints/pipeline IDs (`TODO: confirm`) can experience latency or quota limits; cache synthesized TTS clips and clean up old files nightly.
# TODO:                  1) Implement Bhashini `httpx` client 2) Implement AI4Bharat IndicConformer & IndicTrans2 fallback adapters behind `core/protocols.py`
#                        3) Implement `AUDIO_CACHE_DIR` file storage & retrieval.
