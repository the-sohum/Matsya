# FILE:                  backend/app/alerts/schemas.py
# PURPOSE:               Pydantic v2 schemas for creating/updating alert subscriptions and viewing outbound alert delivery logs.
# FEATURES:              Automatic daily messages (F3), Urgent alerts (F4)
# TECH:                  Pydantic v2 (`BaseModel`, `time`, `UUID`, `datetime`).
# CONTENTS TO IMPLEMENT:
#   - `SubscriptionCreate`: `site_id: UUID`, `channel: Literal["WHATSAPP", "SMS", "PUSH"]`, `preferred_send_time_ist: time`
#   - `SubscriptionUpdate`: optional `site_id`, `preferred_send_time_ist`, `is_active`
#   - `SubscriptionOut`: `id`, `site_id`, `channel`, `preferred_send_time_ist`, `is_active`, `updated_at`
#   - `AlertLogOut`: `id`, `site_id`, `alert_type`, `channel`, `template_name`, `status`, `sent_at`
# INPUTS:                HTTP payloads from authenticated Web App users or WhatsApp account settings.
# OUTPUTS:               Validated subscription DTOs and alert history lists.
# CONNECTS TO:           app/alerts/router.py, app/alerts/service.py.
# DATA NOTES:            Validate `preferred_send_time_ist` in `HH:MM` 24-hour `Asia/Kolkata` local time.
# GOTCHAS:               Prevent unauthenticated users from creating subscriptions without opt-in consent.
# TODO:                  1) Define Pydantic schemas for subscription management and alert log views.
