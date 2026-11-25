# FILE:                  backend/app/advisory/models.py
# PURPOSE:               SQLAlchemy 2.0 async ORM models for landing sites, marine forecasts, deterministic status cache, site condition ratings, and data source health.
# FEATURES:              Site-wise status (F1), Data freshness & quality safeguard (F2), Site conditions rating (F12)
# TECH:                  SQLAlchemy 2.0 (`Mapped`, `mapped_column`), PostgreSQL `UUID`, `TIMESTAMPTZ`, `JSONB`, GeoAlchemy2 `Geometry('POINT', srid=4326)`.
# CONTENTS TO IMPLEMENT:
#   - `LandingSite` (`landing_sites`): `id` UUID PK, `code` str unique, `name_en`, `name_kn`, `name_hi`, `district`, `exposure_factor` float,
#     `location` Geometry(POINT, 4326), `hazard_radius_m` float, `is_active` bool, `created_at`, `updated_at`
#   - `Forecast` (`forecasts`): `id` UUID PK, `site_id` FK, `source` str, `is_official` bool, `slot_start` TIMESTAMPTZ, `slot_end` TIMESTAMPTZ,
#     `wave_height_m` float|None, `wave_period_s` float|None, `wind_speed_ms` float|None, `current_speed_ms` float|None,
#     `fetched_at` TIMESTAMPTZ, `is_valid` bool, `anomaly_score` float|None
#   - `StatusCache` (`status_cache`): `id` UUID PK, `site_id` FK, `slot_start` TIMESTAMPTZ, `slot_end` TIMESTAMPTZ,
#     `risk_level` str (`GO`/`CAUTION`/`NO_GO`/`NO_DATA`), `reason_codes` JSONB/ARRAY, `source` str, `is_official` bool, `last_updated` TIMESTAMPTZ,
#     `UniqueConstraint("site_id", "slot_start")`
#   - `SiteRating` (`site_ratings`): `id` UUID PK, `site_id` FK, `slot_start` TIMESTAMPTZ, `rating` str (`Calm`/`Moderate`/`Rough`),
#     `score` float, `factors_jsonb` JSONB, `computed_at` TIMESTAMPTZ, `UniqueConstraint("site_id", "slot_start")`
#   - `DataSourceHealth` (`data_source_health`): `id` UUID PK, `source_name` str, `checked_at` TIMESTAMPTZ,
#     `status` str (`HEALTHY`/`STALE`/`ANOMALOUS`/`ERROR`), `freshness_age_s` int|None, `anomaly_flag` bool, `details_jsonb` JSONB
# INPUTS:                Imported by `alembic/env.py` and Track 1 services/jobs.
# OUTPUTS:               ORM table mappings for Track 1 persistence.
# CONNECTS TO:           app/core/database.py, app/advisory/service.py, app/advisory/quality.py, app/jobs/forecast_jobs.py.
# DATA NOTES:            All slot boundaries are 3-hourly intervals anchored in `Asia/Kolkata` and stored as UTC `TIMESTAMPTZ`; PostGIS POINT uses `(lon, lat)` order in `SRID 4326`.
# GOTCHAS:               Use `UniqueConstraint("site_id", "slot_start")` on `status_cache` and `site_ratings` to support atomic PostgreSQL `ON CONFLICT DO UPDATE` upserts.
# TODO:                  1) Define all 5 SQLAlchemy 2.0 ORM classes with indexes, constraints, and relationships.
