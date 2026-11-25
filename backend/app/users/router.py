# FILE:                  backend/app/users/router.py
# PURPOSE:               FastAPI `/api/v1/auth/*` and `/api/v1/users/*` router for WhatsApp web login, JWT refresh/logout, profile management, and emergency contacts CRUD.
# FEATURES:              Emergency contacts (F18), Account changes (F25), Website login via WhatsApp (F26)
# TECH:                  FastAPI `APIRouter(prefix="/api/v1")`, JWT `get_current_user`, CORS via `CORS_ORIGINS`.
# CONTENTS TO IMPLEMENT:
#   - `POST /api/v1/auth/whatsapp/start` -> `WebLoginStartOut` (public)
#   - `GET /api/v1/auth/whatsapp/status/{login_id}` -> `WebLoginStatusOut` (public polling)
#   - `POST /api/v1/auth/refresh` -> `TokenPairOut` (valid refresh token)
#   - `POST /api/v1/auth/logout` -> `204 No Content` (Auth: JWT)
#   - `GET /api/v1/users/me` -> `UserProfileOut` (Auth: JWT)
#   - `PATCH /api/v1/users/me` -> `UserProfileOut` (Auth: JWT)
#   - `GET /api/v1/users/me/contacts` -> `list[EmergencyContactOut]` (Auth: JWT)
#   - `POST /api/v1/users/me/contacts` -> `EmergencyContactOut` (Auth: JWT, triggers opt-in message)
#   - `DELETE /api/v1/users/me/contacts/{contact_id}` -> `204 No Content` (Auth: JWT)
# INPUTS:                HTTP requests, JWT bearer tokens, login polling IDs, contact CRUD payloads.
# OUTPUTS:               JSON auth tokens, user profiles, and emergency contact lists.
# CONNECTS TO:           app/users/service.py, app/users/schemas.py, app/core/dependencies.py, app/main.py.
# DATA NOTES:            Phone number changes are security-sensitive and handled through the WhatsApp two-sided flow (F25).
# GOTCHAS:               Rate-limit `/auth/whatsapp/start` and `/auth/whatsapp/status/{login_id}` polling to prevent code brute-forcing.
# TODO:                  1) Register all 9 `/api/v1/auth/*` and `/api/v1/users/*` endpoints.
