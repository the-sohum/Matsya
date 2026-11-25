# FILE:                  backend/app/safety/routing.py
# PURPOSE:               Evaluates hazard exposure at user coordinates and routes to the nearest safe harbour, landing site, or relief shelter via PostGIS + optional OSRM.
# FEATURES:              Route to a safer location (F19), Restricted-zone filtering (F21), Helplines inclusion (F17)
# TECH:                  PostGIS (`ST_Distance`, `ST_MakeLine`), `pyproj.Geod` (distance & compass bearing), `httpx` OSRM client implementing `LandRouterProvider`.
# CONTENTS TO IMPLEMENT:
#   - `class OsrmLandRouter(LandRouterProvider)`: async `httpx` client calling configurable `OSRM_BASE_URL` with direct geodesic fallback
#   - `class SafeRoutingService`:
#     * `async def evaluate_hazards(db, lat: float, lon: float) -> list[str]`
#       (checks proximity to `NO_GO` `landing_sites`, active `cyclones` warning cones via `CycloneService`, and `restricted_zones` via `GeofenceService`)
#     * `async def compute_safe_route(db, user_id: UUID | None, lat: float, lon: float, prefer_type: str | None, land_router: LandRouterProvider | None) -> SafeRouteOut`
#       (queries `safe_locations` excluding any harbour linked to a `NO_GO` site and excluding `restricted_zones`, computes geodesic distance & bearing, builds GeoJSON LineString + map link, attaches helplines and `"guidance, not navigation"`, logs to `safe_route_requests`)
#     * `async def list_safe_locations(db, lang: str) -> list[SafeLocationOut]`
# INPUTS:                User GPS `(lat, lon)`, `status_cache`, `cyclones`, `restricted_zones`, `safe_locations`, `helplines`.
# OUTPUTS:               `SafeRouteOut` with GeoJSON guidance line, bearing, distance, helplines, and `"guidance, not navigation"` disclaimer.
# CONNECTS TO:           app/safety/models.py, app/safety/geofence.py, app/safety/helplines.py, app/advisory/models.py, app/satellite/cyclones.py, app/safety/router.py, app/whatsapp/flows_safety.py.
# DATA NOTES:            `OSRM_BASE_URL` is optional (`TODO: confirm`); marine segments use straight geodesic bearing/line while coastal road segments may use OSRM.
# GOTCHAS:               Verify `ST_MakePoint(lon, lat)` argument order; never route a fisherman INTO a harbour whose current status is `NO_GO` or into an active restricted zone.
# TODO:                  1) Implement hazard exposure check across `NO_GO` sites, cyclones, and restricted zones 2) Implement PostGIS nearest valid safe-location query
#                        3) Implement OSRM optional routing + geodesic fallback 4) Attach helplines and `"guidance, not navigation"`.
