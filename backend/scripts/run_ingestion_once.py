# FILE:                  backend/scripts/run_ingestion_once.py
# PURPOSE:               Manual CLI runner executing one complete forecast, cyclone, and satellite EO ingestion + computation cycle for local development.
# FEATURES:              Forecast ingestion (F1, F2, F12), Satellite EO (F8-F15)
# TECH:                  `asyncio`, `argparse`, `app/jobs/forecast_jobs.py`, `app/jobs/satellite_jobs.py`.
# CONTENTS TO IMPLEMENT:
#   - `async def run_once(include_forecasts: bool, include_satellite: bool, include_cyclones: bool) -> None`
#   - `main()` CLI entrypoint (`python -m scripts.run_ingestion_once --all`)
# INPUTS:                CLI flags and `.env` configuration.
# OUTPUTS:               Populated `forecasts`, `status_cache`, `site_ratings`, `ocean_indicators`, `ocean_fronts`, `fish_aggregation_zones`, `bloom_alerts`, `cyclones`.
# CONNECTS TO:           app/jobs/forecast_jobs.py, app/jobs/satellite_jobs.py.
# DATA NOTES:            Useful for testing end-to-end data pipelines immediately after `make up && make migrate && make seed`.
# GOTCHAS:               Respect `MAX_FORECAST_AGE_H` and `data_source_health` logging—do not bypass `quality.py` even in manual runs.
# TODO:                  1) Implement CLI flags (`--forecasts`, `--satellite`, `--cyclones`, `--all`) 2) Await corresponding job functions cleanly.
