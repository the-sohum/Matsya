# FILE:                  backend/app/ingestion/fallback_marine.py
# PURPOSE:               Non-official fallback marine weather/wave forecast adapter used only when official INCOIS OSF is unavailable, clearly flagged `is_official=False`.
# FEATURES:              Site-wise status fallback (F1), Data freshness & health tracking (F2)
# TECH:                  `httpx.AsyncClient`, `BaseDataAdapter`.
# CONTENTS TO IMPLEMENT:
#   - `class FallbackMarineAdapter(BaseDataAdapter)`:
#     * `source_name = "FALLBACK_MARINE_TODO"`, `is_official = False`
#     * `endpoint_url = "TODO: confirm non-official open marine forecast provider (e.g., Open-Meteo Marine)"`
#     * `async def fetch_forecasts(sites: Sequence[LandingSite]) -> list[NormalizedForecastRecord]`
# INPUTS:                `landing_sites` lat/lon coordinates (`SRID 4326`).
# OUTPUTS:               `NormalizedForecastRecord` list explicitly tagged `is_official=False`.
# CONNECTS TO:           app/ingestion/base.py, app/jobs/forecast_jobs.py, app/advisory/rules.py.
# DATA NOTES:            Any status computed from this adapter MUST surface `is_official=False` and the `"follow official warnings"` disclaimer.
# GOTCHAS:               Never allow fallback forecast data to suppress or override an active official IMD/INCOIS warning; if this feed also fails quality checks, return `NO_DATA`.
# TODO:                  1) Confirm fallback provider endpoint and license terms 2) Implement parser preserving `is_official=False`.
