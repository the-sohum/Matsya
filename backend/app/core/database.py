# FILE:                  backend/app/core/database.py
# PURPOSE:               Async SQLAlchemy 2.0 engine, `async_sessionmaker`, declarative `Base` with UUID/TIMESTAMPTZ conventions, and FastAPI `get_db` dependency.
# FEATURES:              PostgreSQL + PostGIS + pgvector async persistence
# TECH:                  SQLAlchemy 2.0 (`create_async_engine`, `async_sessionmaker`, `AsyncAttrs`, `DeclarativeBase`), `asyncpg`, `geoalchemy2`, `pgvector`.
# CONTENTS TO IMPLEMENT:
#   - `NAMING_CONVENTION: dict[str, str]` for deterministic constraint/index names across Alembic migrations
#   - `class Base(AsyncAttrs, DeclarativeBase)` with `metadata = MetaData(naming_convention=NAMING_CONVENTION)`
#   - `engine: AsyncEngine` created from `settings.DATABASE_URL`
#   - `async_session_factory: async_sessionmaker[AsyncSession]` (`expire_on_commit=False`)
#   - `async def get_db() -> AsyncGenerator[AsyncSession, None]`
#   - `async def check_db_health() -> bool` (executes `SELECT 1`)
# INPUTS:                `Settings.DATABASE_URL` (`postgresql+asyncpg://...`).
# OUTPUTS:               Scoped async database sessions for FastAPI routes and background jobs.
# CONNECTS TO:           app/core/config.py, alembic/env.py, all domain `models.py` and `service.py` files.
# DATA NOTES:            All primary keys are UUID and all datetime columns use `DateTime(timezone=True)` (`TIMESTAMPTZ`).
# GOTCHAS:               `expire_on_commit=False` is critical in async SQLAlchemy to prevent implicit sync lazy-loading errors; background jobs must open independent sessions via `async_session_factory()`, never reusing request sessions.
# TODO:                  1) Configure `NAMING_CONVENTION` and `Base` 2) Create async engine & session factory 3) Implement `get_db` and `check_db_health`.
