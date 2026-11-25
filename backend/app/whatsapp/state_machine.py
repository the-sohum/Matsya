# FILE:                  backend/app/whatsapp/state_machine.py
# PURPOSE:               Finite-state machine orchestrating all WhatsApp conversations and gracefully routing free text, voice notes, and GPS pins from any state.
# FEATURES:              WhatsApp sign-up (F22), Safety Q&A (F23), SOS menu (F24), Account changes (F25), Web login (F26)
# TECH:                  PostgreSQL-backed FSM (`whatsapp_sessions`), `voice_rag/speech.py`, `voice_rag/intent.py`, modular flow handlers.
# CONTENTS TO IMPLEMENT:
#   - `ConversationState(str, Enum)`: `NEW_USER`, `IDLE_MENU`, `SAFETY_QA`, `SOS_MENU`, `AWAITING_SAFE_ROUTE_PIN`, `ACCOUNT_MENU`, `NUMBER_CHANGE_2FA`, `WEB_LOGIN_CODE`
#   - `class WhatsAppStateMachine`:
#     * `async def handle_inbound(db, msg: InboundWhatsAppMessage, messaging: MessagingProvider) -> None`:
#       1. Load or create `User` & `WhatsAppSession`, update `last_inbound_at`
#       2. Check global interrupts first: contact opt-in `YES`/`NO` reply (F18), web login one-time code match (F26), or direct SOS keyword/button
#       3. If `msg_type == "audio"`: download media -> STT (`voice_rag/speech.py`) -> process transcribed text & optionally reply with TTS voice note
#       4. If `msg_type == "location"`: route directly to `flows_safety.handle_location_pin(...)` (F19 safe route or F16 SOS) regardless of current state
#       5. Dispatch by `session.state` to `flows_onboarding`, `flows_safety`, or `flows_account`; fallback on free text via `voice_rag/intent.py`
#       6. Persist updated `session.state` and `context_jsonb`
#     * `async def send_main_menu(phone, lang, messaging)` (concise ~3-line reply + interactive reply buttons/list)
# INPUTS:                `InboundWhatsAppMessage` from `webhook.py`, `whatsapp_sessions`, `voice_rag` STT/intent/RAG services.
# OUTPUTS:               Updated `whatsapp_sessions` state and concise interactive/text/voice WhatsApp replies.
# CONNECTS TO:           app/whatsapp/models.py, app/whatsapp/flows_onboarding.py, app/whatsapp/flows_safety.py, app/whatsapp/flows_account.py, app/voice_rag/service.py, app/users/service.py.
# DATA NOTES:            Keep every WhatsApp text message concise (~3 short lines) and prefer interactive buttons/lists over free-text prompts.
# GOTCHAS:               Handle free text, voice notes, and location pins gracefully from ANY state—a fisherman in distress might send a GPS pin or voice SOS while mid-onboarding.
# TODO:                  1) Implement global interrupt checks (opt-in `YES`, login code, location pin, audio STT)
#                        2) Implement state dispatcher across `flows_onboarding`, `flows_safety`, `flows_account` 3) Persist state transitions atomically.
