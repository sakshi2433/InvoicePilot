from typing import Any


def invoice_payload(
    invoice_number: str = "INV-001",
    vendor_name: str = "Acme Ltd",
) -> dict[str, Any]:
    return {
        "vendor_name": vendor_name,
        "invoice_number": invoice_number,
        "issue_date": "2026-01-01",
        "due_date": "2026-01-31",
        "currency": "INR",
        "lines": [
            {
                "description": "Laptop",
                "quantity": "2",
                "unit_price": "1000",
                "tax_rate": "0.18",
            }
        ],
        "stated_total": "2360",
    }
