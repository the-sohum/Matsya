# FILE:                  backend/app/satellite/provenance.py
# PURPOSE:               Records full satellite/sensor lineage for every ingested EO artifact and serves the `"satellite data used today"` transparency endpoint.
# FEATURES:              Satellite data provenance (F14)
# TECH:                  SQLAlchemy async queries over `satellite_provenance`.
# CONTENTS TO IMPLEMENT:
#   - `class ProvenanceService`:
#     * `async def record_provenance(db, satellite_name, sensor_name, product_id, parameter, pass_timestamp, spatial_resolution_m, cloud_cover_pct, source_url) -> SatelliteProvenance`
#     * `async def get_today_provenance(db, now_ist: datetime) -> list[SatelliteProvenanceOut]` (returns all EO artifacts used on current `Asia/Kolkata` calendar date)
# INPUTS:                Metadata emitted by `nasa_gibs.py`, `copernicus_marine.py`, `isro_mosdac.py`, `incois_pfz.py`, `incois_bloom.py`.
# OUTPUTS:               `SatelliteProvenance` DB records and `"satellite data used today"` DTO list.
# CONNECTS TO:           app/satellite/models.py, app/satellite/layers.py, app/satellite/fronts.py, app/satellite/bloom.py, app/satellite/router.py.
# DATA NOTES:            Filter "today" using `Asia/Kolkata` midnight-to-midnight boundaries converted to UTC `TIMESTAMPTZ`.
# GOTCHAS:               Every EO output shown to fishermen (F8-F11, F13, F15) must reference a valid `provenance_id` so claims remain auditable.
# TODO:                  1) Implement `record_provenance` helper 2) Implement `get_today_provenance` anchored in `Asia/Kolkata`.
