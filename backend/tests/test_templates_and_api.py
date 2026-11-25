# FILE:                  backend/tests/test_templates_and_api.py
# PURPOSE:               Tests for localized template fallback chains, root `/health`, `/api/v1` OpenAPI schema validity, and low-bandwidth ETag caching.
# FEATURES:              Site-wise status (F1), Low-bandwidth backend support (F7), OpenAPI contract
# TECH:                  `pytest`, `pytest-asyncio`, `httpx.AsyncClient`.
# CONTENTS TO IMPLEMENT:
#   - `test_template_fallback_chain_kn_to_en_to_hi`: verifies Kannada (`kn`) primary resolution and deterministic fallback to `en` / `hi` when a key is missing
#   - `test_health_endpoint_returns_ok`: `GET /health` returns HTTP 200 without auth
#   - `test_v1_openapi_schema_valid_and_contains_expected_paths`: validates `app.openapi()` contains `/api/v1/sites`, `/api/v1/safety/sos`, `/api/v1/assistant/chat`, `/api/v1/satellite/provenance/today`
#   - `test_compact_summary_returns_etag_and_304_on_match`: `GET /api/v1/sites/{id}/summary` returns `ETag`, `Cache-Control`, `last_updated`, and HTTP 304 when `If-None-Match` matches
# INPUTS:                FastAPI test client and `message_templates.yaml`.
# OUTPUTS:               Assertions verifying API contract, localization fallback, and caching headers.
# CONNECTS TO:           backend/app/main.py, backend/app/advisory/templates.py, backend/app/advisory/router.py.
# DATA NOTES:            All advisory responses must include `last_updated` and official-warning disclaimer.
# GOTCHAS:               Ensure `ETag` changes immediately whenever `status_cache.last_updated` changes.
# TODO:                  1) Test template fallback chain 2) Test `/health`, `/openapi.json`, and 304 `If-None-Match` behavior.
