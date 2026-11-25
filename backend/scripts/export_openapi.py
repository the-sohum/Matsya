# FILE:                  backend/scripts/export_openapi.py
# PURPOSE:               Exports the live FastAPI OpenAPI 3.1 schema to `backend/openapi.yaml` for the future mobile-first web app team.
# FEATURES:              OpenAPI contract export (`make openapi`), Web App integration (F1-F21, F26)
# TECH:                  `PyYAML`, FastAPI `app.openapi()`.
# CONTENTS TO IMPLEMENT:
#   - `export_schema(output_path: Path) -> None`
#     (imports `create_app` without starting scheduler/DB connections, calls `app.openapi()`, dumps formatted YAML to `backend/openapi.yaml`)
#   - `main()` CLI entrypoint (`python -m scripts.export_openapi`)
# INPUTS:                FastAPI app routes and Pydantic schemas (`app/main.py`).
# OUTPUTS:               Updated `backend/openapi.yaml`.
# CONNECTS TO:           app/main.py, backend/openapi.yaml, Makefile (`openapi` target), frontend/README.md.
# DATA NOTES:            Do NOT run FastAPI lifespan DB/scheduler startup during schema export so `export_openapi.py` works offline in CI.
# GOTCHAS:               Ensure `create_app()` does not require a live PostgreSQL connection just to construct routes and call `app.openapi()`.
# TODO:                  1) Call `create_app().openapi()` 2) Serialize cleanly to `backend/openapi.yaml`.
