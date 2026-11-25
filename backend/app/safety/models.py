# FILE:                  backend/app/safety/models.py
# PURPOSE:               SQLAlchemy 2.0 async ORM models for safe locations, restricted zones, helplines, trip check-ins, SOS events, and safe-route requests.
# FEATURES:              SOS (F16), Helplines (F17), Safe route (F19), Trip check-in (F20), Restricted zones (F21)
# TECH:                  SQLAlchemy 2.0, PostgreSQL `UUID`, `TIMESTAMPTZ`, `JSONB`, GeoAlchemy2 `Geometry(..., srid=4326)` with GIST spatial indexes.
# CONTENTS TO IMPLEMENT:
#   - `SafeLocation` (`safe_locations`): `id`, `name_en`, `name_kn`, `name_hi`, `location_type` (`HARBOUR`/`LANDING_SITE`/`RELIEF_SHELTER`), `site_id` nullable FK(`landing_sites.id`), `geom` Geometry(POINT, 4326), `facilities_jsonb`, `is_active`
#   - `RestrictedZone` (`restricted_zones`): `id`, `name`, `zone_type`, `authority`, `geom` Geometry(MULTIPOLYGON, 4326), `active_from`, `active_to`, `is_active`
#   - `Helpline` (`helplines`): `id`, `name_en`, `name_kn`, `name_hi`, `category`, `phone_number`, `whatsapp_number`, `display_order`, `is_official`, `is_active`
#   - `Trip` (`trips`): `id`, `user_id` FK(`users.id`), `site_id` nullable FK, `started_at`, `expected_return_at`, `extended_until`, `checked_in_at`, `status` (`ACTIVE`/`EXTENDED`/`SAFE`/`OVERDUE_REMINDED`/`ESCALATED`), `reminder_sent_at`, `escalated_at`
#   - `SosEvent` (`sos_events`): `id`, `user_id` FK(`users.id`), `location` Geometry(POINT, 4326), `status` (`ACTIVE`/`CANCELLED`/`RESOLVED`), `triggered_at`, `cancelled_at`, `notified_contacts_count`
#   - `SafeRouteRequest` (`safe_route_requests`): `id`, `user_id` nullable FK, `origin` Geometry(POINT, 4326), `target_safe_location_id` FK, `hazard_detected` bool, `route_geom` Geometry(LINESTRING, 4326), `distance_km`, `bearing_deg`, `requested_at`
# INPUTS:                Imported by `alembic/env.py` and Track 3 services.
# OUTPUTS:               ORM mappings for safety, emergency, and spatial routing entities.
# CONNECTS TO:           app/core/database.py, app/users/models.py, app/advisory/models.py, app/safety/*.py.
# DATA NOTES:            All coordinates stored in `SRID 4326` (`lon, lat` order); use `geography` cast for meter/km PostGIS distance queries.
# GOTCHAS:               `restricted_zones` may legitimately contain 0 rows; queries must never crash when empty.
# TODO:                  1) Define all 6 SQLAlchemy 2.0 ORM classes with GIST indexes and TIMESTAMPTZ columns.
