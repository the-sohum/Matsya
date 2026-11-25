# FILE:                  backend/app/satellite/router.py
# PURPOSE:               FastAPI `/api/v1/satellite/*` router exposing EO layers, site ocean indicators, fronts, fish aggregation zones, PFZ, blooms, cyclones, and provenance.
# FEATURES:              Satellite layers (F8), Fronts (F9), Fish index (F10), PFZ (F11), Cyclones (F13), Provenance (F14), Bloom watch (F15)
# TECH:                  FastAPI `APIRouter(prefix="/api/v1/satellite")`, CORS via `CORS_ORIGINS`.
# CONTENTS TO IMPLEMENT:
#   - `GET /api/v1/satellite/layers` -> `list[LayerMetadataOut]` (F8, F13 cloud)
#   - `GET /api/v1/satellite/layers/{parameter}/geojson` -> `GeoJsonFeatureCollectionOut` (F8, optional `bbox`)
#   - `GET /api/v1/satellite/indicators/{site_id}` -> `OceanIndicatorOut` (F8)
#   - `GET /api/v1/satellite/fronts` -> `GeoJsonFeatureCollectionOut` (F9)
#   - `GET /api/v1/satellite/fish-zones/{site_id}` -> `list[FishAggregationZoneOut]` (F10)
#   - `GET /api/v1/satellite/pfz` -> `PfzResponseOut` (F11, optional `site_id`)
#   - `GET /api/v1/satellite/blooms` -> `list[BloomAlertOut]` (F15, optional `site_id`)
#   - `GET /api/v1/satellite/cyclones` -> `list[CycloneOut]` (F13)
#   - `GET /api/v1/satellite/provenance/today` -> `list[SatelliteProvenanceOut]` (F14)
# INPUTS:                HTTP GET requests with optional `site_id` or `bbox`, async DB session.
# OUTPUTS:               GeoJSON FeatureCollections and JSON DTOs with provenance and copy-rule disclaimers.
# CONNECTS TO:           app/satellite/*.py, app/core/database.py, app/main.py.
# DATA NOTES:            All coordinates in GeoJSON outputs follow `[lon, lat]` (`SRID 4326`).
# GOTCHAS:               Set compact `Cache-Control` headers on static daily raster/front GeoJSON responses to conserve coastal mobile bandwidth (F7).
# TODO:                  1) Register all 9 `/api/v1/satellite/*` endpoints with OpenAPI schemas and descriptions.
