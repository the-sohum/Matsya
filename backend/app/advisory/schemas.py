# FILE:                  backend/app/advisory/schemas.py
# PURPOSE:               Pydantic v2 request and response schemas for landing sites, 3-hour safety slots, compact offline summaries, ratings, and source health.
# FEATURES:              Site-wise status (F1), Data freshness & quality safeguard (F2), Low-bandwidth backend support (F7), Site conditions rating (F12)
# TECH:                  Pydantic v2 (`BaseModel`, `ConfigDict(from_attributes=True)`), `datetime`, `UUID`.
# CONTENTS TO IMPLEMENT:
#   - `LandingSiteOut`: `id`, `code`, `name`, `district`, `lat`, `lon`, `exposure_factor`
#   - `StatusSlotOut`: `slot_start`, `slot_end`, `risk_level`, `reasons_localized: list[str]`, `reason_codes: list[str]`, `source`, `is_official`, `last_updated`, `disclaimer`
#   - `SiteStatusResponse`: `site: LandingSiteOut`, `current_status: StatusSlotOut`, `slots_3day: list[StatusSlotOut]`, `last_updated`, `disclaimer`
#   - `CompactSiteSummaryOut` (F7 low-bandwidth): minimal `site_code`, `site_name`, `risk_level`, `short_reason`, `rating`, `source`, `is_official`, `last_updated`, `disclaimer`
#   - `ForecastSlotOut`: normalized `wave_height_m`, `wave_period_s`, `wind_speed_ms`, `current_speed_ms`, `source`, `is_official`, `fetched_at`
#   - `SiteRatingOut`: `site_id`, `slot_start`, `rating` (`Calm`/`Moderate`/`Rough`), `disclaimer` (`"conditions today, not a guarantee"`), `computed_at`
#   - `DataSourceHealthOut`: `source_name`, `status`, `freshness_age_s`, `anomaly_flag`, `checked_at`
# INPUTS:                ORM models and localized template strings from `advisory/templates.py`.
# OUTPUTS:               JSON API payloads serialized by FastAPI and exported to `openapi.yaml`.
# CONNECTS TO:           app/advisory/router.py, app/advisory/service.py.
# DATA NOTES:            Every status/advisory schema MUST include `source`, `is_official`, `last_updated`, and mandatory `"follow official warnings"` disclaimer.
# GOTCHAS:               Keep `CompactSiteSummaryOut` minimal (< 500 bytes JSON) for 2G/edge coastal connectivity.
# TODO:                  1) Define Pydantic v2 response models with strict types and explicit provenance/disclaimer fields.
