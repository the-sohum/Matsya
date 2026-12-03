# FILE:                  backend/app/whatsapp/webhook.py
# PURPOSE:               FastAPI `/webhooks/whatsapp` router handling Meta Cloud API verification (`GET`) and signed inbound events (`POST`) with deduplication.
# FEATURES:              WhatsApp channel gateway (F22-F26)
# TECH:                  FastAPI `APIRouter`, `BackgroundTasks`, `core/security.py` (`verify_whatsapp_signature`), `whatsapp_message_log` deduplication.
# CONTENTS TO IMPLEMENT:
#   - `GET /webhooks/whatsapp`: verifies `hub.mode == "subscribe"` and `hub.verify_token == settings.WHATSAPP_VERIFY_TOKEN`, returns integer `hub.challenge`
#   - `POST /webhooks/whatsapp`:
#     1. Read raw body bytes and validate `X-Hub-Signature-256` against `WHATSAPP_APP_SECRET` (403 on mismatch)
#     2. Parse `MetaWebhookPayload` and extract `InboundWhatsAppMessage` items
#     3. Deduplicate each `wa_message_id` atomically against `whatsapp_message_log` (`INSERT ... ON CONFLICT DO NOTHING`)
#     4. Enqueue `WhatsAppStateMachine.handle_inbound(...)` in `BackgroundTasks` (opening an independent DB session) and immediately return `200 OK`
# INPUTS:                Meta Cloud API HTTP GET/POST webhook requests.
# OUTPUTS:               Challenge integer or immediate `200 OK` acknowledgement; asynchronous FSM execution.
# CONNECTS TO:           app/core/security.py, app/core/database.py, app/whatsapp/models.py, app/whatsapp/schemas.py, app/whatsapp/state_machine.py, app/main.py.
# DATA NOTES:            Meta requires fast `< 5s` HTTP 200 responses or it retries the webhook aggressively.
# GOTCHAS:               NEVER pass the request-scoped `db: AsyncSession` into `BackgroundTasks` (it closes when HTTP 200 returns); always open a fresh session from `async_session_factory()` inside the background task.
# TODO:                  1) Implement GET verification challenge 2) Implement POST HMAC signature check, `wa_message_id` DB dedup, and background task handoff.
#
# ---- EXTRA NOTES (added during implementation) ----
#   * The HMAC-SHA256 check is written locally (`_valid_signature`) instead of calling `core/security.py`, because that
#     file's `verify_whatsapp_signature` signature has not been shown. Swap it in if you prefer one shared implementation.
#   * Fail closed: a missing `WHATSAPP_APP_SECRET`/`WHATSAPP_VERIFY_TOKEN` rejects the request (403). Local simulation
#     scripts must sign their body with the same secret.
#   * The router declares the full path `/webhooks/whatsapp`, so `main.py` must include it WITHOUT an extra prefix.
#   * A correctly signed body that does not parse is acknowledged with 200 and dropped (a retry could never fix it).
#     A database failure during dedup returns 500 on purpose, so Meta retries and the message is not lost.
#   * Each webhook call becomes ONE background task that handles its messages in order, each with its own DB session.
#   * Messages are claimed in `whatsapp_message_log` before processing. If processing then crashes, Meta will not
#     retry; the state machine sends the user a generic "please try again" reply instead.
#   * Status callbacks (sent/delivered/read) contain no messages and are simply acknowledged.
#   * TODO: pass the real STT/TTS providers from `voice_rag/speech.py` into `build_state_machine()` (their names are not
#     known yet). Without them, voice notes get a polite "send text" reply. Also pass kn/hi SOS keywords there.

"""Meta WhatsApp Cloud API webhook endpoints."""

from __future__ import annotations

import hashlib
import hmac
import logging
from functools import lru_cache

from fastapi import APIRouter, BackgroundTasks, Depends, Query, Request
from fastapi.responses import PlainTextResponse
from pydantic import ValidationError
from sqlalchemy.dialects.postgresql import insert as pg_insert
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import get_settings
from app.core.database import async_session_factory, get_db
from app.core.exceptions import AuthorizationError, ValidationDomainError
from app.core.protocols import MessagingProvider
from app.whatsapp.client import build_messaging_provider
from app.whatsapp.models import MessageDirection, WhatsAppMessageLog
from app.whatsapp.schemas import (
    InboundWhatsAppMessage,
    MetaWebhookPayload,
    extract_inbound_messages,
)
from app.whatsapp.state_machine import WhatsAppStateMachine

logger = logging.getLogger(__name__)

__all__ = ["router"]

router = APIRouter(tags=["whatsapp"])

SIGNATURE_HEADER = "X-Hub-Signature-256"


# --------------------------------------------------------------------------------------
# Shared singletons (built lazily so importing this module needs no credentials)
# --------------------------------------------------------------------------------------
@lru_cache
def get_messaging_provider() -> MessagingProvider:
    return build_messaging_provider()


@lru_cache
def build_state_machine() -> WhatsAppStateMachine:
    # TODO: wire stt=/tts= from voice_rag/speech.py and sos_keywords= (kn/hi) once those are decided.
    return WhatsAppStateMachine()


# --------------------------------------------------------------------------------------
# Helpers
# --------------------------------------------------------------------------------------
def _valid_signature(raw_body: bytes, header: str | None, secret: str) -> bool:
    """Check `X-Hub-Signature-256: sha256=<hex>` (HMAC-SHA256 of the raw body, keyed with the app secret)."""
    if not header or not header.startswith("sha256="):
        return False
    expected = hmac.new(secret.encode("utf-8"), raw_body, hashlib.sha256).hexdigest()
    return hmac.compare_digest(expected.encode("ascii"), header[len("sha256="):].strip().encode("utf-8"))


async def _claim_message(db: AsyncSession, msg: InboundWhatsAppMessage) -> bool:
    """Atomically record the message. False means it was already seen (Meta retry or duplicate)."""
    statement = (
        pg_insert(WhatsAppMessageLog)
        .values(
            wa_message_id=msg.wa_message_id,
            direction=MessageDirection.INBOUND.value,
            phone_number=msg.from_phone,
            wa_user_id=msg.from_user_id,
            message_type=msg.msg_type,
            payload_jsonb=msg.model_dump(mode="json"),
        )
        .on_conflict_do_nothing(index_elements=[WhatsAppMessageLog.wa_message_id])
        .returning(WhatsAppMessageLog.id)
    )
    return (await db.execute(statement)).scalar_one_or_none() is not None


async def _process_messages(messages: list[InboundWhatsAppMessage]) -> None:
    """Background task. Opens its OWN session per message; never reuses the request's session."""
    machine = build_state_machine()
    messaging = get_messaging_provider()
    for msg in messages:
        try:
            async with async_session_factory() as db:
                await machine.handle_inbound(db, msg, messaging)
        except Exception:
            logger.exception("WhatsApp message processing failed (wa_message_id=%s)", msg.wa_message_id)


# --------------------------------------------------------------------------------------
# Endpoints
# --------------------------------------------------------------------------------------
@router.get("/webhooks/whatsapp", response_class=PlainTextResponse)
async def verify_webhook(
    hub_mode: str | None = Query(default=None, alias="hub.mode"),
    hub_verify_token: str | None = Query(default=None, alias="hub.verify_token"),
    hub_challenge: str | None = Query(default=None, alias="hub.challenge"),
) -> PlainTextResponse:
    """Meta's one-time subscription handshake: echo the challenge integer if the token matches."""
    expected = get_settings().WHATSAPP_VERIFY_TOKEN
    if (
        hub_mode != "subscribe"
        or not expected
        or not hub_verify_token
        or not hmac.compare_digest(hub_verify_token.encode("utf-8"), expected.encode("utf-8"))
    ):
        raise AuthorizationError("Webhook verification failed.")
    try:
        challenge = int(hub_challenge or "")
    except ValueError as exc:
        raise ValidationDomainError("hub.challenge must be an integer.") from exc
    return PlainTextResponse(str(challenge))


@router.post("/webhooks/whatsapp")
async def receive_webhook(
    request: Request,
    background_tasks: BackgroundTasks,
    db: AsyncSession = Depends(get_db),
) -> dict[str, str]:
    """Signed inbound events: verify, parse, deduplicate, hand off, and answer 200 immediately."""
    secret = get_settings().WHATSAPP_APP_SECRET
    raw_body = await request.body()  # the signature covers the exact bytes, so read them before any parsing
    if not secret or not _valid_signature(raw_body, request.headers.get(SIGNATURE_HEADER), secret):
        raise AuthorizationError("Invalid webhook signature.")

    try:
        payload = MetaWebhookPayload.model_validate_json(raw_body)
        messages = extract_inbound_messages(payload)
    except ValidationError:
        logger.warning("Ignoring a signed WhatsApp webhook with an unparseable body.")
        return {"status": "ignored"}

    fresh = [msg for msg in messages if await _claim_message(db, msg)]
    await db.commit()

    if fresh:
        background_tasks.add_task(_process_messages, fresh)
    return {"status": "ok"}