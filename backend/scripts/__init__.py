# FILE:                  backend/scripts/__init__.py
# PURPOSE:               Package marker for CLI operational scripts (`python -m scripts.<name>`).
# FEATURES:              Seeding, RAG indexing, Intent training, Manual ingestion, Webhook simulator, OpenAPI export
# TECH:                  Python package marker.
# CONTENTS TO IMPLEMENT:
#   - Empty package marker.
# INPUTS:                Invoked via `python -m scripts.*` from `backend/`.
# OUTPUTS:               None.
# CONNECTS TO:           backend/scripts/*.py, Makefile.
# DATA NOTES:            Run with `WORKDIR=/app` (or `backend/`) so `app.*` imports resolve cleanly.
# GOTCHAS:               None.
# TODO:                  1) Keep lightweight with no side-effect imports.
