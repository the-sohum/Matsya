# FILE:                  backend/app/ingestion/imd_cyclone.py
# PURPOSE:               Official India Meteorological Department (IMD) cyclone and severe marine weather warning adapter (`is_official=True`).
# FEATURES:              Urgent alerts (F4), Cyclone & storm tracking (F13), Official `NO_GO` override (F1)
# TECH:                  `httpx.AsyncClient`, GeoJSON/XML/CAP parser (`TODO: confirm`), `BaseDataAdapter`.
# CONTENTS TO IMPLEMENT:
#   - `class ImdCycloneAdapter(BaseDataAdapter)`:
#     * `source_name = "IMD"`, `is_official = True`
#     * `endpoint_url = "TODO: confirm official IMD RSMC / cyclone CAP / severe weather feed"`
#     * `async def fetch_active_cyclones_and_warnings() -> tuple[list[ImdCycloneBulletin], list[OfficialWarningRecord]]`
# INPUTS:                Official IMD bulletin / CAP XML / GeoJSON endpoint (`TODO: confirm`).
# OUTPUTS:               Normalized cyclone track points, forecast cones (`SRID 4326`), and `OfficialWarningRecord`s.
# CONNECTS TO:           app/ingestion/base.py, app/satellite/cyclones.py, app/jobs/satellite_jobs.py, app/alerts/service.py.
# DATA NOTES:            Urgent cyclone alerts (F4) and storm `NO_GO` overrides (F1) rely STRICTLY on this official adapter.
# GOTCHAS:               IMD wind speeds are often reported in knots (`kt`); convert or label units consistently (`wind_kt` in `cyclone_track_points` vs `wind_speed_ms` in forecasts).
# TODO:                  1) Confirm IMD RSMC / CAP feed access method 2) Parse storm track points and uncertainty cone polygons into `SRID 4326`.
