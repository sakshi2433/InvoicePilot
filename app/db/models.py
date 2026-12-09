from datetime import date
from decimal import Decimal
from typing import Any

from sqlalchemy import JSON, Date, Numeric, String
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base


class InvoiceRecord(Base):
    """Database representation of an invoice."""

    __tablename__ = "invoices"

    invoice_number: Mapped[str] = mapped_column(String(100), primary_key=True)
    vendor_name: Mapped[str] = mapped_column(String(255), nullable=False)
    issue_date: Mapped[date] = mapped_column(Date, nullable=False)
    due_date: Mapped[date] = mapped_column(Date, nullable=False)
    currency: Mapped[str] = mapped_column(String(3), nullable=False)
    lines: Mapped[list[dict[str, Any]]] = mapped_column(JSON, nullable=False)
    stated_total: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False)
