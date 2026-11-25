# FILE:                  backend/app/jobs/satellite_jobs.py
# PURPOSE:               Scheduled Jobs 4-6: daily satellite EO ingestion chained into fronts/fish-index/bloom detection, plus 30-minute IMD cyclone warning ingestion.
# FEATURES:              Urgent alerts (F4), Satellite layers (F8), Ocean fronts (F9), Fish index (F10), PFZ (F11), Cyclones (F13), Provenance (F14), Bloom watch (F15)
# TECH:                  `async_session_factory`, `NasaGibsAdapter`, `CopernicusMarineAdapter`, `IsroMosdacAdapter`, `IncoisPfzAdapter`, `IncoisBloomAdapter`, `ImdCycloneAdapter`.
# CONTENTS TO IMPLEMENT:
#   - `async def run_daily_satellite_eo_pipeline() -> None`:
#     1. (Job 4) Ingest daily SST/Chl-a/cloud metadata & grids from Copernicus Marine, NASA GIBS, ISRO MOSDAC, INCOIS PFZ, and INCOIS Bloom; record `satellite_provenance`
#     2. (Job 5) Immediately run `SatelliteLayersService.ingest_ocean_grids(...)`, `OceanFrontService.run_front_detection(...)`,
#        `FishIndexService.compute_and_store_zones(...)`, and `BloomWatchService.detect_bloom_candidates(...)`
#   - `async def run_cyclone_ingestion_job() -> None`:
#     * (Job 6, every 30 min) Fetch official IMD bulletins via `ImdCycloneAdapter`, update `cyclones` & `cyclone_track_points`,
#       and trigger `AlertService.dispatch_urgent_alerts(...)` + `AdvisoryService.recompute_all_sites(...)` if new/escalated official warnings arrive
# INPUTS:                Track 2 EO adapters and IMD cyclone adapter.
# OUTPUTS:               Updated EO tables, provenance rows, cyclone tracks, and urgent cyclone notifications.
# CONNECTS TO:           app/jobs/scheduler.py, app/ingestion/*.py, app/satellite/*.py, app/alerts/service.py, scripts/run_ingestion_once.py.
# DATA NOTES:            Job 5 runs immediately after Job 4 completes so fronts, fish zones, and blooms use the exact same `provenance_id`.
# GOTCHAS:               Bloom detection (Job 5) MUST NEVER write to or alter `status_cache` `GO`/`CAUTION`/`NO_GO` status.
# TODO:                  1) Implement chained `run_daily_satellite_eo_pipeline()` 2) Implement 30-minute `run_cyclone_ingestion_job()`.
