# FILE:                  backend/app/whatsapp/schemas.py
# PURPOSE:               Pydantic v2 schemas for parsing Meta WhatsApp Cloud API webhook payloads and constructing interactive buttons, lists, and templates.
# FEATURES:              WhatsApp channel (F22-F26)
# TECH:                  Pydantic v2 (`BaseModel`, `Field`).
# CONTENTS TO IMPLEMENT:
#   - `MetaWebhookPayload`: nested `entry` -> `changes` -> `value` (`messages`, `statuses`, `contacts`, `metadata`)
#   - `InboundWhatsAppMessage`: normalized DTO (`wa_message_id`, `from_phone`, `timestamp`, `msg_type`, `text`, `interactive_id`, `media_id`, `lat`, `lon`)
#   - `InteractiveButton`, `InteractiveListSection`, `TemplateMessagePayload` outbound request builders
# INPUTS:                Raw JSON webhook bodies from Meta Cloud API and outbound requests from FSM flows.
# OUTPUTS:               Normalized `InboundWhatsAppMessage` objects and Meta Graph API JSON payloads.
# CONNECTS TO:           app/whatsapp/webhook.py, app/whatsapp/client.py, app/whatsapp/state_machine.py.
# DATA NOTES:            Meta interactive replies arrive as `type="interactive"` with either `button_reply.id` or `list_reply.id`.
# GOTCHAS:               Meta webhooks also deliver status callbacks (`sent`, `delivered`, `read`) with no `messages` array; parse both gracefully without crashing.
# TODO:                  1) Define Meta webhook parser models 2) Implement `extract_inbound_messages(payload)` normalizer 3) Define outbound button/list/template builders.
