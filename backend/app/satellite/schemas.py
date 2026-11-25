# FILE:                  backend/app/satellite/schemas.py
# PURPOSE:               Pydantic v2 response schemas for EO raster/GeoJSON layers, ocean indicators, fronts, fish zones, PFZ, blooms, cyclones, and provenance.
# FEATURES:              Satellite layers (F8), Fronts (F9), Fish index (F10), PFZ (F11), Cyclones (F13), Provenance (F14), Bloom watch (F15)
# TECH:                  Pydantic v2 (`BaseModel`), GeoJSON Feature / FeatureCollection structures.
# CONTENTS TO IMPLEMENT:
#   - `SatelliteProvenanceOut`: `satellite_name`, `sensor_name`, `product_id`, `parameter`, `pass_timestamp`, `spatial_resolution_m`, `processing_timestamp`, `cloud_cover_pct`, `source_url`
#   - `LayerMetadataOut`: `parameter` (`sst`/`chlorophyll`/`cloud`), `tile_url_template`, `geojson_available`, `provenance: SatelliteProvenanceOut`
#   - `OceanIndicatorOut`: `site_id`, `sst_c`, `sst_anomaly_c`, `chl_a_mg_m3`, `chl_anomaly`, `cloud_obscured`, `observed_at`, `provenance`
#   - `GeoJsonFeatureCollectionOut`: generic RFC 7946 FeatureCollection with `properties` carrying copy-rule labels (`"front detected"`, `"possible bloom detected by satellite"`, `"no clear pass"`)
#   - `FishAggregationZoneOut`: `centroid_lat`, `centroid_lon`, `distance_km`, `bearing_deg`, `confidence`, `index_score`, `is_official=False`, `disclaimer` (never catch guarantee)
#   - `PfzResponseOut`: `available: bool`, `advisories: list[...]`, `official_portal_note: str`, `source`
#   - `BloomAlertOut`: `severity`, `cloud_obscured`, `copy_label` (`"possible bloom detected by satellite"` or `"no clear pass"`), `source`, `pass_timestamp`, `cloud_cover_caveat`, `never_alters_risk_status=True`
#   - `CycloneOut`: `imd_id`, `name`, `category`, `status`, `advisory_text`, `is_official`, `track_geojson`, `cloud_overlay_url`, `issued_at`
# INPUTS:                Track 2 ORM models and GeoJSON geometries.
# OUTPUTS:               Typed REST and OpenAPI schemas enforcing mandatory copy rules and provenance.
# CONNECTS TO:           app/satellite/router.py, app/satellite/*.py.
# DATA NOTES:            GeoJSON coordinates MUST be `[lon, lat]` (`SRID 4326`).
# GOTCHAS:               Enforce required disclaimers and non-official flags directly in schema defaults/validators so clients never mislabel heuristic fish hints as official.
# TODO:                  1) Define Pydantic v2 schemas for F8-F15 including explicit provenance and copy-rule fields.
