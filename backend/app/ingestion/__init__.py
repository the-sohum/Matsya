# FILE:                  backend/app/ingestion/__init__.py
# PURPOSE:               Public exports for pluggable external marine, meteorological, satellite EO, and geospatial data adapters.
# FEATURES:              Forecast ingestion (F1-F2), Satellite EO (F8-F15), Safe-location OSM seeding (F19)
# TECH:                  Python package exports.
# CONTENTS TO IMPLEMENT:
#   - Re-export `BaseDataAdapter`, `NormalizedForecastRecord`, `OfficialWarningRecord`, `EoGridRecord`, and concrete adapters
#   - `__all__` list
# INPUTS:                Submodules in `app/ingestion/`.
# OUTPUTS:               Clean adapter registry for `app/jobs/*.py` and `scripts/run_ingestion_once.py`.
# CONNECTS TO:           app/ingestion/*.py.
# DATA NOTES:            Every ingested record MUST tag `source` and `is_official: bool`.
# GOTCHAS:               Never let an adapter raise unhandled network errors that crash the entire scheduler cycle; catch and log to `data_source_health`.
# TODO:                  1) Export base types and all 9 source adapters.
