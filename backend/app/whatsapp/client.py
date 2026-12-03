# FILE:                  backend/app/whatsapp/client.py
# PURPOSE:               Async WhatsApp Cloud API client and Twilio SMS fallback adapter implementing `MessagingProvider`, enforcing 24h window & template rules.
# FEATURES:              Daily messages (F3), Urgent alerts (F4), SOS (F16), Contacts opt-in (F18), Check-in (F20), WhatsApp channel (F22-F26)
# TECH:                  `httpx.AsyncClient` (Meta Graph API, base/version `TODO: confirm`), `twilio` SDK / REST fallback.
# CONTENTS TO IMPLEMENT:
#   - `class WhatsAppCloudClient(MessagingProvider)`:
#     * `async def send_text(to, body, session_last_inbound_at: datetime | None = None)` (checks 24h window before free-form send)
#     * `async def send_interactive_buttons(to, body, buttons: list[InteractiveButton])`
#     * `async def send_interactive_list(to, body, button_label, sections: list[InteractiveListSection])`
#     * `async def send_template(to, template_name: str, lang: str, params: list[str])` (validates template exists & checks approval flag)
#     * `async def send_audio(to, audio_bytes: bytes, mime_type: str)` (uploads media to Meta Media API, sends audio message)
#     * `async def download_media(media_id: str) -> tuple[bytes, str]` (downloads inbound voice notes for STT)
#   - `class TwilioSmsFallback`: sends concise localized SMS via `TWILIO_ACCOUNT_SID`/`TWILIO_AUTH_TOKEN`/`TWILIO_FROM` when WhatsApp delivery fails
#   - `class CompositeMessagingProvider(MessagingProvider)`: tries WhatsApp first and falls back to Twilio SMS on failure for critical alerts
# INPUTS:                `WHATSAPP_TOKEN`, `WHATSAPP_PHONE_NUMBER_ID`, `TWILIO_*` from `Settings`; `whatsapp_sessions.last_inbound_at`.
# OUTPUTS:               Outbound Meta Graph API / Twilio HTTP calls and delivery status.
# CONNECTS TO:           app/core/protocols.py, app/whatsapp/templates.py, app/alerts/service.py, app/safety/sos.py, app/safety/trips.py, app/whatsapp/state_machine.py.
# DATA NOTES:            Meta Graph API endpoint version (`TODO: confirm`) and media upload limits apply.
# GOTCHAS:               NEVER send non-template free-form text outside the 24-hour customer service window—Meta will reject with policy errors.
# TODO:                  1) Implement Meta Graph API text, button, list, template, and media download/upload methods 2) Implement 24h window guard 3) Implement Twilio SMS fallback.

# FILE:                  backend/app/whatsapp/client.py
# PURPOSE:               Async WhatsApp Cloud API client and Twilio SMS fallback adapter implementing `MessagingProvider`, enforcing 24h window & template rules.
# FEATURES:              Daily messages (F3), Urgent alerts (F4), SOS (F16), Contacts opt-in (F18), Check-in (F20), WhatsApp channel (F22-F26)
# TECH:                  `httpx.AsyncClient` (Meta Graph API, base/version from Settings: `TODO: confirm`), Twilio REST over httpx.
# CONNECTS TO:           app/core/protocols.py, app/whatsapp/templates.py, app/alerts/service.py, app/safety/sos.py, app/safety/trips.py, app/whatsapp/state_machine.py.
#
# DATA NOTES:            Meta Graph API endpoint version (`TODO: confirm`) and media upload limits apply.
# GOTCHAS:               NEVER send non-template free-form text outside the 24-hour customer service window; Meta will
#                        reject with policy errors. Every free-form send therefore needs `session_last_inbound_at`,
#                        and a missing value is treated as "window closed".
#
# ERROR POLICY:          Delivery problems (network, Meta/Twilio errors, closed window, unapproved template, missing
#                        credentials) come back as `SendResult(accepted=False, error=...)` so the composite provider can
#                        fall back to SMS. Caller bugs (bad phone, bad template name, wrong parameter count, oversize
#                        payloads) raise `ValidationDomainError`. `download_media` raises `ExternalProviderError`.
#                        Message bodies and phone numbers are never logged; tokens never leave the Authorization header.

"""Async WhatsApp Cloud API client, Twilio SMS fallback and composite provider."""

from __future__ import annotations

import logging
import re
from collections.abc import Sequence
from datetime import UTC, datetime, timedelta
from typing import Any

import httpx
from pydantic import ValidationError

from app.core.config import Settings, get_settings
from app.core.exceptions import ExternalProviderError, ValidationDomainError
from app.core.protocols import (
    InteractiveButton,
    ListSection,
    MessagingProvider,
    SendResult,
    SMSProvider,
)
from app.users.schemas import normalize_phone_number
from app.whatsapp import schemas as wa_schemas
from app.whatsapp import templates as wa_templates

logger = logging.getLogger(__name__)

__all__ = [
    "CUSTOMER_SERVICE_WINDOW",
    "CompositeMessagingProvider",
    "TwilioSmsFallback",
    "WhatsAppCloudClient",
    "build_messaging_provider",
    "is_within_service_window",
]

WHATSAPP = "whatsapp"
TWILIO = "twilio"

# Meta's customer service window: free-form messages are only allowed for 24h after the user's last inbound message.
CUSTOMER_SERVICE_WINDOW = timedelta(hours=24)

_MAX_TEXT_CHARS = 4096                       # WhatsApp text body limit
_MAX_MEDIA_BYTES = 16 * 1024 * 1024          # TODO: confirm Meta audio upload/download limit
_AUDIO_MIME_TYPES = {                        # TODO: confirm against current Meta supported audio formats
    "audio/aac": "voice.aac",
    "audio/mp4": "voice.m4a",
    "audio/mpeg": "voice.mp3",
    "audio/amr": "voice.amr",
    "audio/ogg": "voice.ogg",                # Meta accepts OGG only with the OPUS codec
}
_MEDIA_ID = re.compile(r"^[A-Za-z0-9_-]{1,128}$")

_TWILIO_API_BASE = "https://api.twilio.com/2010-04-01"
_TWILIO_MAX_BODY_CHARS = 1600


# --------------------------------------------------------------------------------------
# Helpers
# --------------------------------------------------------------------------------------
def is_within_service_window(last_inbound_at: datetime | None, now: datetime | None = None) -> bool:
    """True if a free-form message may be sent. Unknown (None) counts as closed. Naive datetimes are read as UTC."""
    if last_inbound_at is None:
        return False
    if last_inbound_at.tzinfo is None:
        last_inbound_at = last_inbound_at.replace(tzinfo=UTC)
    return (now or datetime.now(UTC)) - last_inbound_at < CUSTOMER_SERVICE_WINDOW


def _recipient(to: str) -> str:
    try:
        return normalize_phone_number(to)
    except ValueError as exc:
        raise ValidationDomainError("Recipient phone number is invalid.", code="INVALID_RECIPIENT") from exc


def _as_domain_error(exc: ValueError) -> ValidationDomainError:
    """Convert a pydantic/ValueError into a client-safe error without echoing the offending input."""
    errors: list[dict[str, str]] = []
    if isinstance(exc, ValidationError):
        errors = [
            {"loc": ".".join(str(p) for p in e.get("loc", ())), "message": str(e.get("msg", ""))}
            for e in exc.errors()
        ]
    return ValidationDomainError("Invalid WhatsApp message.", code="INVALID_MESSAGE", details={"errors": errors})


def _envelope(to: str, msg_type: str, content: dict[str, Any]) -> dict[str, Any]:
    return {
        "messaging_product": "whatsapp",
        "recipient_type": "individual",
        "to": _recipient(to),
        "type": msg_type,
        msg_type: content,
    }


def _safe_json(response: httpx.Response) -> dict[str, Any]:
    try:
        data = response.json()
    except ValueError:
        return {}
    return data if isinstance(data, dict) else {}


def _failure(provider: str, error: str) -> SendResult:
    return SendResult(provider=provider, accepted=False, error=error)


def _meta_error_text(response: httpx.Response) -> str:
    """Compact error text from Meta's error object. Free-text `message` is left out because it can echo user data."""
    err = _safe_json(response).get("error")
    err = err if isinstance(err, dict) else {}
    parts = [f"HTTP {response.status_code}"]
    for key in ("code", "error_subcode", "type"):
        if err.get(key) is not None:
            parts.append(f"{key}={err[key]}")
    return " ".join(parts)


# --------------------------------------------------------------------------------------
# WhatsApp Cloud API
# --------------------------------------------------------------------------------------
class WhatsAppCloudClient(MessagingProvider):
    """Meta WhatsApp Cloud API client.

    The Graph base URL and version are read from `Settings.WHATSAPP_GRAPH_BASE_URL` and
    `Settings.WHATSAPP_GRAPH_API_VERSION` (TODO: confirm values; add the fields to Settings and .env.example).
    """

    def __init__(
        self,
        settings: Settings | None = None,
        *,
        http_client: httpx.AsyncClient | None = None,
        timeout_s: float = 15.0,
        allow_unapproved_templates: bool = False,
    ) -> None:
        self._settings = settings or get_settings()
        self._owns_client = http_client is None
        self._http = http_client or httpx.AsyncClient(timeout=timeout_s, follow_redirects=True)
        # Local development only: Meta still rejects genuinely unapproved templates.
        self._allow_unapproved = allow_unapproved_templates

    async def aclose(self) -> None:
        if self._owns_client:
            await self._http.aclose()

    # ---- configuration / transport -------------------------------------------------
    def _graph_url(self, path: str) -> str:
        base = getattr(self._settings, "WHATSAPP_GRAPH_BASE_URL", None)
        version = getattr(self._settings, "WHATSAPP_GRAPH_API_VERSION", None)
        if not base or not version:
            raise ExternalProviderError(
                "WhatsApp Graph API base URL/version is not configured.", provider=WHATSAPP
            )
        return f"{base.rstrip('/')}/{version.strip('/')}/{path.lstrip('/')}"

    def _auth_headers(self) -> dict[str, str]:
        token = self._settings.WHATSAPP_TOKEN
        if not token:
            raise ExternalProviderError("WHATSAPP_TOKEN is not configured.", provider=WHATSAPP)
        return {"Authorization": f"Bearer {token}"}

    def _phone_number_id(self) -> str:
        phone_id = self._settings.WHATSAPP_PHONE_NUMBER_ID
        if not phone_id:
            raise ExternalProviderError("WHATSAPP_PHONE_NUMBER_ID is not configured.", provider=WHATSAPP)
        return phone_id

    @staticmethod
    def _window_block(last_inbound_at: datetime | None) -> SendResult | None:
        if is_within_service_window(last_inbound_at):
            return None
        return _failure(WHATSAPP, "OUTSIDE_24H_WINDOW: use an approved template")

    async def _post_message(self, payload: dict[str, Any]) -> SendResult:
        try:
            url = self._graph_url(f"{self._phone_number_id()}/messages")
            response = await self._http.post(url, json=payload, headers=self._auth_headers())
        except ExternalProviderError as exc:
            return _failure(WHATSAPP, exc.message)
        except httpx.HTTPError as exc:
            logger.warning("WhatsApp send failed (%s)", type(exc).__name__)
            return _failure(WHATSAPP, f"NETWORK_ERROR: {type(exc).__name__}")

        if response.is_success:
            messages = _safe_json(response).get("messages")
            message_id = messages[0].get("id") if isinstance(messages, list) and messages else None
            return SendResult(provider=WHATSAPP, message_id=message_id, accepted=True)

        error = _meta_error_text(response)
        logger.warning("WhatsApp send rejected: %s", error)
        return _failure(WHATSAPP, error)

    # ---- MessagingProvider ---------------------------------------------------------
    async def send_text(
        self,
        to: str,
        body: str,
        session_last_inbound_at: datetime | None = None,
    ) -> SendResult:
        if not body or not body.strip() or len(body) > _MAX_TEXT_CHARS:
            raise ValidationDomainError(
                f"Text body must be 1-{_MAX_TEXT_CHARS} characters.", code="INVALID_MESSAGE"
            )
        payload = _envelope(to, "text", {"preview_url": False, "body": body})
        if (blocked := self._window_block(session_last_inbound_at)) is not None:
            return blocked
        return await self._post_message(payload)

    async def send_interactive_buttons(
        self,
        to: str,
        body: str,
        buttons: Sequence[InteractiveButton],
        session_last_inbound_at: datetime | None = None,
    ) -> SendResult:
        try:
            payload = wa_schemas.ButtonMessagePayload(
                to=to,
                body=body,
                buttons=[wa_schemas.InteractiveButton(id=b.id, title=b.title) for b in buttons],
            ).to_meta()
        except ValueError as exc:
            raise _as_domain_error(exc) from exc
        if (blocked := self._window_block(session_last_inbound_at)) is not None:
            return blocked
        return await self._post_message(payload)

    async def send_interactive_list(
        self,
        to: str,
        body: str,
        button_label: str,
        sections: Sequence[ListSection],
        session_last_inbound_at: datetime | None = None,
    ) -> SendResult:
        try:
            payload = wa_schemas.ListMessagePayload(
                to=to,
                body=body,
                button_label=button_label,
                sections=[
                    wa_schemas.InteractiveListSection(
                        title=section.title,
                        rows=[
                            wa_schemas.InteractiveListRow(
                                id=row.id, title=row.title, description=row.description
                            )
                            for row in section.rows
                        ],
                    )
                    for section in sections
                ],
            ).to_meta()
        except ValueError as exc:
            raise _as_domain_error(exc) from exc
        if (blocked := self._window_block(session_last_inbound_at)) is not None:
            return blocked
        return await self._post_message(payload)

    async def send_template(
        self,
        to: str,
        template_name: str,
        lang: str,
        params: Sequence[str],
    ) -> SendResult:
        """Template messages are allowed at any time, but only if the template exists and is approved."""
        recipient = _recipient(to)
        # Validates existence, language and parameter count; raises ValidationDomainError on caller bugs.
        template = wa_templates.build_template_components(template_name, lang, list(params))

        if not wa_templates.is_template_approved(template_name) and not self._allow_unapproved:
            return _failure(WHATSAPP, "TEMPLATE_NOT_APPROVED")

        payload = {
            "messaging_product": "whatsapp",
            "recipient_type": "individual",
            "to": recipient,
            "type": "template",
            "template": template,
        }
        return await self._post_message(payload)

    async def send_audio(
        self,
        to: str,
        audio_bytes: bytes,
        mime_type: str,
        session_last_inbound_at: datetime | None = None,
    ) -> SendResult:
        """Upload to the Meta Media API, then send the audio message by media id."""
        recipient = _recipient(to)
        base_mime = mime_type.split(";")[0].strip().lower()
        if base_mime not in _AUDIO_MIME_TYPES:
            raise ValidationDomainError(
                "Unsupported audio type.", code="UNSUPPORTED_AUDIO", details={"supported": sorted(_AUDIO_MIME_TYPES)}
            )
        if not audio_bytes or len(audio_bytes) > _MAX_MEDIA_BYTES:
            raise ValidationDomainError(
                "Audio is empty or larger than the media limit.", code="INVALID_AUDIO"
            )
        if (blocked := self._window_block(session_last_inbound_at)) is not None:
            return blocked

        try:
            upload = await self._http.post(
                self._graph_url(f"{self._phone_number_id()}/media"),
                headers=self._auth_headers(),
                data={"messaging_product": "whatsapp", "type": mime_type.strip()},
                files={"file": (_AUDIO_MIME_TYPES[base_mime], audio_bytes, mime_type.strip())},
            )
        except ExternalProviderError as exc:
            return _failure(WHATSAPP, exc.message)
        except httpx.HTTPError as exc:
            logger.warning("WhatsApp media upload failed (%s)", type(exc).__name__)
            return _failure(WHATSAPP, f"NETWORK_ERROR: {type(exc).__name__}")

        media_id = _safe_json(upload).get("id") if upload.is_success else None
        if not media_id:
            error = _meta_error_text(upload)
            logger.warning("WhatsApp media upload rejected: %s", error)
            return _failure(WHATSAPP, f"MEDIA_UPLOAD_FAILED: {error}")

        return await self._post_message(_envelope(recipient, "audio", {"id": str(media_id)}))

    async def download_media(self, media_id: str) -> tuple[bytes, str]:
        """Download an inbound media object (voice note). Returns (bytes, mime_type)."""
        if not _MEDIA_ID.fullmatch(media_id or ""):
            raise ValidationDomainError("Invalid media id.", code="INVALID_MEDIA_ID")
        try:
            headers = self._auth_headers()
            lookup = await self._http.get(self._graph_url(media_id), headers=headers)
            if not lookup.is_success:
                raise ExternalProviderError(
                    f"WhatsApp media lookup failed ({_meta_error_text(lookup)}).", provider=WHATSAPP
                )
            info = _safe_json(lookup)
            url = info.get("url")
            if not isinstance(url, str) or not url.startswith("https://"):
                raise ExternalProviderError("WhatsApp media lookup returned no usable URL.", provider=WHATSAPP)

            # The download URL is short-lived and also requires the bearer token.
            blob = await self._http.get(url, headers=headers)
        except httpx.HTTPError as exc:
            raise ExternalProviderError(
                f"WhatsApp media download failed ({type(exc).__name__}).", provider=WHATSAPP
            ) from exc

        if not blob.is_success:
            raise ExternalProviderError(
                f"WhatsApp media download failed (HTTP {blob.status_code}).", provider=WHATSAPP
            )
        if len(blob.content) > _MAX_MEDIA_BYTES:
            raise ExternalProviderError("WhatsApp media exceeds the size limit.", provider=WHATSAPP)

        mime = info.get("mime_type") or blob.headers.get("content-type") or "application/octet-stream"
        return blob.content, str(mime)


# --------------------------------------------------------------------------------------
# Twilio SMS fallback
# --------------------------------------------------------------------------------------
class TwilioSmsFallback(SMSProvider):
    """Plain-REST Twilio client (no blocking SDK in the event loop).

    `TWILIO_FROM` may be a phone number (+E.164) or a Messaging Service SID (starts with `MG`).
    """

    def __init__(
        self,
        settings: Settings | None = None,
        *,
        http_client: httpx.AsyncClient | None = None,
        timeout_s: float = 15.0,
    ) -> None:
        self._settings = settings or get_settings()
        self._owns_client = http_client is None
        self._http = http_client or httpx.AsyncClient(timeout=timeout_s)

    async def aclose(self) -> None:
        if self._owns_client:
            await self._http.aclose()

    @property
    def configured(self) -> bool:
        s = self._settings
        return bool(s.TWILIO_ACCOUNT_SID and s.TWILIO_AUTH_TOKEN and s.TWILIO_FROM)

    async def send_sms(self, to: str, body: str) -> SendResult:
        recipient = _recipient(to)
        if not body or not body.strip():
            raise ValidationDomainError("SMS body is empty.", code="INVALID_MESSAGE")
        if not self.configured:
            return _failure(TWILIO, "TWILIO_NOT_CONFIGURED")

        s = self._settings
        if len(body) > _TWILIO_MAX_BODY_CHARS:
            logger.warning("SMS body truncated to %d characters", _TWILIO_MAX_BODY_CHARS)
            body = body[: _TWILIO_MAX_BODY_CHARS - 1] + "…"

        form = {"To": recipient, "Body": body}
        sender = s.TWILIO_FROM or ""
        form["MessagingServiceSid" if sender.startswith("MG") else "From"] = sender

        try:
            response = await self._http.post(
                f"{_TWILIO_API_BASE}/Accounts/{s.TWILIO_ACCOUNT_SID}/Messages.json",
                data=form,
                auth=(s.TWILIO_ACCOUNT_SID or "", s.TWILIO_AUTH_TOKEN or ""),
            )
        except httpx.HTTPError as exc:
            logger.warning("Twilio SMS failed (%s)", type(exc).__name__)
            return _failure(TWILIO, f"NETWORK_ERROR: {type(exc).__name__}")

        data = _safe_json(response)
        if response.is_success:
            return SendResult(provider=TWILIO, message_id=data.get("sid"), accepted=True)

        # Twilio's message text can contain the phone number, so only the numeric code is kept.
        error = f"HTTP {response.status_code} code={data.get('code')}"
        logger.warning("Twilio SMS rejected: %s", error)
        return _failure(TWILIO, error)


# --------------------------------------------------------------------------------------
# Composite (WhatsApp first, SMS for critical messages)
# --------------------------------------------------------------------------------------
class CompositeMessagingProvider(MessagingProvider):
    """Tries WhatsApp first and falls back to SMS when delivery fails.

    Fallback applies to `send_text` (replies and alerts that must arrive) and to `send_template` only when
    the template is marked `critical: true` in the catalog. Interactive messages and audio are WhatsApp-only.
    """

    def __init__(self, whatsapp: MessagingProvider, sms: SMSProvider | None = None) -> None:
        self._whatsapp = whatsapp
        self._sms = sms

    async def _fallback(self, to: str, sms_body: str, wa_result: SendResult) -> SendResult:
        if self._sms is None:
            return wa_result
        logger.warning("WhatsApp delivery failed (%s); falling back to SMS.", wa_result.error)
        sms_result = await self._sms.send_sms(to, sms_body)
        if sms_result.accepted:
            return sms_result
        return _failure(
            TWILIO, f"whatsapp: {wa_result.error}; sms: {sms_result.error}"
        )

    async def send_text(
        self, to: str, body: str, session_last_inbound_at: datetime | None = None
    ) -> SendResult:
        result = await self._whatsapp.send_text(to, body, session_last_inbound_at=session_last_inbound_at)  # type: ignore[call-arg]
        return result if result.accepted else await self._fallback(to, body, result)

    async def send_interactive_buttons(
        self,
        to: str,
        body: str,
        buttons: Sequence[InteractiveButton],
        session_last_inbound_at: datetime | None = None,
    ) -> SendResult:
        return await self._whatsapp.send_interactive_buttons(  # type: ignore[call-arg]
            to, body, buttons, session_last_inbound_at=session_last_inbound_at
        )

    async def send_interactive_list(
        self,
        to: str,
        body: str,
        button_label: str,
        sections: Sequence[ListSection],
        session_last_inbound_at: datetime | None = None,
    ) -> SendResult:
        return await self._whatsapp.send_interactive_list(  # type: ignore[call-arg]
            to, body, button_label, sections, session_last_inbound_at=session_last_inbound_at
        )

    async def send_template(
        self, to: str, template_name: str, lang: str, params: Sequence[str]
    ) -> SendResult:
        result = await self._whatsapp.send_template(to, template_name, lang, params)
        if result.accepted:
            return result

        spec = wa_templates.get_template_spec(template_name)
        if not spec.critical:
            return result
        sms_body = wa_templates.render_template_text(template_name, lang, list(params))
        return await self._fallback(to, sms_body, result)

    async def send_audio(
        self,
        to: str,
        audio_bytes: bytes,
        mime_type: str,
        session_last_inbound_at: datetime | None = None,
    ) -> SendResult:
        return await self._whatsapp.send_audio(  # type: ignore[call-arg]
            to, audio_bytes, mime_type, session_last_inbound_at=session_last_inbound_at
        )

    async def download_media(self, media_id: str) -> tuple[bytes, str]:
        """Pass-through so the state machine can fetch inbound voice notes through the composite."""
        return await self._whatsapp.download_media(media_id)  # type: ignore[attr-defined]


def build_messaging_provider(settings: Settings | None = None) -> CompositeMessagingProvider:
    """Wire WhatsApp + (optional) Twilio from Settings. Call once at startup and share the instance."""
    settings = settings or get_settings()
    sms = TwilioSmsFallback(settings)
    return CompositeMessagingProvider(WhatsAppCloudClient(settings), sms if sms.configured else None)