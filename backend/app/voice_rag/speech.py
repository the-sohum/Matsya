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

from __future__ import annotations

import asyncio
import hashlib
import logging
from pathlib import Path
from typing import Any

import httpx
from pydantic import BaseModel

from app.core.config import get_settings

logger = logging.getLogger(__name__)

# Minimal valid silent 8kHz mono 8-bit PCM WAV header (44 bytes) for offline fallback.
_SILENT_WAV_BYTES = (
    b"RIFF\x24\x00\x00\x00WAVEfmt \x10\x00\x00\x00"
    b"\x01\x00\x01\x00\x40\x1f\x00\x00\x40\x1f\x00\x00"
    b"\x01\x00\x08\x00data\x00\x00\x00\x00"
)


class TranscriptResult(BaseModel):
    text: str
    language: str
    confidence: float = 1.0
    provider: str = "offline_fallback"


class AudioResult(BaseModel):
    audio_id: str
    path: Path
    mime_type: str = "audio/wav"
    provider: str = "offline_fallback"


class BhashiniSttProvider:
    """Bhashini ULCA Speech-to-Text provider."""

    async def transcribe(
        self, audio_bytes: bytes, mime_type: str, lang_hint: str | None = None
    ) -> TranscriptResult:
        del audio_bytes, mime_type
        settings = get_settings()
        if not settings.BHASHINI_USER_ID or not settings.BHASHINI_API_KEY:
            raise RuntimeError("Bhashini credentials are not configured.")
        # TODO: confirm Bhashini ULCA pipelineId and inference endpoint contract.
        raise RuntimeError("Bhashini STT endpoint not yet configured.")


class IndicConformerSttFallback:
    """Local/offline AI4Bharat IndicConformer STT fallback."""

    async def transcribe(
        self, audio_bytes: bytes, mime_type: str, lang_hint: str | None = None
    ) -> TranscriptResult:
        del audio_bytes, mime_type
        lang = lang_hint or get_settings().DEFAULT_LANGUAGE
        return TranscriptResult(
            text="[offline audio transcript unavailable without Bhashini ASR]",
            language=lang,
            confidence=0.0,
            provider="indic_conformer_fallback",
        )


class BhashiniTtsProvider:
    """Bhashini ULCA Text-to-Speech provider."""

    async def synthesize(self, text: str, lang: str) -> bytes:
        del text, lang
        settings = get_settings()
        if not settings.BHASHINI_USER_ID or not settings.BHASHINI_API_KEY:
            raise RuntimeError("Bhashini credentials are not configured.")
        # TODO: confirm Bhashini TTS pipelineId and inference endpoint contract.
        raise RuntimeError("Bhashini TTS endpoint not yet configured.")


class LocalTtsFallback:
    """Offline fallback emitting a valid silent WAV placeholder."""

    async def synthesize(self, text: str, lang: str) -> bytes:
        del text, lang
        return _SILENT_WAV_BYTES


class BhashiniTranslationProvider:
    """Bhashini ULCA translation provider."""

    async def translate(self, text: str, source_lang: str, target_lang: str) -> str:
        del text, source_lang, target_lang
        settings = get_settings()
        if not settings.BHASHINI_USER_ID or not settings.BHASHINI_API_KEY:
            raise RuntimeError("Bhashini credentials are not configured.")
        raise RuntimeError("Bhashini translation endpoint not yet configured.")


class IndicTrans2Fallback:
    """Offline IndicTrans2 translation fallback (pass-through when weights unset)."""

    async def translate(self, text: str, source_lang: str, target_lang: str) -> str:
        del source_lang, target_lang
        return text


async def _normalize_to_wav(audio_bytes: bytes, mime_type: str) -> bytes:
    """Convert WhatsApp .ogg/.opus or browser .webm audio to 16kHz mono WAV via ffmpeg."""
    if "wav" in mime_type.lower():
        return audio_bytes
    try:
        proc = await asyncio.create_subprocess_exec(
            "ffmpeg",
            "-hide_banner",
            "-loglevel",
            "error",
            "-i",
            "pipe:0",
            "-ar",
            "16000",
            "-ac",
            "1",
            "-f",
            "wav",
            "pipe:1",
            stdin=asyncio.subprocess.PIPE,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE,
        )
        stdout, _ = await proc.communicate(input=audio_bytes)
        if proc.returncode == 0 and stdout:
            return stdout
    except FileNotFoundError:
        logger.debug("ffmpeg binary not available; passing original audio bytes.")
    return audio_bytes


class SpeechPipeline:
    """Unified STT, TTS (with AUDIO_CACHE_DIR caching), and translation pipeline."""

    def __init__(
        self,
        *,
        stt_primary: Any | None = None,
        stt_fallback: Any | None = None,
        tts_primary: Any | None = None,
        tts_fallback: Any | None = None,
        translator_primary: Any | None = None,
        translator_fallback: Any | None = None,
    ) -> None:
        self._stt_primary = stt_primary or BhashiniSttProvider()
        self._stt_fallback = stt_fallback or IndicConformerSttFallback()
        self._tts_primary = tts_primary or BhashiniTtsProvider()
        self._tts_fallback = tts_fallback or LocalTtsFallback()
        self._translator_primary = translator_primary or BhashiniTranslationProvider()
        self._translator_fallback = translator_fallback or IndicTrans2Fallback()

    async def transcribe_audio(
        self,
        audio_bytes: bytes,
        mime_type: str,
        lang_hint: str | None = None,
    ) -> TranscriptResult:
        wav_bytes = await _normalize_to_wav(audio_bytes, mime_type)
        try:
            return await self._stt_primary.transcribe(wav_bytes, "audio/wav", lang_hint)
        except (RuntimeError, httpx.HTTPError) as exc:
            logger.info("Primary STT unavailable (%s); using fallback.", type(exc).__name__)
            return await self._stt_fallback.transcribe(wav_bytes, "audio/wav", lang_hint)

    async def synthesize_speech(self, text: str, lang: str) -> tuple[str, Path]:
        cache_dir = Path(get_settings().AUDIO_CACHE_DIR)
        audio_id = hashlib.sha256(f"{lang}:{text}".encode()).hexdigest()[:32]
        audio_path = cache_dir / f"{audio_id}.wav"

        if audio_path.exists():
            return audio_id, audio_path

        try:
            audio_bytes = await self._tts_primary.synthesize(text, lang)
        except (RuntimeError, httpx.HTTPError) as exc:
            logger.info("Primary TTS unavailable (%s); using fallback.", type(exc).__name__)
            audio_bytes = await self._tts_fallback.synthesize(text, lang)

        def _write() -> None:
            cache_dir.mkdir(parents=True, exist_ok=True)
            audio_path.write_bytes(audio_bytes)

        await asyncio.to_thread(_write)
        return audio_id, audio_path

    async def translate_text(
        self, text: str, source_lang: str, target_lang: str
    ) -> str:
        if source_lang == target_lang or not text.strip():
            return text
        try:
            return await self._translator_primary.translate(text, source_lang, target_lang)
        except (RuntimeError, httpx.HTTPError) as exc:
            logger.info("Primary translator unavailable (%s); using fallback.", type(exc).__name__)
            return await self._translator_fallback.translate(text, source_lang, target_lang)

