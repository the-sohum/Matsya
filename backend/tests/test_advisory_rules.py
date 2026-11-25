# FILE:                  backend/tests/test_advisory_rules.py
# PURPOSE:               Unit and service tests for deterministic safety rules, data freshness/anomaly gates, and site condition ratings.
# FEATURES:              Site-wise status (F1), Data freshness & quality safeguard (F2), Site conditions rating (F12)
# TECH:                  `pytest`, `pytest-asyncio`, synthetic forecast fixtures.
# CONTENTS TO IMPLEMENT:
#   - `test_missing_forecast_returns_no_data`: missing forecast slot produces `RiskLevel.NO_DATA`
#   - `test_stale_forecast_returns_no_data`: forecast older than `MAX_FORECAST_AGE_H` fails quality gate and yields `NO_DATA`
#   - `test_out_of_range_or_anomalous_forecast_yields_no_data_and_logs_health`: range/anomaly check logs to `data_source_health` and yields `NO_DATA`
#   - `test_worst_factor_wins_aggregation`: e.g., `GO` wave + `CAUTION` wind + `NO_GO` current yields `NO_GO` with all relevant reason codes
#   - `test_official_warning_overrides_mild_metrics_to_no_go`: calm wave/wind/current + active IMD/INCOIS warning forces `NO_GO`
#   - `test_site_rating_deterministic_and_includes_disclaimer`: F12 returns `Calm`/`Moderate`/`Rough` deterministically with `"conditions today, not a guarantee"`
# INPUTS:                Synthetic `ForecastSlot`, `OfficialWarning`, and test-only `ThresholdConfig` objects.
# OUTPUTS:               Assertions verifying deterministic Track 1 invariants.
# CONNECTS TO:           backend/app/advisory/rules.py, backend/app/advisory/quality.py, backend/app/advisory/rating.py.
# DATA NOTES:            Use clearly marked synthetic test numbers; never assert real-world official thresholds unless verified.
# GOTCHAS:               Verify that no LLM client is imported or invoked anywhere in `advisory/rules.py` or `advisory/rating.py`.
# TODO:                  1) Write parameterized test cases for missing, stale, anomalous, worst-factor, warning-override, and F12 rating behavior.
