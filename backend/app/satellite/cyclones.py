# FILE:                  backend/app/satellite/cyclones.py
# PURPOSE:               Stores and serves official IMD cyclone warning bulletins, storm track GeoJSON, and satellite cloud-imagery overlays.
# FEATURES:              Cyclone & storm tracking (F13), Urgent alerts trigger input (F4)
# TECH:                  PostGIS `POINT`/`POLYGON` (`SRID 4326`), GeoJSON serializer, `imd_cyclone.py`, `nasa_gibs.py` cloud layer.
# CONTENTS TO IMPLEMENT:
#   - `class CycloneService`:
#     * `async def ingest_imd_bulletins(db, bulletins: Sequence[ImdCycloneBulletin]) -> list[OfficialWarning]`
#       (upserts `cyclones` and `cyclone_track_points`; emits `OfficialWarning` events for F4 urgent alerts and F1 `NO_GO` overrides)
#     * `async def get_active_cyclones(db) -> list[CycloneOut]` (includes storm track GeoJSON + NASA GIBS/MOSDAC cloud imagery overlay metadata)
#     * `async def point_in_cyclone_warning_zone(db, lat: float, lon: float) -> list[CycloneOut]` (used by F19 safe-route hazard check)
# INPUTS:                Official IMD bulletins from `ingestion/imd_cyclone.py` and cloud tile URLs from `nasa_gibs.py` / `isro_mosdac.py`.
# OUTPUTS:               `cyclones` & `cyclone_track_points` DB rows, GeoJSON map payloads, and official warning events.
# CONNECTS TO:           app/satellite/models.py, app/ingestion/imd_cyclone.py, app/advisory/rules.py, app/alerts/service.py, app/safety/routing.py, app/satellite/router.py.
# DATA NOTES:            Alert triggers MUST rely strictly on official IMD warnings (`is_official=True`), never on raw cloud imagery alone.
# GOTCHAS:               Handle forecast cone polygon validity and `SRID 4326` lon/lat ordering carefully; expire archived cyclones cleanly when IMD marks dissipation.
# TODO:                  1) Implement IMD bulletin upsert and track point ordering 2) Implement active cyclone GeoJSON + cloud overlay serializer 3) Implement spatial hazard check for F19.
