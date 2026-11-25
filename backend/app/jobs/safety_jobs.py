# FILE:                  backend/app/jobs/safety_jobs.py
# PURPOSE:               Scheduled Jobs 7-9: 1-minute daily personalized advisory dispatch, 1-minute overdue trip check-in monitor, and nightly cleanup.
# FEATURES:              Daily messages (F3), Return-time check-in (F20), Two-sided number change cooling-off (F25), Web login cleanup (F26), Voice cache cleanup (F5)
# TECH:                  `async_session_factory`, `zoneinfo.ZoneInfo("Asia/Kolkata")`, `AlertService`, `TripService`, `UserService`.
# CONTENTS TO IMPLEMENT:
#   - `async def run_daily_advisory_dispatch_job() -> None`:
#     * (Job 7, every 1 min) Evaluates `now_ist` against `subscriptions.preferred_send_time_ist` and dispatches personalized daily templates via `AlertService`
#   - `async def run_overdue_trip_monitor_job() -> None`:
#     * (Job 8, every 1 min) Calls `TripService.process_overdue_trips(db, now, settings.TRIP_GRACE_MINUTES, messaging)` for fisherman reminder -> family escalation
#   - `async def run_nightly_cleanup_job() -> None`:
#     * (Job 9, nightly IST) Purges expired `website_login_codes`, expired `number_change_requests` (and finalizes any completed cooling-off swaps),
#       deletes old cached TTS/STT audio files in `AUDIO_CACHE_DIR`, and prunes expired `forecasts` rows
# INPUTS:                `Settings` (`TZ`, `TRIP_GRACE_MINUTES`, `NUMBER_CHANGE_COOLING_OFF_H`, `AUDIO_CACHE_DIR`).
# OUTPUTS:               Outbound daily advisories, trip reminders/escalations, finalized number swaps, and reclaimed disk/DB space.
# CONNECTS TO:           app/jobs/scheduler.py, app/alerts/service.py, app/safety/trips.py, app/users/service.py, app/voice_rag/speech.py.
# DATA NOTES:            Compare `preferred_send_time_ist` in `Asia/Kolkata` local time, accounting for midnight wraparound safely.
# GOTCHAS:               Ensure `run_daily_advisory_dispatch_job` uses `AlertLog.idempotency_key` (`daily:{user_id}:{site_id}:{ist_date}`) so a 1-minute tick jitter never sends twice on the same day.
# TODO:                  1) Implement Job 7 daily dispatch wrapper 2) Implement Job 8 overdue trip monitor wrapper 3) Implement Job 9 cleanup + cooling-off finalizer.
