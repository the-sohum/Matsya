# FILE:                  backend/app/advisory/rules.py
# PURPOSE:               Deterministic Go/Caution/No-Go evaluation engine computing a landing site's risk level and reason codes for each 3-hour slot.
# FEATURES:              Site-wise safety status (F1), Data freshness & quality safeguard (F2)
# TECH:                  Pure Python; reads thresholds strictly from external `thresholds.yaml` (zero hardcoded threshold numbers, zero LLM usage).
# CONTENTS TO IMPLEMENT:
#   - `RiskLevel(str, Enum)`: `GO`, `CAUTION`, `NO_GO`, `NO_DATA`
#   - `ReasonCode(str, Enum)`: `HIGH_WAVE`, `STEEP_WAVE_PERIOD`, `HIGH_WIND`, `STRONG_CURRENT`, `OFFICIAL_WARNING`, `STALE_OR_MISSING_DATA`, `ANOMALOUS_DATA`
#   - `StatusResult(BaseModel)`: `level: RiskLevel`, `reason_codes: list[ReasonCode]`, `source: str`, `is_official: bool`, `updated_at: datetime`
#   - `worst_level(levels: Sequence[RiskLevel]) -> RiskLevel`
#   - `evaluate_slot(forecast: Forecast | None, quality_ok: bool, official_warnings: Sequence[OfficialWarning], thresholds: ThresholdConfig) -> StatusResult`
# INPUTS:                Validated `Forecast` slot (wave height, wave period, wind speed, current), `quality_ok` bool from `quality.py`, active official IMD/INCOIS warnings, `ThresholdConfig`.
# OUTPUTS:               Deterministic `StatusResult` with machine-readable `reason_codes`, provenance, and timestamp.
# CONNECTS TO:           app/advisory/quality.py, app/advisory/service.py, app/jobs/forecast_jobs.py, config/thresholds.yaml.
# DATA NOTES:            Asymmetric satellite rule: satellite EO layers (F8-F15) NEVER downgrade `NO_GO`/`CAUTION` and bloom alerts NEVER alter risk level.
# GOTCHAS:               NEVER invoke an LLM here. Missing/stale/anomalous inputs MUST return `NO_DATA`. Active official warnings MUST force `NO_GO` even if local forecast metrics look mild.
# TODO:                  1) Guard missing/invalid forecast -> `NO_DATA` 2) Check active official warnings -> force `NO_GO`
#                        3) Evaluate wave height, wave period, wind, current against `ThresholdConfig` 4) Aggregate via `worst_level()`.
