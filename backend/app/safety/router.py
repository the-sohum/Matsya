# FILE:                  backend/app/safety/router.py
# PURPOSE:               FastAPI `/api/v1/safety/*` router exposing SOS trigger/cancel, safe-route computation, safe locations, trip check-in lifecycle, geofence check, and helplines.
# FEATURES:              SOS (F16), Helplines (F17), Safe route (F19), Trip check-in (F20), Restricted-zone alert (F21)
# TECH:                  FastAPI `APIRouter(prefix="/api/v1/safety")`, JWT `get_current_user` / `get_optional_user`, CORS via `CORS_ORIGINS`.
# CONTENTS TO IMPLEMENT:
#   - `POST /api/v1/safety/sos` -> `SosEventOut` (Auth: JWT)
#   - `POST /api/v1/safety/sos/{sos_id}/cancel` -> `SosEventOut` (Auth: JWT)
#   - `POST /api/v1/safety/route` -> `SafeRouteOut` (Auth: optional/JWT so even unauthenticated coastal users in danger can compute safe route)
#   - `GET /api/v1/safety/safe-locations` -> `list[SafeLocationOut]` (public)
#   - `POST /api/v1/safety/trips` -> `TripOut` (Auth: JWT)
#   - `GET /api/v1/safety/trips/active` -> `TripOut | None` (Auth: JWT)
#   - `POST /api/v1/safety/trips/{trip_id}/extend` -> `TripOut` (Auth: JWT)
#   - `POST /api/v1/safety/trips/{trip_id}/checkin` -> `TripOut` (Auth: JWT)
#   - `GET /api/v1/safety/geofence/check` -> `GeofenceCheckOut` (`lat`, `lon` query params)
#   - `GET /api/v1/safety/helplines` -> `list[HelplineOut]` (public, `lang` query param)
# INPUTS:                HTTP requests, JWT bearer tokens, GPS coordinates.
# OUTPUTS:               JSON safety responses with mandatory disclaimers.
# CONNECTS TO:           app/safety/*.py, app/core/dependencies.py, app/main.py.
# DATA NOTES:            Validate coordinates before passing to PostGIS queries.
# GOTCHAS:               Allow `POST /api/v1/safety/route` and `GET /api/v1/safety/helplines` without hard auth failure if a fisherman opens the web page in an emergency before logging in.
# TODO:                  1) Register all 10 `/api/v1/safety/*` routes with appropriate auth dependencies and OpenAPI schemas.
