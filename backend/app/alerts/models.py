# FILE:                  backend/app/alerts/models.py
# PURPOSE:               SQLAlchemy 2.0 async ORM models for user alert subscriptions and deduplicated outbound alert delivery logs.
# FEATURES:              Automatic daily messages (F3), Urgent alerts (F4), SOS & trip audit logging (F16, F20)
# TECH:                  SQLAlchemy 2.0, PostgreSQL `UUID`, `TIMESTAMPTZ`, partial unique index for active subscriptions, unique `idempotency_key`.
# CONTENTS TO IMPLEMENT:
#   - `Subscription` (`subscriptions`): `id` UUID PK, `user_id` FK(`users.id`), `site_id` FK(`landing_sites.id`),
#     `channel` str (`WHATSAPP`/`SMS`/`PUSH`), `preferred_send_time_ist` Time, `is_active` bool, `created_at`, `updated_at`,
#     partial unique index on `(user_id, site_id, channel) WHERE is_active = true`
#   - `AlertLog` (`alert_log`): `id` UUID PK, `user_id` FK(`users.id`), `site_id` nullable FK(`landing_sites.id`),
#     `alert_type` str (`DAILY`/`URGENT`/`SOS`/`TRIP_OVERDUE`), `channel` str, `template_name` str,
#     `status` str (`SENT`/`FAILED`/`FALLBACK_SMS`), `idempotency_key` str unique, `sent_at` TIMESTAMPTZ
# INPUTS:                Imported by `alembic/env.py` and `alerts/service.py`.
# OUTPUTS:               Persistent subscription schedules and idempotent alert audit trail.
# CONNECTS TO:           app/core/database.py, app/users/models.py, app/advisory/models.py, app/alerts/service.py.
# DATA NOTES:            `preferred_send_time_ist` is evaluated in `Asia/Kolkata` timezone by the 1-minute daily dispatch job.
# GOTCHAS:               `idempotency_key` (e.g., `daily:{user_id}:{site_id}:{ist_date}` or `urgent:{user_id}:{warning_id}`) prevents duplicate sends on retries.
# TODO:                  1) Define `Subscription` with partial unique index 2) Define `AlertLog` with unique `idempotency_key`.
