# FILE:                  backend/alembic/env.py
# PURPOSE:               Async Alembic migration environment loading database URL from `Settings` and importing all vertical-slice ORM models.
# FEATURES:              Database migration runner for all 31 domain tables
# TECH:                  Alembic async environment (`async_engine_from_config`), SQLAlchemy 2.0 `Base.metadata`, GeoAlchemy2 & pgvector reflection hooks.
# CONTENTS TO IMPLEMENT:
#   - Import `Base` from `app.core.database` and `Settings` from `app.core.config`
#   - Import all model modules so `Base.metadata` discovers every table:
#     `app.users.models`, `app.advisory.models`, `app.alerts.models`, `app.satellite.models`,
#     `app.safety.models`, `app.whatsapp.models`, `app.voice_rag.models`
#   - `include_object(...)`: exclude PostGIS internal tables (`spatial_ref_sys`, tiger/topology tables) from autogenerate diffs
#   - `run_migrations_offline()` and `run_migrations_online()` using `asyncio.run(...)`
# INPUTS:                `DATABASE_URL` environment variable via `app.core.config.Settings`.
# OUTPUTS:               Applies or generates Alembic schema revisions against PostgreSQL.
# CONNECTS TO:           backend/alembic.ini, backend/app/core/database.py, all `*/models.py` modules.
# DATA NOTES:            `alembic` needs `GeoAlchemy2` and `pgvector.sqlalchemy` registered so autogenerate recognizes `Geometry` and `Vector` columns.
# GOTCHAS:               If `spatial_ref_sys` is not filtered in `include_object`, `alembic revision --autogenerate` will try to drop PostGIS system tables.
# TODO:                  1) Configure `target_metadata = Base.metadata` 2) Import all 7 domain `models.py` modules
#                        3) Add PostGIS system-table filter in `include_object` 4) Implement async `run_migrations_online()`.
