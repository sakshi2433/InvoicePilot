from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Response, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.repository import DuplicateInvoiceError, SQLInvoiceRepository
from app.db.session import get_session
from app.domain.invoice import Invoice

router = APIRouter(prefix="/invoices", tags=["invoices"])

SessionDep = Annotated[AsyncSession, Depends(get_session)]


@router.post(
    "",
    response_model=Invoice,
    status_code=status.HTTP_201_CREATED,
)
async def create_invoice(
    invoice: Invoice,
    session: SessionDep,
) -> Invoice:
    repository = SQLInvoiceRepository(session)

    try:
        await repository.save(invoice)
    except DuplicateInvoiceError:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Invoice already exists",
        ) from None

    return invoice


@router.get("", response_model=list[Invoice])
async def list_invoices(session: SessionDep) -> list[Invoice]:
    repository = SQLInvoiceRepository(session)
    return await repository.list_all()


@router.get("/{invoice_id}", response_model=Invoice)
async def get_invoice(
    invoice_id: str,
    session: SessionDep,
) -> Invoice:
    repository = SQLInvoiceRepository(session)
    invoice = await repository.get(invoice_id)

    if invoice is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Invoice not found",
        )

    return invoice


@router.delete(
    "/{invoice_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
async def delete_invoice(
    invoice_id: str,
    session: SessionDep,
) -> Response:
    repository = SQLInvoiceRepository(session)
    deleted = await repository.delete(invoice_id)

    if not deleted:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Invoice not found",
        )

    return Response(status_code=status.HTTP_204_NO_CONTENT)
