# FILE:                  backend/app/core/dependencies.py
# PURPOSE:               Reusable FastAPI request dependencies for JWT user authentication, admin key checks, and low-bandwidth ETag/Cache-Control helpers.
# FEATURES:              Low-bandwidth caching (F7), Web JWT auth (F26), Admin auth
# TECH:                  FastAPI `Depends`, `HTTPBearer`, `APIKeyHeader`, `Request`, `Response`, `hashlib`.
# CONTENTS TO IMPLEMENT:
#   - `async def get_current_user(credentials, db) -> User` (raises 401 on invalid/expired JWT or inactive user)
#   - `async def get_optional_user(credentials, db) -> User | None`
#   - `async def require_admin_api_key(x_admin_api_key: str = Security(...)) -> None` (raises 403 if invalid)
#   - `def compute_etag(payload_bytes: bytes) -> str`
#   - `def check_etag_not_modified(request: Request, response: Response, etag: str, max_age_s: int) -> bool` (sets `ETag` and `Cache-Control` headers)
# INPUTS:                HTTP `Authorization: Bearer ...`, `X-Admin-API-Key`, `If-None-Match` headers, and async DB session.
# OUTPUTS:               Authenticated `User` ORM instance or HTTP 304/401/403 short-circuit.
# CONNECTS TO:           app/core/security.py, app/core/database.py, app/users/models.py, all domain `router.py` files.
# DATA NOTES:            Keep `ETag` quoted per RFC 7232 (`"..."`) so mobile browsers and CDNs match `If-None-Match` reliably.
# GOTCHAS:               In low-bandwidth routes (`F7`), ensure `ETag` reflects both `status_cache.last_updated` and user `lang` query param.
# TODO:                  1) Implement `get_current_user` and `get_optional_user` 2) Implement `require_admin_api_key` 3) Implement `compute_etag` and `Cache-Control` helper.
