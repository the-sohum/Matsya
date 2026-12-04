"""Twilio WhatsApp & SMS inbound webhook endpoints."""

from __future__ import annotations

import logging
import re
from datetime import UTC, datetime
from functools import lru_cache

from fastapi import APIRouter, BackgroundTasks, Depends, Request
from fastapi.responses import Response
from sqlalchemy.dialects.postgresql import insert as pg_insert
from sqlalchemy.ext.asyncio import AsyncSession
from twilio.request_validator import RequestValidator

from app.core.config import get_settings
from app.core.database import async_session_factory, get_db
from app.core.exceptions import AuthorizationError
from app.core.protocols import MessagingProvider
from app.services.twilio_service import normalize_e164
from app.users.service import UserService
from app.whatsapp.client import build_messaging_provider
from app.whatsapp.models import MessageDirection, WhatsAppMessageLog
from app.whatsapp.schemas import InboundWhatsAppMessage
from app.whatsapp.state_machine import WhatsAppStateMachine

logger = logging.getLogger(__name__)

__all__ = ["router"]

router = APIRouter(tags=["whatsapp"])

TWILIO_SIGNATURE_HEADER = "X-Twilio-Signature"
_EMPTY_TWIML = '<?xml version="1.0" encoding="UTF-8"?><Response></Response>'
_VERIFIED_TWIML = (
    '<?xml version="1.0" encoding="UTF-8"?>'
    "<Response><Message>"
    "Matsya Coastal Safety: Verified! Return to the app to continue."
    "</Message></Response>"
)
_LOGIN_CODE_RE = re.compile(r"^\s*(?:LOGIN\s+)?([A-Za-z0-9]{8})\s*$", re.IGNORECASE)


@lru_cache
def get_messaging_provider() -> MessagingProvider:
    return build_messaging_provider()


@lru_cache
def build_state_machine() -> WhatsAppStateMachine:
    return WhatsAppStateMachine()


def _reconstruct_public_url(request: Request) -> str:
    """Reconstruct Twilio-signed public URL behind ngrok/reverse proxies."""
    proto = request.headers.get("X-Forwarded-Proto", "").split(",")[0].strip()
    host = request.headers.get("X-Forwarded-Host", "").split(",")[0].strip()
    if proto and host:
        base = f"{proto}://{host}{request.url.path}"
        return f"{base}?{request.url.query}" if request.url.query else base
    return str(request.url)


def _validate_twilio_signature(
    request: Request, form_params: dict[str, str], auth_token: str | None
) -> bool:
    """Validate X-Twilio-Signature using Twilio's RequestValidator when configured."""
    if not auth_token:
        return True
    signature = request.headers.get(TWILIO_SIGNATURE_HEADER)
    if not signature:
        return False
    validator = RequestValidator(auth_token)
    public_url = _reconstruct_public_url(request)
    if validator.validate(public_url, form_params, signature):
        return True
    raw_url = str(request.url)
    return raw_url != public_url and bool(validator.validate(raw_url, form_params, signature))


async def _claim_message(db: AsyncSession, msg: InboundWhatsAppMessage) -> bool:
    """Atomically claim MessageSid to prevent duplicate processing on webhook retries."""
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
    machine = build_state_machine()
    messaging = get_messaging_provider()
    for msg in messages:
        try:
            async with async_session_factory() as db:
                await machine.handle_inbound(db, msg, messaging)
        except Exception:
            logger.exception(
                "Inbound Twilio message handling failed (message_sid=%s)", msg.wa_message_id
            )


@router.post("/webhooks/whatsapp")
async def receive_twilio_webhook(
    request: Request,
    background_tasks: BackgroundTasks,
    db: AsyncSession = Depends(get_db),
) -> Response:
    """Receive Twilio application/x-www-form-urlencoded WhatsApp/SMS webhook."""
    form = await request.form()
    params: dict[str, str] = {str(k): str(v) for k, v in form.items()}

    settings = get_settings()
    if not _validate_twilio_signature(request, params, settings.TWILIO_AUTH_TOKEN):
        raise AuthorizationError("Invalid Twilio webhook signature.")

    message_sid = params.get("MessageSid") or params.get("SmsMessageSid") or ""
    raw_from = params.get("From") or ""
    if not message_sid or not raw_from:
        return Response(content=_EMPTY_TWIML, media_type="application/xml")

    from_phone = normalize_e164(raw_from)
    body_text = params.get("Body", "").strip()
    lat_str = params.get("Latitude")
    lon_str = params.get("Longitude")
    num_media = int(params.get("NumMedia") or "0")

    now = datetime.now(UTC)
    if lat_str and lon_str:
        inbound = InboundWhatsAppMessage(
            wa_message_id=message_sid,
            from_phone=from_phone,
            from_user_id=raw_from,
            msg_type="location",
            lat=float(lat_str),
            lon=float(lon_str),
            timestamp=now,
        )
    elif num_media > 0 and params.get("MediaUrl0"):
        inbound = InboundWhatsAppMessage(
            wa_message_id=message_sid,
            from_phone=from_phone,
            from_user_id=raw_from,
            msg_type="audio",
            media_id=params.get("MediaUrl0"),
            mime_type=params.get("MediaContentType0"),
            timestamp=now,
        )
    else:
        inbound = InboundWhatsAppMessage(
            wa_message_id=message_sid,
            from_phone=from_phone,
            from_user_id=raw_from,
            msg_type="text",
            text=body_text,
            timestamp=now,
        )

    claimed = await _claim_message(db, inbound)
    if claimed and inbound.msg_type == "text":
        code_match = _LOGIN_CODE_RE.fullmatch(body_text)
        if code_match:
            verified = await UserService().verify_whatsapp_web_login_code(
                db, from_phone, code_match.group(1)
            )
            if verified:
                return Response(content=_VERIFIED_TWIML, media_type="application/xml")

    await db.commit()
    if claimed:
        background_tasks.add_task(_process_messages, [inbound])

    return Response(content=_EMPTY_TWIML, media_type="application/xml")
