# FILE:                  backend/app/advisory/router.py
# PURPOSE:               FastAPI `/api/v1` router exposing landing sites, 3-hour safety statuses, compact low-bandwidth summaries with ETag, forecasts, ratings, and source health.
# FEATURES:              Site-wise status (F1), Data freshness & quality safeguard (F2), Low-bandwidth backend support (F7), Site conditions rating (F12)
# TECH:                  FastAPI `APIRouter(prefix="/api/v1")`, `Response`, `Request`, `ETag` / `Cache-Control`, CORS via `CORS_ORIGINS`.
# CONTENTS TO IMPLEMENT:
#   - `GET /api/v1/sites` -> `list[LandingSiteOut]` (public, optional `district` filter)
#   - `GET /api/v1/sites/{site_id}` -> `LandingSiteOut` (public)
#   - `GET /api/v1/sites/{site_id}/status` -> `SiteStatusResponse` (`lang` query param, sets `Cache-Control` and `last_updated`)
#   - `GET /api/v1/sites/{site_id}/summary` -> `CompactSiteSummaryOut` (F7 low-bandwidth: computes `ETag`, handles `If-None-Match` -> 304, sets `Cache-Control`)
#   - `GET /api/v1/sites/{site_id}/forecasts` -> `list[ForecastSlotOut]`
#   - `GET /api/v1/sites/{site_id}/rating` -> `SiteRatingOut`
#   - `GET /api/v1/health/sources` -> `list[DataSourceHealthOut]` (F2 observability)
# INPUTS:                HTTP requests with optional `lang` (`kn`/`en`/`hi`), `If-None-Match` header, and `db: AsyncSession`.
# OUTPUTS:               JSON responses or HTTP 304 Not Modified with `ETag` and `Cache-Control` headers.
# CONNECTS TO:           app/advisory/service.py, app/advisory/schemas.py, app/core/dependencies.py, app/main.py.
# DATA NOTES:            CORS origins are configured globally on `FastAPI` via `Settings.CORS_ORIGINS`.
# GOTCHAS:               Do not require JWT auth on public site-status read routes so low-bandwidth fishermen can inspect landing-site status before signing in.
# TODO:                  1) Define all 7 routes with OpenAPI tags and response models 2) Wire `check_etag_not_modified` on `/summary`.
