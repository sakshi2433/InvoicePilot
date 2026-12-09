from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.models import InvoiceRecord
from app.domain.invoice import Invoice


class DuplicateInvoiceError(Exception):
    """Raised when an invoice with the same number already exists."""


class SQLInvoiceRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    @staticmethod
    def _to_record(invoice: Invoice) -> InvoiceRecord:
        data = invoice.model_dump()
        data["currency"] = invoice.currency.value
        data["lines"] = [line.model_dump(mode="json") for line in invoice.lines]
        return InvoiceRecord(**data)

    @staticmethod
    def _to_invoice(record: InvoiceRecord) -> Invoice:
        return Invoice.model_validate(
            {
                "vendor_name": record.vendor_name,
                "invoice_number": record.invoice_number,
                "issue_date": record.issue_date,
                "due_date": record.due_date,
                "currency": record.currency,
                "lines": record.lines,
                "stated_total": record.stated_total,
            }
        )

    async def save(self, invoice: Invoice) -> None:
        self.session.add(self._to_record(invoice))

        try:
            await self.session.commit()
        except IntegrityError as exc:
            await self.session.rollback()
            raise DuplicateInvoiceError(invoice.invoice_number) from exc

    async def get(self, invoice_number: str) -> Invoice | None:
        record = await self.session.get(InvoiceRecord, invoice_number)
        if record is None:
            return None
        return self._to_invoice(record)

    async def list_all(self) -> list[Invoice]:
        result = await self.session.scalars(
            select(InvoiceRecord).order_by(InvoiceRecord.invoice_number)
        )
        return [self._to_invoice(record) for record in result.all()]

    async def delete(self, invoice_number: str) -> bool:
        record = await self.session.get(InvoiceRecord, invoice_number)
        if record is None:
            return False

        await self.session.delete(record)
        await self.session.commit()
        return True
