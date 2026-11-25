# FILE:                  backend/app/advisory/quality.py
# PURPOSE:               Data freshness gate, physical range validation, and statistical anomaly detection protecting the safety engine from corrupt or stale feeds.
# FEATURES:              Data freshness & quality safeguard (F2)
# TECH:                  `numpy`, `scikit-learn` (`IsolationForest` or rolling z-score), `thresholds.yaml`, `MAX_FORECAST_AGE_H`.
# CONTENTS TO IMPLEMENT:
#   - `QualityReport(BaseModel)`: `is_valid: bool`, `status` (`HEALTHY`/`STALE`/`ANOMALOUS`/`ERROR`), `freshness_age_s: int`, `anomaly_score: float | None`, `failure_reasons: list[str]`
#   - `validate_freshness(fetched_at: datetime, now: datetime, max_age_hours: int) -> bool`
#   - `validate_physical_bounds(forecast: Forecast, bounds: QualityBoundsConfig) -> list[str]`
#   - `detect_anomalies(recent_series: Sequence[Forecast], candidate: Forecast, z_threshold: float) -> tuple[bool, float]`
#   - `async def evaluate_and_log_health(db: AsyncSession, source_name: str, forecasts: Sequence[Forecast], config: ThresholdConfig) -> dict[UUID, QualityReport]`
# INPUTS:                Ingested `Forecast` rows, `MAX_FORECAST_AGE_H` from `Settings`, `quality_bounds` from `thresholds.yaml`.
# OUTPUTS:               Per-forecast validity flags and persisted `DataSourceHealth` records; any failed check forces `NO_DATA` upstream.
# CONNECTS TO:           app/advisory/models.py, app/advisory/rules.py, app/jobs/forecast_jobs.py, config/thresholds.yaml.
# DATA NOTES:            `fetched_at` and `now` must both be timezone-aware UTC/IST `datetime` objects.
# GOTCHAS:               Never interpolate or fill missing metrics to pass validation; if data is stale, missing, or anomalous, fail closed to `NO_DATA`.
# TODO:                  1) Implement freshness check against `MAX_FORECAST_AGE_H` 2) Implement range validation from `thresholds.yaml`
#                        3) Implement rolling z-score / Isolation Forest anomaly check 4) Persist results to `data_source_health`.
