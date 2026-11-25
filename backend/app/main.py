# FILE:                  backend/app/main.py
# PURPOSE:               FastAPI application factory, lifespan manager (DB + single-instance APScheduler), CORS configuration, root `/health`, and route mounting.
# FEATURES:              Versioned `/api/v1` Web API, WhatsApp Cloud API webhook, Admin routes, Health check
# TECH:                  FastAPI, Uvicorn, Lifespan context manager, `CORSMiddleware`, `APScheduler`.
# CONTENTS TO IMPLEMENT:
#   - `lifespan(app: FastAPI)` async context manager:
#     * Initializes async DB engine & loads config/templates
#     * Starts single-instance APScheduler (`jobs/scheduler.py`) and shuts it down cleanly on exit
#   - `create_app() -> FastAPI`:
#     * Configures OpenAPI metadata (`title`, `version`, `servers`)
#     * Registers `CORSMiddleware` using `settings.CORS_ORIGINS`
#     * Registers exception handlers from `core/exceptions.py`
#     * Mounts root `GET /health` endpoint (DB ping + scheduler status)
#     * Mounts `/api/v1` routers: `users.router`, `advisory.router`, `alerts.router`, `satellite.router`, `safety.router`, `voice_rag.router`
#     * Mounts `/webhooks/whatsapp` router (`whatsapp/webhook.py`)
#     * Mounts `/admin` router (`admin/router.py`)
#   - `app = create_app()`
# INPUTS:                `Settings` from `app.core.config`.
# OUTPUTS:               ASGI FastAPI application served by single-worker Uvicorn.
# CONNECTS TO:           app/core/*, all domain `router.py` modules, app/whatsapp/webhook.py, app/admin/router.py, app/jobs/scheduler.py.
# DATA NOTES:            `CORS_ORIGINS` must be read strictly from environment config (never hardcode wildcard `*` in production).
# GOTCHAS:               Only run with 1 Uvicorn worker because `lifespan` starts in-process APScheduler; multiple workers would duplicate alerts.
# TODO:                  1) Implement `lifespan` starting/stopping DB engine and scheduler 2) Implement `create_app()` with CORS, exception handlers, `/health`, and all routers.
