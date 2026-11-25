# FILE:                  backend/app/alerts/router.py
# PURPOSE:               FastAPI `/api/v1` router for managing user alert subscriptions and reading alert delivery history.
# FEATURES:              Automatic daily messages (F3), Urgent alerts (F4)
# TECH:                  FastAPI `APIRouter(prefix="/api/v1")`, JWT `get_current_user` dependency, CORS via `CORS_ORIGINS`.
# CONTENTS TO IMPLEMENT:
#   - `GET /api/v1/subscriptions` -> `list[SubscriptionOut]` (Auth: JWT)
#   - `POST /api/v1/subscriptions` -> `SubscriptionOut` (Auth: JWT)
#   - `PATCH /api/v1/subscriptions/{subscription_id}` -> `SubscriptionOut` (Auth: JWT, ownership check)
#   - `DELETE /api/v1/subscriptions/{subscription_id}` -> `204 No Content` (Auth: JWT, soft deactivate)
#   - `GET /api/v1/alerts/history` -> `list[AlertLogOut]` (Auth: JWT)
# INPUTS:                Authenticated user JWT and subscription payloads.
# OUTPUTS:               JSON subscription objects and paginated alert logs.
# CONNECTS TO:           app/alerts/service.py, app/alerts/schemas.py, app/core/dependencies.py, app/main.py.
# DATA NOTES:            All schedule times are interpreted as `Asia/Kolkata` local times.
# GOTCHAS:               Verify `subscription.user_id == current_user.id` on PATCH/DELETE to prevent IDOR.
# TODO:                  1) Implement authenticated subscription CRUD routes and alert history route.
