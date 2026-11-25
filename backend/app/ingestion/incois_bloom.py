# FILE:                  backend/app/ingestion/incois_bloom.py
# PURPOSE:               Official INCOIS Algal Bloom Information Service bulletin adapter (`is_official=True`) used to cross-reference satellite HAB candidates.
# FEATURES:              Algal bloom watch (F15)
# TECH:                  `httpx.AsyncClient`, `BaseDataAdapter`.
# CONTENTS TO IMPLEMENT:
#   - `class IncoisBloomAdapter(BaseDataAdapter)`:
#     * `source_name = "INCOIS_ABIS"`, `is_official = True`
#     * `endpoint_url = "TODO: confirm INCOIS Algal Bloom Information Service access method"`
#     * `async def fetch_bloom_bulletins() -> list[IncoisBloomBulletin]`
# INPUTS:                INCOIS Algal Bloom Information Service feed (`TODO: confirm`).
# OUTPUTS:               Official bloom bulletin records used to enrich `bloom_alerts`.
# CONNECTS TO:           app/ingestion/base.py, app/satellite/bloom.py, app/jobs/satellite_jobs.py.
# DATA NOTES:            Informational only; cross-referenced in `bloom.py` and NEVER alters `GO`/`CAUTION`/`NO_GO`.
# GOTCHAS:               Return empty list gracefully if INCOIS ABIS publishes no active Karnataka bulletins or endpoint is unreachable.
# TODO:                  1) Confirm INCOIS ABIS feed/bulletin structure 2) Implement optional cross-reference parser.
