"""Pytest fixtures for the Fisherman backend.

Provides native async SQLAlchemy engine/session fixtures (using
``pytest-asyncio`` without ``asyncio.run`` inside async fixtures), a FastAPI
test app mounting currently implemented routers, an ``httpx.AsyncClient``
using ``ASGITransport``, and ``admin_api_key``.
"""

from collections.abc import AsyncGenerator

import httpx
import pytest
import pytest_asyncio
from fastapi import FastAPI
from sqlalchemy import Connection, MetaData, NullPool, inspect, text
from sqlalchemy.exc import NoReferencedTableError
from sqlalchemy.ext.asyncio import (
    AsyncEngine,
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)

import app.users.models  # noqa: F401
import app.whatsapp.models  # noqa: F401
from app.core.config import get_settings
from app.core.database import Base, get_db
from app.users.router import router as users_router


def _create_available_tables(sync_conn: Connection) -> None:
    """Create all tables in ``Base.metadata`` when FK targets exist.

    If ``advisory.models`` (which defines ``landing_sites``) is not merged yet,
    ``users.home_site_id`` causes ``NoReferencedTableError``. In that case,
    create all currently defined tables omitting unresolved external FKs.
    """
    try:
        Base.metadata.create_all(sync_conn)
    except NoReferencedTableError:
        if inspect(sync_conn).has_table("users"):
            return
        temp_meta = MetaData()
        known_tables = set(Base.metadata.tables)
        for table in Base.metadata.tables.values():
            copied = table.to_metadata(temp_meta)
            for fk in list(copied.foreign_key_constraints):
                if fk.elements[0].target_fullname.split(".")[0] not in known_tables:
                    copied.constraints.discard(fk)
                    for el in fk.elements:
                        copied.foreign_keys.discard(el)
                        el.parent.foreign_keys.discard(el)
        temp_meta.create_all(sync_conn)


@pytest_asyncio.fixture(scope="session", loop_scope="session")
async def async_engine() -> AsyncGenerator[AsyncEngine, None]:
    """Session-scoped async SQLAlchemy engine ensuring extensions and tables exist."""
    settings = get_settings()
    engine = create_async_engine(
        settings.DATABASE_URL,
        echo=False,
        poolclass=NullPool,
    )
    async with engine.begin() as conn:
        await conn.execute(text("CREATE EXTENSION IF NOT EXISTS postgis;"))
        await conn.execute(text("CREATE EXTENSION IF NOT EXISTS vector;"))
        await conn.run_sync(_create_available_tables)
    try:
        yield engine
    finally:
        await engine.dispose()


@pytest_asyncio.fixture
async def db_session(async_engine: AsyncEngine) -> AsyncGenerator[AsyncSession, None]:
    """Function-scoped AsyncSession wrapped in a rolled-back outer transaction."""
    async with async_engine.connect() as conn:
        trans = await conn.begin()
        session_factory = async_sessionmaker(
            bind=conn,
            class_=AsyncSession,
            expire_on_commit=False,
            join_transaction_mode="create_savepoint",
        )
        async with session_factory() as session:
            try:
                yield session
            finally:
                await session.close()
                await trans.rollback()


@pytest.fixture
def app(db_session: AsyncSession) -> FastAPI:
    """FastAPI application mounting available routers with overridden DB dependency."""
    application = FastAPI()
    application.include_router(users_router)
    try:
        from app.admin.router import router as admin_router

        application.include_router(admin_router)
    except ImportError:
        pass

    async def _override_get_db() -> AsyncGenerator[AsyncSession, None]:
        yield db_session

    application.dependency_overrides[get_db] = _override_get_db
    return application


@pytest_asyncio.fixture
async def async_client(app: FastAPI) -> AsyncGenerator[httpx.AsyncClient, None]:
    """Async HTTP client backed by ASGITransport for in-process app testing."""
    transport = httpx.ASGITransport(app=app)
    async with httpx.AsyncClient(transport=transport, base_url="http://testserver") as client:
        yield client


@pytest.fixture
def admin_api_key() -> str:
    """Return the configured admin API key from application settings."""
    return get_settings().ADMIN_API_KEY
