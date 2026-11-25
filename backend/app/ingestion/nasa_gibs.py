# FILE:                  backend/app/ingestion/nasa_gibs.py
# PURPOSE:               NASA GIBS WMTS/tile metadata adapter for SST, chlorophyll-a, and satellite cloud-imagery map overlays (`is_official=False` raw imagery/NASA EOSDIS).
# FEATURES:              Satellite ocean layers (F8), Cyclone cloud imagery overlay (F13), Provenance (F14)
# TECH:                  `httpx.AsyncClient`, NASA GIBS WMTS GetCapabilities / XYZ tile templates (`TODO: confirm layer IDs`), `BaseDataAdapter`.
# CONTENTS TO IMPLEMENT:
#   - `class NasaGibsAdapter(BaseDataAdapter)`:
#     * `source_name = "NASA_GIBS"`, `is_official = False` (or `NASA_EOSDIS` provenance tagged accurately)
#     * `layer_ids = {"sst": "TODO: confirm GIBS SST layer ID", "chlorophyll": "TODO: confirm GIBS Chl-a layer ID", "cloud": "TODO: confirm GIBS cloud/IR layer ID"}`
#     * `async def fetch_daily_tile_metadata(target_date: date) -> list[EoGridRecord]`
# INPUTS:                Target `Asia/Kolkata` / UTC date.
# OUTPUTS:               Tile URL templates and `SatelliteProvenance` metadata records.
# CONNECTS TO:           app/ingestion/base.py, app/satellite/layers.py, app/satellite/cyclones.py, app/satellite/provenance.py, app/jobs/satellite_jobs.py.
# DATA NOTES:            NASA GIBS layers use EPSG:4326 or EPSG:3857 tile matrices; verify tile matrix set alignment with frontend map library.
# GOTCHAS:               Latest-day GIBS tiles may lag by several hours; fall back to most recent available pass date and record exact `pass_timestamp` in `satellite_provenance`.
# TODO:                  1) Confirm exact NASA GIBS WMTS layer IDs and tile matrix sets 2) Implement GetCapabilities / availability check.
