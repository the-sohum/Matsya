# FILE:                  backend/app/admin/__init__.py
# PURPOSE:               Public exports for `X-Admin-API-Key` protected operational and maintenance routes.
# FEATURES:              Admin operations, Helpline management (F17), RAG indexing (F6), Manual ingestion/seeding
# TECH:                  Python package exports.
# CONTENTS TO IMPLEMENT:
#   - Re-export `router`
#   - `__all__` list
# INPUTS:                `app/admin/router.py`.
# OUTPUTS:               Router mounted by `app/main.py`.
# CONNECTS TO:           app/admin/router.py, app/main.py.
# DATA NOTES:            Admin routes are protected strictly by `X-Admin-API-Key`, never public or JWT-accessible to normal fishermen.
# GOTCHAS:               Verify constant-time API key comparison on every route via `require_admin_api_key`.
# TODO:                  1) Export `router`.
