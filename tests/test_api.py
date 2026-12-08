import pytest
from fastapi.testclient import TestClient

from app.main import create_app
from tests.test_invoice import make_invoice


@pytest.fixture
def client() -> TestClient:
    return TestClient(create_app())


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

    assert response.status_code == 204

    get_response = client.get("/api/v1/invoices/INV-001")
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
