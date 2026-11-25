# FILE:                  backend/scripts/simulate_whatsapp_webhook.py
# PURPOSE:               Developer CLI tool sending HMAC-signed mock Meta WhatsApp webhook payloads (text, voice note, location pin) to the local backend.
# FEATURES:              WhatsApp channel local testing (F22-F26)
# TECH:                  `httpx`, `hmac`, `hashlib`, `WHATSAPP_APP_SECRET`.
# CONTENTS TO IMPLEMENT:
#   - `build_text_payload(phone, text, wa_message_id)`
#   - `build_audio_payload(phone, media_id, wa_message_id)`
#   - `build_location_payload(phone, lat, lon, wa_message_id)`
#   - `sign_payload(raw_bytes: bytes, app_secret: str) -> str` (`sha256=...`)
#   - `main()` CLI sending signed `POST http://localhost:8000/webhooks/whatsapp`
# INPUTS:                CLI flags (`--phone`, `--type text|audio|location`, `--text`, `--lat`, `--lon`) and `WHATSAPP_APP_SECRET`.
# OUTPUTS:               HTTP response status and body from local `/webhooks/whatsapp`.
# CONNECTS TO:           app/whatsapp/webhook.py, app/core/security.py.
# DATA NOTES:            Allows full local testing of onboarding, Q&A, SOS menu, safe-route pin, and web login without a public ngrok tunnel or Meta approval.
# GOTCHAS:               Generate unique `wa_message_id` per invocation unless specifically testing deduplication.
# TODO:                  1) Implement Meta webhook JSON builders 2) Compute `X-Hub-Signature-256` header 3) Post to local FastAPI server.
