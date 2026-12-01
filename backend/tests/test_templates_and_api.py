"""Integration tests for database extensions, user endpoints, and admin auth."""

import pytest
from httpx import AsyncClient
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession


@pytest.mark.asyncio
async def test_postgres_extensions_enabled(db_session: AsyncSession) -> None:
    """Verify PostGIS and pgvector extensions are installed in the test DB."""
    result = await db_session.execute(
        text("SELECT extname FROM pg_extension WHERE extname IN ('postgis', 'vector');")
    )
    extensions = {row[0] for row in result.fetchall()}
    assert "postgis" in extensions
    assert "vector" in extensions


@pytest.mark.asyncio
async def test_users_tables_exist(db_session: AsyncSession) -> None:
    """Verify initial Alembic schema tables exist and are queryable."""
    result = await db_session.execute(text("SELECT count(*) FROM users;"))
    assert result.scalar_one() == 0


@pytest.mark.asyncio
async def test_admin_endpoint_requires_api_key(
    async_client: AsyncClient, admin_api_key: str
) -> None:
    """Verify admin routes reject missing keys once mounted."""
    resp = await async_client.post("/api/v1/admin/seed")
    if resp.status_code == 404:
        pytest.skip("Admin router not mounted yet (Checkpoint 3)")
    assert resp.status_code in (401, 403)

    ok_resp = await async_client.post(
        "/api/v1/admin/seed",
        headers={"X-Admin-API-Key": admin_api_key},
    )
    assert ok_resp.status_code == 200