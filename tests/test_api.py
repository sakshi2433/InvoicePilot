from collections.abc import AsyncIterator
from typing import cast

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_session
from tests.factories import invoice_payload

pytestmark = pytest.mark.integration


def test_create_invoice(client: TestClient) -> None:
    payload = invoice_payload()

    response = client.post("/api/v1/invoices", json=payload)

    assert response.status_code == 201
    assert response.json()["invoice_number"] == "INV-001"


def test_create_duplicate_invoice(client: TestClient) -> None:
    payload = invoice_payload()

    first_response = client.post("/api/v1/invoices", json=payload)
    second_response = client.post("/api/v1/invoices", json=payload)

    assert first_response.status_code == 201
    assert second_response.status_code == 409
    assert second_response.json()["detail"] == "Invoice already exists"


def test_list_invoices(client: TestClient) -> None:
    payload = invoice_payload()
    client.post("/api/v1/invoices", json=payload)

    response = client.get("/api/v1/invoices")

    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0]["invoice_number"] == "INV-001"


def test_get_invoice(client: TestClient) -> None:
    payload = invoice_payload()
    client.post("/api/v1/invoices", json=payload)

    response = client.get("/api/v1/invoices/INV-001")

    assert response.status_code == 200
    assert response.json()["vendor_name"] == "Acme Ltd"


def test_get_missing_invoice(client: TestClient) -> None:
    response = client.get("/api/v1/invoices/UNKNOWN")

    assert response.status_code == 404
    assert response.json()["detail"] == "Invoice not found"


def test_delete_invoice(client: TestClient) -> None:
    payload = invoice_payload()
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
    payload = invoice_payload()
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
