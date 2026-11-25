# FILE:                  backend/tests/conftest.py
# PURPOSE:               Shared pytest fixtures providing an async PostGIS + pgvector test database session, FastAPI test client, and mocked external providers.
# FEATURES:              Test infrastructure across all domain modules
# TECH:                  `pytest`, `pytest-asyncio`, `httpx.AsyncClient` (ASGITransport), SQLAlchemy async session rollback/isolated test DB, `unittest.mock` / fake protocol adapters.
# CONTENTS TO IMPLEMENT:
#   - `async_engine` & `db_session` fixtures connected to a test PostgreSQL database with `postgis` and `vector` extensions enabled
#   - `client` fixture returning `httpx.AsyncClient` bound to `app.main:app` with overridden `get_db` dependency
#   - `mock_messaging_provider`, `mock_stt_provider`, `mock_tts_provider`, `mock_rag_llm`, `mock_osrm_router` fixtures implementing `app.core.protocols`
#   - `sample_threshold_config` fixture loading test-only synthetic thresholds (marked synthetic, never claiming official values)
# INPUTS:                Test database URL (env `TEST_DATABASE_URL` or local Docker test DB).
# OUTPUTS:               Clean per-test async DB sessions and fast deterministic HTTP/service test harnesses.
# CONNECTS TO:           backend/app/main.py, backend/app/core/database.py, backend/app/core/protocols.py, all `tests/test_*.py` files.
# DATA NOTES:            Tests requiring PostGIS spatial functions (`ST_Distance`, `ST_Intersects`) and `pgvector` operators cannot use SQLite; run against Docker Postgres.
# GOTCHAS:               Ensure `asyncio_mode = "auto"` matches `pyproject.toml` and dispose async engine connections cleanly on session teardown.
# TODO:                  1) Implement async Postgres+PostGIS+pgvector fixture with Alembic/metadata setup
#                        2) Implement FastAPI `AsyncClient` fixture 3) Add protocol-compliant mock fixtures for WhatsApp, Twilio, Bhashini, Anthropic, and OSRM.
