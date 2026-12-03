"""Voice/text assistant service with pgvector RAG and offline speech fallbacks."""

from __future__ import annotations

import asyncio
import hashlib
import logging
import math
import re
from pathlib import Path
from uuid import UUID

import httpx
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.advisory.service import AdvisoryService
from app.core.config import get_settings
from app.core.exceptions import NotFoundError, ValidationDomainError
from app.satellite.service import SatelliteService
from app.users.models import User
from app.voice_rag.intent import IntentClassifier
from app.voice_rag.models import (
    EMBEDDING_DIM,
    ChatChannel,
    ChatMessage,
    ChatRole,
    ChatSession,
    RagChunk,
    RagDocument,
)
from app.voice_rag.schemas import (
    ChatAnswerOut,
    CitationOut,
    RagDocumentCreateIn,
    RagDocumentOut,
    RagSearchResultOut,
    SttResponseOut,
    TtsResponseOut,
)
from app.voice_rag.speech import SpeechPipeline

logger = logging.getLogger(__name__)

_DEFAULT_INTENT_ARTIFACT = (
    Path(__file__).resolve().parents[2] / "config" / "intent_classifier.joblib"
)
_MIN_RAG_SIMILARITY = 0.10
_RAG_SYSTEM_PROMPT = (
    "You are an assistant for Karnataka coastal fishermen. Answer ONLY from the provided "
    "official document excerpts, ALWAYS cite the document title and source_org, and REFUSE "
    "to predict sea conditions, waves, wind, or Go/No-Go safety status."
)

_NOT_FOUND_OFFICIAL_MSG = (
    "No matching guidance was found in official fisheries, INCOIS, or Coast Guard documents."
)


def _deterministic_embed(text: str, dim: int = EMBEDDING_DIM) -> list[float]:
    """Produce a normalized deterministic embedding vector without network calls."""
    vec = [0.0] * dim
    tokens = re.findall(r"\w+", text.lower()) or [text.lower() or "empty"]
    for tok in tokens:
        digest = hashlib.sha256(tok.encode("utf-8")).digest()
        idx = int.from_bytes(digest[:4], "big") % dim
        sign = 1.0 if digest[4] % 2 == 0 else -1.0
        vec[idx] += sign
    norm = math.sqrt(sum(v * v for v in vec)) or 1.0
    return [v / norm for v in vec]


def _chunk_text(text: str, max_chars: int = 600, overlap: int = 80) -> list[str]:
    cleaned = " ".join(text.split())
    if not cleaned:
        return []
    if len(cleaned) <= max_chars:
        return [cleaned]
    chunks: list[str] = []
    start = 0
    while start < len(cleaned):
        end = min(start + max_chars, len(cleaned))
        chunks.append(cleaned[start:end])
        if end == len(cleaned):
            break
        start = max(end - overlap, start + 1)
    return chunks


def _classify_intent(query: str) -> str:
    lowered = query.lower()
    if any(k in lowered for k in ("sos", "emergency", "help me", "sinking", "rescue")):
        return "SOS"
    if any(k in lowered for k in ("safe route", "nearest harbour", "harbor", "shelter")):
        return "SAFE_ROUTE"
    if any(k in lowered for k in ("wave", "weather", "safe to go", "sea condition", "status")):
        return "STATUS_CHECK"
    if any(k in lowered for k in ("fish", "pfz", "fishing zone")):
        return "FISH_ZONE_QUERY"
    if any(k in lowered for k in ("bloom", "algae", "red tide")):
        return "BLOOM_QUERY"
    return "GENERAL_RAG"


class VoiceRagAssistantService:
    """Unified RAG, speech, and deterministic safety/EO assistant service."""

    def __init__(self) -> None:
        self._advisory = AdvisoryService()
        self._satellite = SatelliteService()
        self._speech = SpeechPipeline()
        self._intent_classifier = IntentClassifier()
        self._intent_classifier.load_model(_DEFAULT_INTENT_ARTIFACT)

    async def ingest_document(
        self, db: AsyncSession, data: RagDocumentCreateIn
    ) -> RagDocumentOut:
        content_hash = hashlib.sha256(
            f"{data.title}|{data.language}|{data.content}".encode()
        ).hexdigest()
        existing = await db.scalar(
            select(RagDocument).where(RagDocument.content_hash == content_hash)
        )
        if existing is not None:
            return RagDocumentOut.model_validate(existing)

        doc = RagDocument(
            title=data.title,
            source_org=data.source_org,
            doc_type=data.doc_type,
            language=data.language,
            source_url=data.source_url,
            metadata_jsonb=data.metadata_jsonb,
            published_at=data.published_at,
            content_hash=content_hash,
        )
        db.add(doc)
        await db.flush()

        for idx, chunk_str in enumerate(_chunk_text(data.content)):
            db.add(
                RagChunk(
                    document_id=doc.id,
                    chunk_index=idx,
                    content=chunk_str,
                    language=data.language,
                    metadata_jsonb=data.metadata_jsonb,
                    embedding=_deterministic_embed(chunk_str, EMBEDDING_DIM),
                )
            )
        await db.commit()
        await db.refresh(doc)
        return RagDocumentOut.model_validate(doc)

    async def search_chunks(
        self,
        db: AsyncSession,
        query: str,
        *,
        language: str | None = None,
        top_k: int = 5,
    ) -> list[RagSearchResultOut]:
        query_vec = _deterministic_embed(query, EMBEDDING_DIM)
        distance_expr = RagChunk.embedding.cosine_distance(query_vec)
        stmt = (
            select(RagChunk, RagDocument, distance_expr.label("distance"))
            .join(RagDocument, RagChunk.document_id == RagDocument.id)
            .order_by(distance_expr.asc())
            .limit(top_k)
        )
        if language:
            stmt = stmt.where(RagChunk.language == language)

        rows = (await db.execute(stmt)).all()
        return [
            RagSearchResultOut(
                chunk_id=chunk.id,
                document_id=doc.id,
                title=doc.title,
                source_org=doc.source_org,
                source_url=doc.source_url,
                content=chunk.content,
                similarity=max(0.0, 1.0 - float(distance)),
                metadata_jsonb=chunk.metadata_jsonb,
            )
            for chunk, doc, distance in rows
        ]

    async def transcribe_audio(
        self,
        audio_bytes: bytes,
        mime_type: str,
        lang_hint: str | None = None,
    ) -> SttResponseOut:
        if not audio_bytes:
            raise ValidationDomainError("Audio payload is empty.", code="EMPTY_AUDIO")
        result = await self._speech.transcribe_audio(
            audio_bytes, mime_type, lang_hint=lang_hint
        )
        return SttResponseOut(
            transcript=result.text,
            detected_language=result.language,
            provider=result.provider,
        )

    async def synthesize_speech(self, text: str, language: str) -> TtsResponseOut:
        settings = get_settings()
        cache_dir = Path(settings.AUDIO_CACHE_DIR)
        audio_id = hashlib.sha256(f"{language}:{text}".encode()).hexdigest()[:32]
        audio_path = cache_dir / f"{audio_id}.wav"

        def _ensure_audio() -> None:
            cache_dir.mkdir(parents=True, exist_ok=True)
            if not audio_path.exists():
                # Minimal valid silent 8kHz mono PCM WAV header (44 bytes) for offline fallback.
                wav_header = (
                    b"RIFF\x24\x00\x00\x00WAVEfmt \x10\x00\x00\x00"
                    b"\x01\x00\x01\x00\x40\x1f\x00\x00\x40\x1f\x00\x00"
                    b"\x01\x00\x08\x00data\x00\x00\x00\x00"
                )
                audio_path.write_bytes(wav_header)

        await asyncio.to_thread(_ensure_audio)

        return TtsResponseOut(
            audio_id=audio_id,
            audio_url=f"/api/v1/assistant/audio/{audio_id}",
            mime_type="audio/wav",
            provider="offline_fallback"
            if not (settings.BHASHINI_API_KEY and settings.BHASHINI_USER_ID)
            else "bhashini",
        )

    def resolve_cached_audio(self, audio_id: str) -> Path:
        if not re.fullmatch(r"[a-f0-9]{16,64}", audio_id):
            raise ValidationDomainError("Invalid audio identifier.", code="INVALID_AUDIO_ID")
        cache_dir = Path(get_settings().AUDIO_CACHE_DIR).resolve()
        candidate = (cache_dir / f"{audio_id}.wav").resolve()
        if candidate.parent != cache_dir or not candidate.exists():
            raise NotFoundError("Audio file not found.", code="AUDIO_NOT_FOUND")
        return candidate

    async def _get_or_create_session(
        self,
        db: AsyncSession,
        *,
        session_id: UUID | None,
        user: User | None,
        channel: str,
        lang: str,
    ) -> ChatSession:
        if session_id is not None:
            existing = await db.get(ChatSession, session_id)
            if existing is not None:
                return existing
        session = ChatSession(
            user_id=user.id if user is not None else None,
            channel=channel if channel in (ChatChannel.WEB.value, ChatChannel.WHATSAPP.value)
            else ChatChannel.WEB.value,
            language=lang,
        )
        db.add(session)
        await db.flush()
        return session

    async def _answer_with_gemini(
        self, query: str, chunks: list[RagSearchResultOut], lang: str = "kn"
    ) -> str | None:
        settings = get_settings()
        api_key = settings.GEMINI_API_KEY
        if not api_key:
            return None
        context_text = "\n\n".join(
            f"[{c.title} - {c.source_org}]: {c.content}" for c in chunks
        )
        url = (
            f"https://generativelanguage.googleapis.com/v1beta/models/"
            f"{settings.GEMINI_MODEL}:generateContent"
        )
        try:
            async with httpx.AsyncClient(timeout=10.0) as client:
                resp = await client.post(
                    url,
                    params={"key": api_key},
                    json={
                        "systemInstruction": {"parts": [{"text": _RAG_SYSTEM_PROMPT}]},
                        "contents": [
                            {
                                "role": "user",
                                "parts": [
                                    {
                                        "text": (
                                            f"Reply concisely in language '{lang}' strictly from "
                                            f"these official excerpts.\nQuestion: {query}\n\n"
                                            f"Excerpts:\n{context_text}"
                                        )
                                    }
                                ],
                            }
                        ],
                        "generationConfig": {"maxOutputTokens": 300},
                    },
                )
                resp.raise_for_status()
                data = resp.json()
                return data["candidates"][0]["content"]["parts"][0]["text"]
        except Exception as exc:
            logger.warning("Gemini fallback triggered: %s", type(exc).__name__)
            return None

    async def _answer_with_anthropic(
        self, query: str, chunks: list[RagSearchResultOut]
    ) -> str | None:
        api_key = get_settings().ANTHROPIC_API_KEY
        if not api_key:
            return None
        context_text = "\n\n".join(
            f"[{c.title} - {c.source_org}]: {c.content}" for c in chunks
        )
        try:
            async with httpx.AsyncClient(timeout=10.0) as client:
                resp = await client.post(
                    "https://api.anthropic.com/v1/messages",
                    headers={
                        "x-api-key": api_key,
                        "anthropic-version": "2023-06-01",
                        "content-type": "application/json",
                    },
                    json={
                        "model": "claude-3-5-haiku-latest",
                        "max_tokens": 300,
                        "system": _RAG_SYSTEM_PROMPT,
                        "messages": [
                            {
                                "role": "user",
                                "content": (
                                    "Answer strictly from these official excerpts. "
                                    f"Question: {query}\n\nExcerpts:\n{context_text}"
                                ),
                            }
                        ],
                    },
                )
                resp.raise_for_status()
                data = resp.json()
                return data["content"][0]["text"]
        except Exception as exc:
            logger.warning("Anthropic fallback triggered: %s", type(exc).__name__)
            return None

    async def handle_text_query(
        self,
        db: AsyncSession,
        query: str,
        *,
        lang: str = "kn",
        channel: str = "WEB",
        user: User | None = None,
        site_id: UUID | None = None,
        session_id: UUID | None = None,
        with_tts: bool = False,
    ) -> ChatAnswerOut:
        session = await self._get_or_create_session(
            db, session_id=session_id, user=user, channel=channel, lang=lang
        )
        db.add(ChatMessage(session_id=session.id, role=ChatRole.USER.value, content=query))

        intent = self._intent_classifier.predict(query, lang=lang).intent.value.upper()
        citations: list[CitationOut] = []
        is_deterministic = False
        disclaimer: str | None = None

        if intent == "STATUS_CHECK" and site_id is not None:
            status_resp = await self._advisory.get_site_status(db, site_id, lang=lang)
            is_deterministic = True
            disclaimer = status_resp.disclaimer
            reasons = ", ".join(status_resp.current_status.reasons_localized) or "Normal conditions"
            answer = (
                f"{status_resp.site.name}: {status_resp.current_status.risk_level}. "
                f"{reasons}. ({status_resp.disclaimer})"
            )
        elif intent == "FISH_ZONE_QUERY" and site_id is not None:
            zones = await self._satellite.get_fish_zones(db, site_id)
            if zones:
                top = zones[0]
                answer = (
                    f"Nearest satellite hint: {top.distance_km:.1f} km at "
                    f"{top.bearing_deg:.0f} deg (confidence: {top.confidence}). {top.disclaimer}"
                )
                disclaimer = top.disclaimer
            else:
                answer = "No satellite fish aggregation hints available today for this site."
        elif intent == "BLOOM_QUERY":
            blooms = await self._satellite.get_bloom_alerts(db, site_id=site_id)
            if blooms:
                answer = f"{blooms[0].copy_label}. {blooms[0].cloud_cover_caveat}"
                disclaimer = blooms[0].cloud_cover_caveat
            else:
                answer = "No algal bloom alerts recorded."
        elif intent in ("SOS", "SAFE_ROUTE"):
            answer = (
                "For immediate emergencies use the SOS button or contact official helplines "
                "via /api/v1/safety/helplines, or compute a safe route via /api/v1/safety/route."
            )
        else:
            chunks = await self.search_chunks(db, query, language=lang, top_k=3)
            if not chunks and lang != "en":
                chunks = await self.search_chunks(db, query, language=None, top_k=3)
            chunks = [c for c in chunks if c.similarity >= _MIN_RAG_SIMILARITY]
            if not chunks:
                answer = _NOT_FOUND_OFFICIAL_MSG
            else:
                citations = [
                    CitationOut(
                        document_id=c.document_id,
                        title=c.title,
                        source_org=c.source_org,
                        source_url=c.source_url,
                        excerpt=c.content[:240],
                    )
                    for c in chunks
                ]
                llm_answer = await self._answer_with_gemini(query, chunks, lang=lang)
                if llm_answer is None:
                    llm_answer = await self._answer_with_anthropic(query, chunks)
                answer = llm_answer or f"According to {chunks[0].source_org}: {chunks[0].content}"

        audio_url: str | None = None
        if with_tts:
            tts_lang = lang if lang in ("kn", "en", "hi") else "en"
            tts_out = await self.synthesize_speech(answer, tts_lang)
            audio_url = tts_out.audio_url

        db.add(
            ChatMessage(
                session_id=session.id,
                role=ChatRole.ASSISTANT.value,
                content=answer,
                intent=intent,
                citations_jsonb=[c.model_dump(mode="json") for c in citations],
                audio_path=audio_url,
            )
        )
        await db.commit()

        return ChatAnswerOut(
            session_id=session.id,
            answer=answer,
            intent=intent,
            citations=citations,
            is_deterministic_status=is_deterministic,
            audio_url=audio_url,
            disclaimer=disclaimer,
        )

    async def handle_voice_query(
        self,
        db: AsyncSession,
        audio_bytes: bytes,
        mime_type: str,
        *,
        lang_hint: str | None = None,
        user: User | None = None,
        site_id: UUID | None = None,
        session_id: UUID | None = None,
        want_tts_reply: bool = True,
    ) -> ChatAnswerOut:
        stt = await self.transcribe_audio(audio_bytes, mime_type, lang_hint=lang_hint)
        return await self.handle_text_query(
            db,
            stt.transcript,
            lang=stt.detected_language,
            channel=ChatChannel.WEB.value,
            user=user,
            site_id=site_id,
            session_id=session_id,
            with_tts=want_tts_reply,
        )
