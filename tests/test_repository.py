from datetime import date
from decimal import Decimal

from app.domain.invoice import Currency, Invoice, InvoiceLine
from app.domain.repository import InvoiceRepository


def make_invoice() -> Invoice:
    return Invoice(
        vendor_name="Acme Ltd",
        invoice_number="INV-001",
        issue_date=date(2026, 1, 1),
        due_date=date(2026, 1, 31),
        currency=Currency.INR,
        lines=[
            InvoiceLine(
                description="Laptop",
                quantity=Decimal("1"),
                unit_price=Decimal("1000"),
            )
        ],
        stated_total=Decimal("1000"),
    )


def test_repository_saves_and_retrieves_invoice() -> None:
    repo = InvoiceRepository()
    invoice = make_invoice()

    repo.save("1", invoice)

    assert repo.get("1") == invoice


def test_repository_returns_none_for_missing_invoice() -> None:
    repo = InvoiceRepository()

    assert repo.get("missing") is None


def test_repository_lists_all_invoices() -> None:
    repo = InvoiceRepository()
    invoice = make_invoice()

    repo.save("1", invoice)

    assert repo.list_all() == [invoice]


def test_repository_deletes_invoice() -> None:
    repo = InvoiceRepository()
    repo.save("1", make_invoice())

    assert repo.delete("1") is True
    assert repo.get("1") is None


def test_repository_returns_false_when_deleting_missing_invoice() -> None:
    repo = InvoiceRepository()

    assert repo.delete("missing") is False
