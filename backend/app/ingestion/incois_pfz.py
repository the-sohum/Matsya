# FILE:                  backend/app/ingestion/incois_pfz.py
# PURPOSE:               Official INCOIS Potential Fishing Zone (PFZ) advisory adapter (`is_official=True`) with graceful unavailable fallback.
# FEATURES:              Official PFZ display (F11)
# TECH:                  `httpx.AsyncClient`, `BaseDataAdapter`.
# CONTENTS TO IMPLEMENT:
#   - `class IncoisPfzAdapter(BaseDataAdapter)`:
#     * `source_name = "INCOIS_PFZ"`, `is_official = True`
#     * `endpoint_url = "TODO: confirm official INCOIS PFZ advisory access method"`
#     * `official_portal_url = "TODO: confirm official INCOIS PFZ public portal URL"`
#     * `async def fetch_pfz_advisories() -> PfzIngestionResult` (returns `available=False` + `official_portal_url` cleanly when uningestible or cloudy)
# INPUTS:                INCOIS PFZ Karnataka sector bulletin feed (`TODO: confirm`).
# OUTPUTS:               Normalized PFZ geometries/text or clean unavailable status for F11 fallback.
# CONNECTS TO:           app/ingestion/base.py, app/satellite/fish_index.py, app/jobs/satellite_jobs.py.
# DATA NOTES:            PFZ advisories are not generated during monsoon fishing bans or under heavy cloud cover; unavailable is a normal operational state.
# GOTCHAS:               Never crash the daily satellite job if INCOIS PFZ is unavailable or format changes; degrade cleanly to empty payload + portal note.
# TODO:                  1) Confirm INCOIS PFZ Karnataka sector format (text/table/shapefile/API) 2) Implement parser and clean unavailable return state.
