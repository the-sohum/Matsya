# FILE:                  backend/app/ingestion/base.py
# PURPOSE:               Abstract base adapter interface and normalized domain records enforcing mandatory `source` and `is_official` provenance tagging.
# FEATURES:              Data freshness & provenance (F1, F2, F8-F15)
# TECH:                  `abc.ABC`, `pydantic.BaseModel`, `app/core/protocols.py` (`DataSourceAdapter`), `httpx.AsyncClient`.
# CONTENTS TO IMPLEMENT:
#   - `NormalizedForecastRecord(BaseModel)`: `site_code`, `slot_start`, `slot_end`, `wave_height_m`, `wave_period_s`, `wind_speed_ms`, `current_speed_ms`, `source`, `is_official`, `fetched_at`
#   - `OfficialWarningRecord(BaseModel)`: `warning_id`, `source`, `is_official=True`, `severity`, `title`, `affected_sites_or_geom`, `issued_at`, `expires_at`
#   - `EoGridRecord(BaseModel)`: `parameter`, `satellite_name`, `sensor_name`, `product_id`, `pass_timestamp`, `spatial_resolution_m`, `cloud_cover_pct`, `source_url`, `data_ref`
#   - `class BaseDataAdapter(ABC)`: `source_name: str`, `is_official: bool`, `async def health_check() -> bool`, `async def fetch(...)`
# INPUTS:                Raw external API/file payloads parsed by concrete subclasses.
# OUTPUTS:               Uniform, unit-normalized Pydantic records tagged with provenance.
# CONNECTS TO:           app/core/protocols.py, all `app/ingestion/*.py` adapters, app/advisory/quality.py, app/jobs/*.py.
# DATA NOTES:            Normalize all forecast metrics to standard SI units (`wave_height_m`, `wave_period_s`, `wind_speed_ms`, `current_speed_ms`) and UTC `TIMESTAMPTZ`.
# GOTCHAS:               Explicitly mark `is_official=False` for non-official fallback feeds so they are NEVER presented as INCOIS/IMD official advisories.
# TODO:                  1) Define normalized record schemas 2) Define `BaseDataAdapter` with shared `httpx` retry/timeout helper.
