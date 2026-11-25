# FILE:                  backend/tests/test_safety_routing.py
# PURPOSE:               Tests for hazard detection, safe-location routing, overdue trip check-in escalation, restricted-zone empty handling, and SOS opt-in gating.
# FEATURES:              One-tap SOS (F16), Emergency contacts (F18), Route to safer location (F19), Return-time check-in (F20), Restricted-zone alert (F21)
# TECH:                  `pytest`, `pytest-asyncio`, PostGIS test fixtures, mocked messaging & OSRM providers.
# CONTENTS TO IMPLEMENT:
#   - `test_safe_route_avoids_no_go_and_restricted_zones`: given origin inside a `NO_GO` zone and two candidate harbours (one `NO_GO`, one `GO`), routes to nearest valid `GO`/`CAUTION` location with distance, bearing, GeoJSON line, helplines, and `"guidance, not navigation"`
#   - `test_restricted_zone_empty_table_returns_cleanly`: when `restricted_zones` has 0 rows, geofence check returns empty without errors
#   - `test_overdue_trip_reminder_then_family_escalation`: trip past `expected_return_at + TRIP_GRACE_MINUTES` sends fisherman reminder first, then escalates to `ACTIVE` opted-in family contacts only
#   - `test_sos_only_notifies_active_opted_in_contacts_and_supports_cancel`: `PENDING` contacts receive no SOS; false-alarm cancellation updates status and notifies contacts
# INPUTS:                PostGIS test geometries (`SRID 4326`), mocked `MessagingProvider` and `LandRouterProvider`.
# OUTPUTS:               Assertions verifying Track 3 geo-routing and emergency workflow safety guarantees.
# CONNECTS TO:           backend/app/safety/routing.py, backend/app/safety/trips.py, backend/app/safety/sos.py, backend/app/safety/geofence.py.
# DATA NOTES:            Test geometries must use Karnataka coastal bounds or clearly synthetic coordinates in `SRID 4326`.
# GOTCHAS:               Ensure `PENDING` or `DECLINED` emergency contacts are NEVER messaged on SOS or overdue trip escalation.
# TODO:                  1) Seed test `safe_locations` and `status_cache` 2) Test safe-route selection, trip escalation timeline, and SOS opt-in filtering.
