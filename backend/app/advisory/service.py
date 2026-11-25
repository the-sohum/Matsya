# FILE:                  backend/app/advisory/service.py
# PURPOSE:               Application service orchestrating site queries, `status_cache` computation/retrieval, compact offline summaries, ETag hashing, and web-push hook.
# FEATURES:              Site-wise status (F1), Data freshness safeguard (F2), Low-bandwidth backend support (F7), Site conditions rating (F12)
# TECH:                  SQLAlchemy async queries, PostgreSQL `INSERT ... ON CONFLICT DO UPDATE`, JSON serialization for ETag, stubbed Web Push hook.
# CONTENTS TO IMPLEMENT:
#   - `class AdvisoryService`:
#     * `async def list_sites(db, district: str | None = None) -> list[LandingSiteOut]`
#     * `async def get_site_status(db, site_id: UUID, lang: str) -> SiteStatusResponse` (returns today + next 2-3 days in 3-hour slots; yields `NO_DATA` if cache missing/stale)
#     * `async def get_compact_summary(db, site_id: UUID, lang: str) -> tuple[CompactSiteSummaryOut, str]` (returns DTO + ETag)
#     * `async def get_site_forecasts(db, site_id: UUID) -> list[ForecastSlotOut]`
#     * `async def get_site_rating(db, site_id: UUID, lang: str) -> SiteRatingOut`
#     * `async def recompute_all_sites(db) -> list[StatusTransitionEvent]` (runs `quality.py` -> `rules.py` -> `rating.py`, upserts `status_cache` & `site_ratings`, detects `NO_GO` transitions)
#     * `async def get_data_source_health(db) -> list[DataSourceHealthOut]`
#     * `async def notify_web_push_stub(site_id: UUID, event: StatusTransitionEvent) -> None` (stubbed push hook for future PWA)
# INPUTS:                Async DB session, `site_id`, user `lang`, ingested `forecasts` and active official warnings.
# OUTPUTS:               Upserted `status_cache`/`site_ratings` rows, `StatusTransitionEvent` list for F4 urgent alerts, and localized API DTOs.
# CONNECTS TO:           app/advisory/models.py, app/advisory/quality.py, app/advisory/rules.py, app/advisory/rating.py, app/advisory/templates.py, app/advisory/router.py, app/jobs/forecast_jobs.py.
# DATA NOTES:            Always return `NO_DATA` if `status_cache.last_updated` exceeds `MAX_FORECAST_AGE_H` at read time as a second line of defense.
# GOTCHAS:               Ensure `recompute_all_sites` captures previous `risk_level` before upsert so `alerts/service.py` accurately detects transitions into `NO_GO`.
# TODO:                  1) Implement read methods returning `NO_DATA` on stale/missing cache 2) Implement `recompute_all_sites` returning transition events 3) Stub `notify_web_push_stub`.
