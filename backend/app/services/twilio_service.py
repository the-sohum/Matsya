"""Unified Twilio WhatsApp & SMS messaging service."""

from __future__ import annotations

import asyncio
import logging
import re
from typing import Any, Literal

from twilio.base.exceptions import TwilioRestException
from twilio.rest import Client

from app.core.config import Settings, get_settings

logger = logging.getLogger(__name__)

_PHONE_STRIP_RE = re.compile(r"[\s\-().]")
_E164_RE = re.compile(r"^\+[1-9][0-9]{7,14}$")
_TWILIO_MAX_BODY_CHARS = 1600


def normalize_e164(phone_number: str) -> str:
    """Normalize a phone number to E.164 format, defaulting 10-digit numbers to +91."""
    raw = phone_number.strip()
    while raw.lower().startswith("whatsapp:"):
        raw = raw[len("whatsapp:") :].strip()
    cleaned = _PHONE_STRIP_RE.sub("", raw)
    if re.fullmatch(r"[0-9]{10}", cleaned):
        cleaned = f"+91{cleaned}"
    elif not cleaned.startswith("+") and re.fullmatch(r"[1-9][0-9]{7,14}", cleaned):
        cleaned = f"+{cleaned}"
    if not _E164_RE.fullmatch(cleaned):
        raise ValueError(f"Invalid phone number format for E.164: {phone_number!r}")
    return cleaned


def to_whatsapp_address(phone_number: str) -> str:
    """Format a phone number with Twilio's `whatsapp:` channel prefix."""
    return f"whatsapp:{normalize_e164(phone_number)}"


class TwilioMessagingService:
    """Unified async-friendly Twilio client for SMS, WhatsApp, and critical alerts."""

    def __init__(self, settings: Settings | None = None) -> None:
        self._settings = settings

    def _get_settings(self) -> Settings:
        return self._settings or get_settings()

    @property
    def is_configured(self) -> bool:
        s = self._get_settings()
        return bool(s.TWILIO_ACCOUNT_SID and s.TWILIO_AUTH_TOKEN)

    def _sms_from(self) -> str | None:
        s = self._get_settings()
        return s.TWILIO_SMS_FROM or s.TWILIO_FROM

    def _whatsapp_from(self) -> str | None:
        s = self._get_settings()
        raw = s.TWILIO_WHATSAPP_FROM or s.WHATSAPP_BUSINESS_NUMBER
        if not raw:
            return None
        return to_whatsapp_address(raw)

    def _build_client(self) -> Client:
        s = self._get_settings()
        return Client(s.TWILIO_ACCOUNT_SID, s.TWILIO_AUTH_TOKEN)

    async def send_sms(self, to_number: str, body: str) -> str:
        """Send an SMS via Twilio, falling back to a dry-run SID in local dev."""
        to_e164 = normalize_e164(to_number)
        from_sms = self._sms_from()
        text = body[:_TWILIO_MAX_BODY_CHARS]

        if not self.is_configured or not from_sms:
            logger.info("Twilio SMS dry-run to suffix=%s", to_e164[-4:])
            return f"dry-run-sms-{to_e164[-4:]}"

        from_e164 = normalize_e164(from_sms)

        def _dispatch() -> str:
            client = self._build_client()
            msg = client.messages.create(from_=from_e164, to=to_e164, body=text)
            return str(msg.sid)

        return await asyncio.to_thread(_dispatch)

    async def send_whatsapp(
        self,
        to_number: str,
        body: str,
        media_url: list[str] | None = None,
    ) -> str:
        """Send a WhatsApp message via Twilio, falling back to a dry-run SID in local dev."""
        to_wa = to_whatsapp_address(to_number)
        from_wa = self._whatsapp_from()
        text = body[:_TWILIO_MAX_BODY_CHARS]

        if not self.is_configured or not from_wa:
            logger.info("Twilio WhatsApp dry-run to suffix=%s", to_wa[-4:])
            return f"dry-run-wa-{to_wa[-4:]}"

        def _dispatch() -> str:
            client = self._build_client()
            kwargs: dict[str, Any] = {"from_": from_wa, "to": to_wa, "body": text}
            if media_url:
                kwargs["media_url"] = media_url
            msg = client.messages.create(**kwargs)
            return str(msg.sid)

        return await asyncio.to_thread(_dispatch)

    async def send_alert(
        self,
        to_number: str,
        body: str,
        channel: Literal["whatsapp", "sms", "both"] = "both",
    ) -> dict[str, Any]:
        """Dispatch a critical alert with automatic SMS fallback if WhatsApp fails."""
        if channel == "sms":
            sid = await self.send_sms(to_number, body)
            return {"channel": "sms", "sid": sid, "fallback_used": False}

        wa_error: str | None = None
        try:
            sid = await self.send_whatsapp(to_number, body)
            if channel == "whatsapp":
                return {"channel": "whatsapp", "sid": sid, "fallback_used": False}
            return {"channel": "whatsapp", "sid": sid, "fallback_used": False}
        except (TwilioRestException, RuntimeError, ValueError, OSError) as exc:
            wa_error = str(exc)
            if channel == "whatsapp":
                raise
            logger.warning("Twilio WhatsApp alert failed (%s); falling back to SMS.", wa_error)

        sms_sid = await self.send_sms(to_number, body)
        return {
            "channel": "sms",
            "sid": sms_sid,
            "fallback_used": True,
            "whatsapp_error": wa_error,
        }
