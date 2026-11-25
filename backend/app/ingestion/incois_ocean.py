# FILE:                  backend/app/ingestion/incois_ocean.py
# PURPOSE:               Official INCOIS Ocean State Forecast (OSF) adapter retrieving Karnataka coastal wave, wind, and current forecasts (`is_official=True`).
# FEATURES:              Site-wise status (F1), Data freshness safeguard (F2), Site conditions rating (F12)
# TECH:                  `httpx.AsyncClient`, `BaseDataAdapter`.
# CONTENTS TO IMPLEMENT:
#   - `class IncoisOceanAdapter(BaseDataAdapter)`:
#     * `source_name = "INCOIS_OSF"`, `is_official = True`
#     * `endpoint_url = "TODO: confirm official INCOIS Ocean State Forecast API/feed access method"`
#     * `async def fetch_forecasts(sites: Sequence[LandingSite]) -> list[NormalizedForecastRecord]`
#     * `async def fetch_high_wave_warnings() -> list[OfficialWarningRecord]`
# INPUTS:                Karnataka `landing_sites` coordinates and official INCOIS feed (`TODO: confirm`).
# OUTPUTS:               `NormalizedForecastRecord` and `OfficialWarningRecord` lists tagged `is_official=True`.
# CONNECTS TO:           app/ingestion/base.py, app/jobs/forecast_jobs.py, app/advisory/quality.py.
# DATA NOTES:            Access method (REST/XML/CSV/scraping/partnership API) is `TODO: confirm`—do not invent an endpoint URL.
# GOTCHAS:               Verify units in raw INCOIS bulletins (e.g., knots vs m/s, km/h vs m/s) and convert accurately before returning `NormalizedForecastRecord`.
# TODO:                  1) Confirm official INCOIS OSF data access contract 2) Implement parser & unit normalization 3) Log fetch failures to `data_source_health`.
