# FILE:                  backend/app/jobs/__init__.py
# PURPOSE:               Public exports for the single-instance APScheduler background job orchestrator and task modules.
# FEATURES:              Scheduled ingestion, status recomputation, alert dispatch, trip check-in monitor, cleanup
# TECH:                  Python package exports.
# CONTENTS TO IMPLEMENT:
#   - Re-export `start_scheduler`, `shutdown_scheduler`, `scheduler`
#   - `__all__` list
# INPUTS:                Submodules in `app/jobs/`.
# OUTPUTS:               Lifecycle hooks invoked by `app/main.py` lifespan.
# CONNECTS TO:           app/main.py, app/jobs/scheduler.py.
# DATA NOTES:            All schedules operate in `Asia/Kolkata` timezone.
# GOTCHAS:               Must run in a single worker process only (see `jobs/scheduler.py`).
# TODO:                  1) Export `start_scheduler` and `shutdown_scheduler`.
