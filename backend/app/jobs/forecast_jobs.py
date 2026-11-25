# FILE:                  backend/app/jobs/forecast_jobs.py
# PURPOSE:               Scheduled Jobs 1-3: 3-hourly forecast ingestion chained immediately into deterministic status/rating computation and urgent alert dispatch.
# FEATURES:              Site-wise status (F1), Freshness & anomaly gate (F2), Urgent alerts (F4), Site conditions rating (F12)
# TECH:                  `async_session_factory`, `IncoisOceanAdapter`, `FallbackMarineAdapter`, `AdvisoryService`, `AlertService`.
# CONTENTS TO IMPLEMENT:
#   - `async def run_forecast_ingestion_and_advisory_pipeline() -> None`:
#     1. (Job 1) Fetch forecasts from `IncoisOceanAdapter`; if unavailable for a site, fetch from `FallbackMarineAdapter` (`is_official=False`); persist to `forecasts`
#     2. (Job 2) Immediately invoke `AdvisoryService.recompute_all_sites(db)` (runs `quality.py` -> `rules.py` -> `rating.py`)
#     3. (Job 3) Immediately invoke `AlertService.dispatch_urgent_alerts(db, transitions, new_warnings, messaging)` on `NO_GO` transitions or new official warnings
# INPUTS:                External forecast adapters and `landing_sites` rows.
# OUTPUTS:               Updated `forecasts`, `data_source_health`, `status_cache`, `site_ratings`, `alert_log`, and outbound urgent alerts.
# CONNECTS TO:           app/jobs/scheduler.py, app/ingestion/incois_ocean.py, app/ingestion/fallback_marine.py, app/advisory/service.py, app/alerts/service.py, scripts/run_ingestion_once.py.
# DATA NOTES:            Chaining ensures status_cache and urgent alerts are never computed against partially ingested forecasts.
# GOTCHAS:               Wrap adapter fetches in try/except so an upstream outage marks `data_source_health` and yields `NO_DATA` without crashing the pipeline.
# TODO:                  1) Implement chained `run_forecast_ingestion_and_advisory_pipeline()` opening a clean `async_session_factory()` session.
