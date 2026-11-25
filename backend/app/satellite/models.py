# FILE:                  backend/app/satellite/models.py
# PURPOSE:               SQLAlchemy 2.0 async ORM models for satellite provenance, ocean indicators, fronts, fish aggregation zones, PFZ advisories, blooms, and cyclones.
# FEATURES:              Satellite layers (F8), Fronts (F9), Fish index (F10), PFZ (F11), Cyclones (F13), Provenance (F14), Bloom watch (F15)
# TECH:                  SQLAlchemy 2.0, PostgreSQL `UUID`, `TIMESTAMPTZ`, `JSONB`, GeoAlchemy2 `Geometry(..., srid=4326)` with GIST spatial indexes.
# CONTENTS TO IMPLEMENT:
#   - `SatelliteProvenance` (`satellite_provenance`): `id`, `satellite_name`, `sensor_name`, `product_id`, `parameter`, `pass_timestamp`, `spatial_resolution_m`, `processing_timestamp`, `cloud_cover_pct`, `source_url`
#   - `OceanIndicator` (`ocean_indicators`): `id`, `site_id` FK(`landing_sites.id`), `provenance_id` FK, `sst_c`, `sst_anomaly_c`, `chl_a_mg_m3`, `chl_anomaly`, `observed_at`, `cloud_obscured`
#   - `OceanFront` (`ocean_fronts`): `id`, `provenance_id` FK, `detected_at`, `method`, `strength`, `geom` Geometry(MULTILINESTRING, 4326)
#   - `FishAggregationZone` (`fish_aggregation_zones`): `id`, `site_id` FK, `provenance_id` FK, `centroid` Geometry(POINT, 4326), `distance_km`, `bearing_deg`, `confidence` (`LOW`/`MEDIUM`/`HIGH`), `index_score`, `valid_date`
#   - `PfzAdvisory` (`pfz_advisories`): `id`, `site_id` nullable FK, `source`, `is_official`, `bulletin_date`, `advisory_text`, `geom` Geometry(GEOMETRY, 4326), `portal_url`
#   - `BloomAlert` (`bloom_alerts`): `id`, `site_id` nullable FK, `provenance_id` FK, `severity`, `cloud_obscured`, `notice_text`, `area_geom` Geometry(POLYGON, 4326), `detected_at`
#   - `Cyclone` (`cyclones`): `id`, `imd_id` unique, `name`, `category`, `status`, `advisory_text`, `is_official`, `issued_at`, `updated_at`
#   - `CycloneTrackPoint` (`cyclone_track_points`): `id`, `cyclone_id` FK, `point_time`, `category`, `wind_kt`, `position` Geometry(POINT, 4326), `cone_geom` Geometry(POLYGON, 4326)
# INPUTS:                Imported by `alembic/env.py` and Track 2 services/jobs.
# OUTPUTS:               Spatial and relational ORM persistence for all EO features.
# CONNECTS TO:           app/core/database.py, app/advisory/models.py (`landing_sites`), app/satellite/*.py.
# DATA NOTES:            All geometries use `SRID 4326` (longitude first, latitude second); all timestamps use `TIMESTAMPTZ`.
# GOTCHAS:               Use `Geometry('GEOMETRY', srid=4326)` for `pfz_advisories.geom` since official PFZ bulletins may be points, lines, or polygons.
# TODO:                  1) Define all 8 SQLAlchemy 2.0 ORM classes with GIST spatial indexes and provenance foreign keys.
