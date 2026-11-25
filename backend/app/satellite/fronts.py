# FILE:                  backend/app/satellite/fronts.py
# PURPOSE:               Detects ocean thermal fronts from 2D satellite SST grids using gradient edge detection and persists them as GeoJSON/PostGIS MultiLineStrings.
# FEATURES:              Ocean front detection (F9)
# TECH:                  `numpy`, `scikit-image` (`filters.sobel`, `measure.find_contours` / Cayula-Cornillon histogram edge step), `shapely` (`LineString`, `MultiLineString`).
# CONTENTS TO IMPLEMENT:
#   - `detect_sst_fronts_from_grid(sst_grid: np.ndarray, lats: np.ndarray, lons: np.ndarray, grad_threshold: float) -> list[FrontLineResult]`
#     (applies cloud/land mask, computes Sobel/Cayula-Cornillon SST gradient magnitude, vectorizes contiguous front lines into `SRID 4326` LineStrings)
#   - `class OceanFrontService`:
#     * `async def run_front_detection(db, sst_dataset, provenance_id: UUID) -> int`
#     * `async def get_latest_fronts_geojson(db) -> GeoJsonFeatureCollectionOut` (labels every feature strictly `"front detected"`, NEVER `"fish are here"`)
# INPUTS:                2D SST array + lat/lon coordinate vectors (`xarray.DataArray`) and `provenance_id`.
# OUTPUTS:               `ocean_fronts` PostGIS records and RFC 7946 GeoJSON FeatureCollection.
# CONNECTS TO:           app/satellite/models.py, app/satellite/fish_index.py, app/jobs/satellite_jobs.py, app/satellite/router.py.
# DATA NOTES:            Copy rule: output labels MUST say `"front detected"` and NEVER `"fish are here"`.
# GOTCHAS:               Mask out `NaN` cloud/land boundaries BEFORE running Sobel so artificial sharp edges at the coastline or cloud borders do not produce false ocean fronts.
# TODO:                  1) Implement NaN-safe coastal/cloud masking before gradient computation 2) Vectorize contours to `(lon, lat)` LineStrings 3) Persist to `ocean_fronts`.
