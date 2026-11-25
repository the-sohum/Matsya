# FILE:                  backend/app/whatsapp/flows_safety.py
# PURPOSE:               Handles WhatsApp safety Q&A (status, fish zones, blooms, RAG), interactive SOS menu, emergency contact opt-in, trip check-in, and safe-route GPS pins.
# FEATURES:              Status Q&A (F1, F23), Voice/RAG Q&A (F5, F6), Fish/Bloom queries (F10, F15), SOS menu (F16-F21, F24), Opt-in (F18)
# TECH:                  Interactive WhatsApp buttons/lists, `advisory/service.py`, `safety/sos.py`, `safety/routing.py`, `safety/trips.py`, `safety/helplines.py`, `voice_rag/service.py`.
# CONTENTS TO IMPLEMENT:
#   - `async def handle_safety_qa(db, user: User, msg_text: str, reply_as_voice: bool, messaging: MessagingProvider) -> None`
#     (routes via `voice_rag/service.py` / `advisory/service.py`; reads strictly from `status_cache` and returns localized `NO_DATA` if missing/stale; includes `source` & `last_updated`)
#   - `async def send_sos_menu(phone: str, lang: str, messaging: MessagingProvider) -> None`
#     (interactive menu: 1) Call Coast Guard/helpline, 2) Manage emergency contacts, 3) Route to safer location, plus Direct SOS trigger/cancel)
#   - `async def handle_sos_menu_selection(db, session, user, selection_id: str, messaging) -> ConversationState`
#     (dispatches helplines list, contact add/list/remove prompts, transitions to `AWAITING_SAFE_ROUTE_PIN`, or triggers/cancels SOS)
#   - `async def handle_location_pin(db, session, user, lat: float, lon: float, messaging) -> ConversationState`
#     (if in SOS confirmation -> triggers `SosService.trigger_sos`; otherwise calls `SafeRoutingService.compute_safe_route` and sends concise guidance, map link, helplines, and `"guidance, not navigation"`)
#   - `async def handle_contact_opt_in_reply(db, phone: str, text: str, messaging) -> bool` (handles `"YES"` reply to activate `EmergencyContact`)
# INPUTS:                User messages, interactive selections, GPS location pins, `status_cache`, `helplines`, `safe_locations`.
# OUTPUTS:               Concise localized WhatsApp text/button/list or voice-note replies.
# CONNECTS TO:           app/whatsapp/state_machine.py, app/advisory/service.py, app/safety/*.py, app/satellite/*.py, app/voice_rag/service.py, app/users/service.py.
# DATA NOTES:            Every status Q&A reply must state `source` and `last_updated`; every safe-route reply must include `"guidance, not navigation"` and helpline numbers.
# GOTCHAS:               If `status_cache` is missing or older than `MAX_FORECAST_AGE_H`, MUST emit localized `NO_DATA`—never guess safety from RAG or satellite layers.
# TODO:                  1) Implement status/EO/RAG Q&A handler 2) Implement F24 SOS interactive menu & F18 contact add/remove/opt-in
#                        3) Implement F19 location-pin safe-route response and F16 SOS trigger/cancel.
