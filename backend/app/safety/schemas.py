# FILE:                  backend/app/safety/schemas.py
# PURPOSE:               Pydantic v2 request and response schemas for SOS events, safe-location routing, trip check-ins, geofence checks, and helplines.
# FEATURES:              SOS (F16), Helplines (F17), Safe route (F19), Trip check-in (F20), Restricted zones (F21)
# TECH:                  Pydantic v2 (`BaseModel`, `Field`, `UUID`, `datetime`).
# CONTENTS TO IMPLEMENT:
#   - `SosTriggerIn`: `lat: float`, `lon: float`, `note: str | None`
#   - `SosEventOut`: `id`, `status`, `lat`, `lon`, `notified_contacts_count`, `triggered_at`, `cancelled_at`, `cellular_warning`, `disclaimer` (`not EPIRB/VHF substitute`)
#   - `SafeRouteIn`: `lat: float`, `lon: float`, `prefer_type: str | None`
#   - `SafeLocationOut`: `id`, `name`, `location_type`, `lat`, `lon`, `facilities`
#   - `SafeRouteOut`: `hazard_exposure: list[str]`, `nearest_safe_location: SafeLocationOut`, `distance_km`, `bearing_deg`, `route_geojson`, `map_link`, `helplines: list[HelplineOut]`, `disclaimer` (`"guidance, not navigation"`)
#   - `TripStartIn`: `site_id: UUID | None`, `expected_return_at: datetime`
#   - `TripExtendIn`: `new_expected_return_at: datetime`
#   - `TripOut`: `id`, `status`, `started_at`, `expected_return_at`, `extended_until`, `checked_in_at`
#   - `GeofenceCheckOut`: `in_restricted_zone: bool`, `zones: list[dict]`, `dataset_populated: bool`
#   - `HelplineOut` / `HelplineAdminIn`: `id`, `name`, `category`, `phone_number`, `whatsapp_number`, `is_official`
# INPUTS:                HTTP payloads and WhatsApp safety flow parameters.
# OUTPUTS:               Typed request/response DTOs with mandatory emergency disclaimers.
# CONNECTS TO:           app/safety/router.py, app/safety/*.py, app/whatsapp/flows_safety.py.
# DATA NOTES:            Validate `lat` in `[-90, 90]` and `lon` in `[-180, 180]`.
# GOTCHAS:               Include explicit `disclaimer` fields on both `SosEventOut` and `SafeRouteOut`.
# TODO:                  1) Define Pydantic v2 schemas for F16, F17, F19, F20, F21 with lat/lon bounds validation.
