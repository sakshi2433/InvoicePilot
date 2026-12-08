from typing import cast

from fastapi import Request

from app.domain.repository import InvoiceRepository


def get_invoice_repository(request: Request) -> InvoiceRepository:
    return cast(InvoiceRepository, request.app.state.invoice_repository)
