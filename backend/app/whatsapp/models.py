# FILE:                  backend/app/whatsapp/models.py
# PURPOSE:               SQLAlchemy 2.0 async ORM models for WhatsApp conversation FSM sessions and inbound/outbound message deduplication logs.
# FEATURES:              WhatsApp sign-up (F22), Q&A (F23), SOS menu (F24), Account changes (F25), Web login (F26)
# TECH:                  SQLAlchemy 2.0, PostgreSQL `UUID`, `TIMESTAMPTZ`, `JSONB`, unique `wa_message_id`.
# CONTENTS TO IMPLEMENT:
#   - `WhatsAppSession` (`whatsapp_sessions`): `id` UUID PK, `phone_number` str unique, `user_id` nullable FK(`users.id`),
#     `state` str (`NEW_USER`/`IDLE_MENU`/`SAFETY_QA`/`SOS_MENU`/`AWAITING_SAFE_ROUTE_PIN`/`ACCOUNT_MENU`/`NUMBER_CHANGE_2FA`/`WEB_LOGIN_CODE`),
#     `context_jsonb` JSONB, `last_inbound_at` TIMESTAMPTZ, `updated_at` TIMESTAMPTZ
#   - `WhatsAppMessageLog` (`whatsapp_message_log`): `id` UUID PK, `wa_message_id` str UNIQUE, `direction` str (`INBOUND`/`OUTBOUND`),
#     `phone_number` str, `message_type` str (`text`/`audio`/`location`/`interactive`/`template`), `payload_jsonb` JSONB, `received_at` TIMESTAMPTZ
# INPUTS:                Imported by `alembic/env.py`, `whatsapp/webhook.py`, and `whatsapp/state_machine.py`.
# OUTPUTS:               Persistent FSM session state and strict webhook idempotency log.
# CONNECTS TO:           app/core/database.py, app/users/models.py, app/whatsapp/state_machine.py, app/whatsapp/webhook.py.
# DATA NOTES:            `last_inbound_at` determines whether the 24-hour Meta free-form/interactive messaging window is currently open.
# GOTCHAS:               `wa_message_id` MUST have a database-level `UNIQUE` constraint so concurrent Meta webhook retries are deduplicated atomically.
# TODO:                  1) Define `WhatsAppSession` and `WhatsAppMessageLog` ORM classes with JSONB context and unique `wa_message_id`.
