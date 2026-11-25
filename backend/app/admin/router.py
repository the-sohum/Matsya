# FILE:                  backend/app/admin/router.py
# PURPOSE:               FastAPI `/admin/*` router protected by `X-Admin-API-Key` for manual ingestion triggers, daily alerts, RAG indexing, helpline CRUD, and DB seeding.
# FEATURES:              Admin operational controls, RAG indexing (F6), Helplines CRUD (F17), Seed & ingestion triggers
# TECH:                  FastAPI `APIRouter(prefix="/admin", dependencies=[Depends(require_admin_api_key)])`, CORS via `CORS_ORIGINS`.
# CONTENTS TO IMPLEMENT:
#   - `POST /admin/ingestion/run` -> triggers forecast, cyclone, or satellite EO ingestion cycle manually
#   - `POST /admin/alerts/daily/dispatch` -> manually triggers `dispatch_daily_due_alerts` for testing/ops
#   - `POST /admin/rag/documents` -> indexes an official document into `rag_documents` + `rag_chunks` via `GroundedRagService`
#   - `GET /admin/helplines`, `POST /admin/helplines`, `PUT /admin/helplines/{helpline_id}`, `DELETE /admin/helplines/{helpline_id}` -> CRUD on official `helplines` (F17)
#   - `POST /admin/seed` -> runs idempotent YAML database seeding (`landing_sites`, `safe_locations`, `helplines`, `restricted_zones`)
# INPUTS:                `X-Admin-API-Key` header and JSON admin payloads.
# OUTPUTS:               Structured JSON operational summaries (`inserted_count`, `updated_count`, `status`).
# CONNECTS TO:           app/core/dependencies.py, app/jobs/*.py, app/voice_rag/rag.py, app/safety/helplines.py, scripts/seed_db.py, app/main.py.
# DATA NOTES:            Do not include admin endpoints in public client SDKs unless tagged `admin`.
# GOTCHAS:               Long-running ingestion or RAG indexing should either run asynchronously or return a clear job status so HTTP requests do not time out.
# TODO:                  1) Wire `require_admin_api_key` router dependency 2) Implement ingestion, daily alert, RAG indexing, helpline CRUD, and seed routes.
