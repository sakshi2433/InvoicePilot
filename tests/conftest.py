import os
import subprocess
import sys
from collections.abc import AsyncIterator, Iterator
from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import text
from sqlalchemy.ext.asyncio import (
    AsyncEngine,
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)
from sqlalchemy.pool import NullPool

from app.db.session import get_session
from app.main import create_app

ROOT = Path(__file__).resolve().parents[1]

TEST_URL = os.getenv(
    "TEST_DATABASE_URL",
    "postgresql+asyncpg://invoicepilot:invoicepilot@localhost:5432/ip_test",
)


@pytest.fixture(scope="session")
def migrated_db() -> None:
    env = {**os.environ, "DATABASE_URL": TEST_URL}
    subprocess.run(
        [sys.executable, "-m", "alembic", "upgrade", "head"],
        check=True,
        env=env,
        cwd=ROOT,
    )


@pytest.fixture
async def engine(migrated_db: None) -> AsyncIterator[AsyncEngine]:
    test_engine = create_async_engine(TEST_URL, poolclass=NullPool)

    async with test_engine.begin() as connection:
        await connection.execute(text("TRUNCATE TABLE invoices CASCADE"))

    yield test_engine

    await test_engine.dispose()


@pytest.fixture
def client(engine: AsyncEngine) -> Iterator[TestClient]:
    session_factory = async_sessionmaker(
        bind=engine,
        class_=AsyncSession,
        expire_on_commit=False,
    )

    app = create_app()

    async def override_get_session() -> AsyncIterator[AsyncSession]:
        async with session_factory() as session:
            yield session

    app.dependency_overrides[get_session] = override_get_session

    try:
        with TestClient(app) as test_client:
            yield test_client
    finally:
        app.dependency_overrides.clear()
