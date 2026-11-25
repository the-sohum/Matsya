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
