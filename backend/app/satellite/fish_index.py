# FILE:                  backend/app/satellite/fish_index.py
# PURPOSE:               Computes heuristic fish-aggregation candidate zones (F10) and serves official INCOIS Potential Fishing Zone (PFZ) advisories with fallback (F11).
# FEATURES:              Fish aggregation index (F10), Official PFZ display (F11)
# TECH:                  `numpy`, `pyproj.Geod` (WGS84 geodesic distance & forward compass bearing), PostGIS, `shapely`.
# CONTENTS TO IMPLEMENT:
#   - `compute_habitat_suitability(sst_c, sst_anomaly_c, chl_a_mg_m3, front_distance_km) -> tuple[float, ConfidenceBand]`
#   - `class FishIndexService`:
#     * `async def compute_and_store_zones(db, site_id: UUID, provenance_id: UUID) -> list[FishAggregationZone]`
#       (scores candidate grid cells off landing site, computes centroid `SRID 4326`, geodesic distance km, compass bearing deg, confidence `LOW`/`MEDIUM`/`HIGH`)
#     * `async def get_site_fish_zones(db, site_id: UUID) -> list[FishAggregationZoneOut]` (explicitly labeled non-official advisory, never catch guarantee)
#     * `async def get_official_pfz(db, site_id: UUID | None = None) -> PfzResponseOut`
#       (returns INCOIS PFZ advisories when available; if unavailable/non-ingestible, returns empty list + official INCOIS portal reference note)
# INPUTS:                `ocean_indicators`, `ocean_fronts`, `landing_sites`, and `pfz_advisories` from `incois_pfz.py`.
# OUTPUTS:               Persisted `fish_aggregation_zones` and combined F10 + F11 DTOs for Web Map, Daily Messages (F3), and WhatsApp Q&A.
# CONNECTS TO:           app/satellite/models.py, app/satellite/layers.py, app/satellite/fronts.py, app/ingestion/incois_pfz.py, app/alerts/service.py, app/satellite/router.py.
# DATA NOTES:            Use WGS84 geodesic (`pyproj.Geod(ellps="WGS84")`) for accurate distance (km) and azimuth bearing (`0-360` deg).
# GOTCHAS:               NEVER present F10 as an official INCOIS PFZ or a guaranteed catch; always keep F10 and F11 visually and semantically distinct.
# TODO:                  1) Implement heuristic habitat suitability function (weights marked `TODO` for validation)
#                        2) Compute geodesic distance & bearing from landing site 3) Implement F11 PFZ query with graceful unavailable fallback.
