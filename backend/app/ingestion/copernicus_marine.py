# FILE:                  backend/app/ingestion/copernicus_marine.py
# PURPOSE:               Copernicus Marine Service NetCDF/xarray adapter downloading gridded SST and chlorophyll-a subsets for Karnataka coastal waters.
# FEATURES:              Satellite layers (F8), Ocean fronts (F9), Fish aggregation index (F10), Provenance (F14), Bloom watch (F15)
# TECH:                  `xarray`, `netCDF4`, `httpx` / Copernicus Marine Toolbox (`COPERNICUS_MARINE_USER`, `COPERNICUS_MARINE_PASSWORD`), `BaseDataAdapter`.
# CONTENTS TO IMPLEMENT:
#   - `class CopernicusMarineAdapter(BaseDataAdapter)`:
#     * `source_name = "COPERNICUS_MARINE"`, `is_official = False`
#     * `dataset_ids = {"sst": "TODO: confirm Copernicus SST product/dataset ID", "chl_a": "TODO: confirm Copernicus Chl-a product/dataset ID"}`
#     * `karnataka_bbox = "TODO: confirm coastal + offshore EEZ bounding box"`
#     * `async def fetch_ocean_grids(target_date: date) -> tuple[EoGridRecord | None, EoGridRecord | None]`
# INPUTS:                `COPERNICUS_MARINE_USER`, `COPERNICUS_MARINE_PASSWORD` from `Settings`.
# OUTPUTS:               Downloaded/subsetted `xarray.Dataset` grids for SST & Chl-a plus `SatelliteProvenance` metadata.
# CONNECTS TO:           app/ingestion/base.py, app/satellite/layers.py, app/satellite/fronts.py, app/satellite/bloom.py, app/jobs/satellite_jobs.py.
# DATA NOTES:            If credentials are unset in local dev, degrade gracefully (log `data_source_health` without crashing app startup).
# GOTCHAS:               NetCDF downloads can be large—always subset strictly to the Karnataka coastal/offshore bounding box and close `xarray`/`netCDF4` file handles promptly.
# TODO:                  1) Confirm Copernicus Marine dataset IDs and auth client 2) Subset to Karnataka bbox and return `xarray` datasets + provenance.
