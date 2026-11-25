# FILE:                  backend/app/satellite/bloom.py
# PURPOSE:               Detects potential harmful algal bloom (HAB) candidates from satellite chlorophyll-a & SST anomalies and cross-references INCOIS bloom bulletins.
# FEATURES:              Algal bloom watch (F15)
# TECH:                  `numpy`, `shapely`, PostGIS `POLYGON` (`SRID 4326`), `incois_bloom.py` cross-reference.
# CONTENTS TO IMPLEMENT:
#   - `class BloomWatchService`:
#     * `async def detect_bloom_candidates(db, chl_dataset, sst_dataset, provenance_id: UUID, incois_bulletins: Sequence[...]) -> list[BloomAlert]`
#       (checks coastal buffer around landing sites; if cloud cover obscures pixels, sets `cloud_obscured=True` and notice `"no clear pass"`;
#        otherwise flags anomaly candidates as `"possible bloom detected by satellite"` with severity, polygon, source, pass time, and cloud-cover caveat)
#     * `async def get_active_blooms(db, site_id: UUID | None = None) -> list[BloomAlertOut]`
# INPUTS:                Chlorophyll-a & SST satellite grids, cloud masks, `landing_sites`, and optional INCOIS Algal Bloom Information Service bulletins.
# OUTPUTS:               Informational `bloom_alerts` records and API/WhatsApp summaries.
# CONNECTS TO:           app/satellite/models.py, app/ingestion/incois_bloom.py, app/alerts/service.py, app/satellite/router.py, app/voice_rag/service.py.
# DATA NOTES:            Copy rules: `"possible bloom detected by satellite"` when detected; `"no clear pass"` when clouds obscure observation.
# GOTCHAS:               CRITICAL SAFETY INVARIANT: Bloom alerts are strictly informational and MUST NEVER alter `GO` / `CAUTION` / `NO_GO` in `status_cache`.
# TODO:                  1) Implement cloud-mask coverage check emitting `"no clear pass"` 2) Implement Chl-a/SST anomaly polygon extraction
#                        3) Cross-reference optional INCOIS bulletin 4) Verify zero write path to `status_cache`.
