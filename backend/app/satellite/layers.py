# FILE:                  backend/app/satellite/layers.py
# PURPOSE:               Processes and serves SST and chlorophyll-a satellite raster tiles / GeoJSON grids and computes per-site seasonal baseline anomalies.
# FEATURES:              Satellite ocean layers (F8)
# TECH:                  `xarray`, `netCDF4`, `rasterio`, `numpy`, `pyproj`, `shapely`.
# CONTENTS TO IMPLEMENT:
#   - `class SatelliteLayersService`:
#     * `async def ingest_ocean_grids(db, sst_dataset, chl_dataset, provenance_id: UUID) -> int`
#       (samples SST & Chl-a near Karnataka `landing_sites`, computes anomaly vs seasonal baseline, handles cloud-masked NaNs, inserts `ocean_indicators`)
#     * `async def get_layer_metadata(db) -> list[LayerMetadataOut]` (SST, Chl-a, NASA GIBS cloud imagery)
#     * `async def get_site_indicators(db, site_id: UUID) -> OceanIndicatorOut`
#     * `async def get_layer_geojson_or_tile(db, parameter: str, bbox: tuple[float, float, float, float] | None) -> GeoJsonFeatureCollectionOut`
# INPUTS:                Normalized grids from `copernicus_marine.py`, `nasa_gibs.py`, `isro_mosdac.py`, and Karnataka `landing_sites` coordinates.
# OUTPUTS:               Persisted `ocean_indicators` rows and raster tile/GeoJSON layer payloads.
# CONNECTS TO:           app/satellite/models.py, app/satellite/provenance.py, app/ingestion/copernicus_marine.py, app/ingestion/nasa_gibs.py, app/satellite/router.py.
# DATA NOTES:            Coastal pixels can be masked by land-sea flags or clouds; query nearest valid offshore pixel within configured search radius while preserving `cloud_obscured=True` when obscured.
# GOTCHAS:               NetCDF lon conventions vary (`0..360` vs `-180..180`); normalize longitudes to `-180..180` (`SRID 4326`) before spatial matching.
# TODO:                  1) Implement seasonal baseline anomaly calculation 2) Implement cloud-mask aware site extraction 3) Implement layer metadata & GeoJSON/tile endpoint backing.
