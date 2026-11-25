# FILE:                  backend/app/jobs/scheduler.py
# PURPOSE:               Single-instance APScheduler (`AsyncIOScheduler`, `Asia/Kolkata`) configuration orchestrating all 9 scheduled and chained jobs.
# FEATURES:              All scheduled workflows (F1-F4, F8-F15, F20, F25, F26)
# TECH:                  APScheduler (`AsyncIOScheduler`), `zoneinfo.ZoneInfo("Asia/Kolkata")`, optional PostgreSQL advisory lock.
# CONTENTS TO IMPLEMENT:
#   - `scheduler = AsyncIOScheduler(timezone=ZoneInfo("Asia/Kolkata"))`
#   - `register_jobs(scheduler)`:
#     1-3. `forecast_pipeline_job`: interval every 3 hours (ingest forecasts -> compute status & site rating -> urgent alerts)
#     4-5. `satellite_daily_pipeline_job`: cron daily in IST (ingest EO grids -> fronts, fish index & bloom detection)
#     6.   `cyclone_ingestion_job`: interval every 30 minutes (IMD cyclone & storm warnings -> urgent alerts if new)
#     7.   `daily_advisory_dispatch_job`: interval every 1 minute (matches user `preferred_send_time_ist`)
#     8.   `overdue_trip_monitor_job`: interval every 1 minute (fisherman reminder -> family escalation past `TRIP_GRACE_MINUTES`)
#     9.   `nightly_cleanup_job`: cron nightly in IST (expired login codes, expired number-change tokens, old TTS/STT audio cache, expired forecasts)
#   - `start_scheduler() -> None` & `shutdown_scheduler() -> None`
# INPUTS:                `Settings.TZ` (`Asia/Kolkata`), `app/jobs/forecast_jobs.py`, `app/jobs/satellite_jobs.py`, `app/jobs/safety_jobs.py`.
# OUTPUTS:               Background execution of periodic and chained domain jobs.
# CONNECTS TO:           app/main.py, app/jobs/forecast_jobs.py, app/jobs/satellite_jobs.py, app/jobs/safety_jobs.py.
# DATA NOTES:            Every job opens an isolated `AsyncSession` via `async_session_factory()` and sets `max_instances=1`, `coalesce=True`.
# GOTCHAS:               CRITICAL SINGLE-SCHEDULER LOCK: Run Uvicorn with `--workers 1` (and optionally acquire a Postgres `pg_try_advisory_lock`) so multiple processes NEVER send duplicate WhatsApp/SMS alerts.
# TODO:                  1) Configure `AsyncIOScheduler` in `Asia/Kolkata` 2) Register all 9 jobs with `max_instances=1, coalesce=True`
#                        3) Implement `start_scheduler()` and `shutdown_scheduler()`.
