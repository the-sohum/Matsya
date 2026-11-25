# FILE:                  backend/app/alerts/service.py
# PURPOSE:               Orchestrates scheduled daily personalized advisories and immediate urgent warnings over WhatsApp templates with Twilio SMS fallback.
# FEATURES:              Automatic daily messages (F3), Urgent alerts (F4)
# TECH:                  `MessagingProvider` (`whatsapp/client.py`), deterministic `advisory/templates.py`, `whatsapp/templates.py`, `AlertLog` idempotency.
# CONTENTS TO IMPLEMENT:
#   - `class AlertService`:
#     * `async def list_subscriptions(db, user_id: UUID) -> list[SubscriptionOut]`
#     * `async def upsert_subscription(db, user_id: UUID, data: SubscriptionCreate) -> SubscriptionOut` (requires user opt-in consent)
#     * `async def dispatch_daily_due_alerts(db, now_ist: datetime, messaging: MessagingProvider) -> int`
#       (matches `preferred_send_time_ist` minute window, gathers site status + reason + next warning window + fish hint + bloom note, sends approved Meta template or SMS fallback, logs to `alert_log`)
#     * `async def dispatch_urgent_alerts(db, transitions: Sequence[StatusTransitionEvent], new_warnings: Sequence[OfficialWarning], messaging: MessagingProvider) -> int`
#       (triggers immediately on `NO_GO` transitions or new IMD/INCOIS warnings; deduplicates via `idempotency_key`)
#     * `async def list_user_alert_history(db, user_id: UUID, limit: int = 50) -> list[AlertLogOut]`
# INPUTS:                Active `Subscription` rows, `status_cache`, `fish_aggregation_zones` & `bloom_alerts` summaries (informational), `StatusTransitionEvent`s.
# OUTPUTS:               Outbound WhatsApp template / SMS messages and `AlertLog` records.
# CONNECTS TO:           app/alerts/models.py, app/advisory/service.py, app/advisory/templates.py, app/satellite/bloom.py, app/satellite/fish_index.py, app/whatsapp/client.py, app/jobs/forecast_jobs.py, app/jobs/safety_jobs.py.
# DATA NOTES:            Daily message MUST include: site status, reason, next warning window, fish-aggregation hint, and bloom note—all formatted via deterministic templates.
# GOTCHAS:               Outside Meta 24h window, ONLY approved templates in `whatsapp_meta_templates.yaml` may be sent; if WhatsApp fails, fall back to Twilio SMS; check `idempotency_key` before sending.
# TODO:                  1) Implement subscription CRUD enforcing user opt-in 2) Implement `dispatch_daily_due_alerts` with SMS fallback 3) Implement `dispatch_urgent_alerts`.
