from datetime import date
from decimal import Decimal

import pytest
from pydantic import ValidationError

from app.domain.invoice import Currency, Invoice, InvoiceLine


def make_invoice() -> Invoice:
    return Invoice(
        vendor_name="Acme Ltd",
        invoice_number=" inv-001 ",
        issue_date=date(2026, 1, 1),
        due_date=date(2026, 1, 31),
        currency=Currency.INR,
        lines=[
            InvoiceLine(
                description="Laptop",
                quantity=Decimal("2"),
                unit_price=Decimal("1000"),
                tax_rate=Decimal("0.18"),
            )
        ],
        stated_total=Decimal("2360"),
    )


def test_invoice_validates_successfully() -> None:
    invoice = make_invoice()
    assert invoice.invoice_number == "INV-001"


def test_line_total_includes_tax() -> None:
    line = make_invoice().lines[0]
    assert line.total == Decimal("2360.00")


def test_invoice_rejects_due_date_before_issue_date() -> None:
    data = make_invoice().model_dump()
    data["due_date"] = date(2025, 12, 31)

    with pytest.raises(ValidationError):
        Invoice(**data)


def test_invoice_rejects_empty_lines() -> None:
    with pytest.raises(ValidationError):
        make_invoice().model_dump() | {"lines": []}
        Invoice(**(make_invoice().model_dump() | {"lines": []}))


def test_invoice_rejects_incorrect_total() -> None:
    data = make_invoice().model_dump()
    data["stated_total"] = Decimal("100")
    with pytest.raises(ValidationError):
        Invoice(**data)


def test_invoice_rejects_zero_quantity() -> None:
    with pytest.raises(ValidationError):
        InvoiceLine(
            description="Laptop",
            quantity=Decimal("0"),
            unit_price=Decimal("1000"),
        )


def test_invoice_rejects_negative_unit_price() -> None:
    with pytest.raises(ValidationError):
        InvoiceLine(
            description="Laptop",
            quantity=Decimal("1"),
            unit_price=Decimal("-10"),
        )


def test_invoice_rejects_blank_invoice_number() -> None:
    data = make_invoice().model_dump()
    data["invoice_number"] = "   "
    with pytest.raises(ValidationError):
        Invoice(**data)
