import asyncio
from collections.abc import AsyncIterator, Iterator
from pathlib import Path
from typing import cast

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient
from sqlalchemy.ext.asyncio import (
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)
from sqlalchemy.pool import NullPool

from app.db.base import Base
from app.db.models import InvoiceRecord  # noqa: F401
from app.db.session import get_session
from app.main import create_app
from tests.test_invoice import make_invoice


@pytest.fixture
def client(tmp_path: Path) -> Iterator[TestClient]:
    database_path = tmp_path / "test.db"
    test_engine = create_async_engine(
        f"sqlite+aiosqlite:///{database_path}",
        poolclass=NullPool,
    )
    test_session_factory = async_sessionmaker(
        bind=test_engine,
        class_=AsyncSession,
        expire_on_commit=False,
    )

    app: FastAPI = create_app()

    async def override_get_session() -> AsyncIterator[AsyncSession]:
        async with test_session_factory() as session:
            yield session

    async def create_tables() -> None:
        async with test_engine.begin() as connection:
            await connection.run_sync(Base.metadata.create_all)

    app.dependency_overrides[get_session] = override_get_session

    try:
        asyncio.run(create_tables())

        with TestClient(app) as test_client:
            yield test_client
    finally:
        app.dependency_overrides.clear()
        asyncio.run(test_engine.dispose())


def test_create_invoice(client: TestClient) -> None:
    payload = make_invoice().model_dump(mode="json")

    response = client.post("/api/v1/invoices", json=payload)

    assert response.status_code == 201
    assert response.json()["invoice_number"] == "INV-001"


def test_create_duplicate_invoice(client: TestClient) -> None:
    payload = make_invoice().model_dump(mode="json")

    first_response = client.post("/api/v1/invoices", json=payload)
    second_response = client.post("/api/v1/invoices", json=payload)

    assert first_response.status_code == 201
    assert second_response.status_code == 409
    assert second_response.json()["detail"] == "Invoice already exists"


def test_list_invoices(client: TestClient) -> None:
    payload = make_invoice().model_dump(mode="json")
    client.post("/api/v1/invoices", json=payload)

    response = client.get("/api/v1/invoices")

    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0]["invoice_number"] == "INV-001"


def test_get_invoice(client: TestClient) -> None:
    payload = make_invoice().model_dump(mode="json")
    client.post("/api/v1/invoices", json=payload)

    response = client.get("/api/v1/invoices/INV-001")

    assert response.status_code == 200
    assert response.json()["vendor_name"] == "Acme Ltd"


def test_get_missing_invoice(client: TestClient) -> None:
    response = client.get("/api/v1/invoices/UNKNOWN")

    assert response.status_code == 404
    assert response.json()["detail"] == "Invoice not found"


def test_delete_invoice(client: TestClient) -> None:
    payload = make_invoice().model_dump(mode="json")
    client.post("/api/v1/invoices", json=payload)

    response = client.delete("/api/v1/invoices/INV-001")
    get_response = client.get("/api/v1/invoices/INV-001")

    assert response.status_code == 204
    assert get_response.status_code == 404


def test_delete_missing_invoice(client: TestClient) -> None:
    response = client.delete("/api/v1/invoices/UNKNOWN")

    assert response.status_code == 404


def test_invalid_invoice_returns_validation_error(
    client: TestClient,
) -> None:
    payload = make_invoice().model_dump(mode="json")
    payload["lines"] = []

    response = client.post("/api/v1/invoices", json=payload)

    assert response.status_code == 422
    assert response.json()["error"]["code"] == "VALIDATION_ERROR"


def test_health_endpoint(client: TestClient) -> None:
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_readiness_endpoint(client: TestClient) -> None:
    response = client.get("/ready")

    assert response.status_code == 200
    assert response.json() == {"status": "ready"}


def test_readiness_returns_503_when_database_fails(
    client: TestClient,
) -> None:
    class BrokenSession:
        async def execute(self, statement: object) -> None:
            raise RuntimeError("Database connection failed")

    async def override_get_session() -> AsyncIterator[AsyncSession]:
        yield BrokenSession()  # type: ignore[misc]

    cast(FastAPI, client.app).dependency_overrides[get_session] = override_get_session

    response = client.get("/ready")

    assert response.status_code == 503
    assert response.json() == {"detail": "Database is unavailable"}
