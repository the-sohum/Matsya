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
