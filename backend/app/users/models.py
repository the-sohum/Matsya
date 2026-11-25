# FILE:                  backend/app/users/models.py
# PURPOSE:               SQLAlchemy 2.0 async ORM models for users, opt-in emergency contacts, two-sided phone number change requests, and WhatsApp web login codes.
# FEATURES:              Emergency contacts (F18), WhatsApp sign-up (F22), Account changes (F25), Website login via WhatsApp (F26)
# TECH:                  SQLAlchemy 2.0, PostgreSQL `UUID`, `TIMESTAMPTZ`.
# CONTENTS TO IMPLEMENT:
#   - `User` (`users`): `id` UUID PK, `phone_number` str unique (E.164), `display_name` str|None, `fisher_id_code` str|None,
#     `language` str (`kn`/`en`/`hi`), `home_site_id` nullable FK(`landing_sites.id`), `consent_phone_at` TIMESTAMPTZ|None, `consent_location_at` TIMESTAMPTZ|None, `is_active` bool, `created_at`, `updated_at`
#   - `EmergencyContact` (`emergency_contacts`): `id` UUID PK, `user_id` FK(`users.id`), `name` str, `phone_number` str,
#     `opt_in_status` str (`PENDING`/`ACTIVE`/`DECLINED`/`REVOKED`), `opt_in_requested_at` TIMESTAMPTZ, `opted_in_at` TIMESTAMPTZ|None, `created_at`
#   - `NumberChangeRequest` (`number_change_requests`): `id` UUID PK, `user_id` FK(`users.id`), `old_phone` str, `new_phone` str,
#     `old_code_hash` str, `new_code_hash` str, `old_confirmed_at` TIMESTAMPTZ|None, `new_confirmed_at` TIMESTAMPTZ|None,
#     `cooling_off_until` TIMESTAMPTZ|None, `status` str (`PENDING`/`COOLING_OFF`/`COMPLETED`/`CANCELLED`/`EXPIRED`), `expires_at` TIMESTAMPTZ
#   - `WebsiteLoginCode` (`website_login_codes`): `id` UUID PK, `code_hash` str unique, `user_id` nullable FK(`users.id`),
#     `phone_number` str|None, `status` str (`PENDING`/`VERIFIED`/`EXPIRED`/`CONSUMED`), `expires_at` TIMESTAMPTZ, `verified_at` TIMESTAMPTZ|None
# INPUTS:                Imported by `alembic/env.py`, `core/dependencies.py`, `users/service.py`, and `whatsapp/flows_*.py`.
# OUTPUTS:               ORM models for user accounts, contact opt-in state, and secure auth/number-change state.
# CONNECTS TO:           app/core/database.py, app/advisory/models.py (`landing_sites`), app/safety/*.py, app/whatsapp/*.py.
# DATA NOTES:            Normalize all phone numbers to strict E.164 format (e.g., `+91...`) prior to persistence or lookup.
# GOTCHAS:               `emergency_contacts` must NEVER default to `ACTIVE` on creation—always start as `PENDING` until the contact replies `YES`.
# TODO:                  1) Define all 4 SQLAlchemy 2.0 ORM classes with indexes and unique constraints.
