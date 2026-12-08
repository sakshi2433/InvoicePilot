from fastapi import APIRouter, Depends, HTTPException, Response, status

from app.api.dependencies import get_invoice_repository
from app.domain.invoice import Invoice
from app.domain.repository import InvoiceRepository

router = APIRouter(prefix="/invoices", tags=["invoices"])


@router.post(
    "",
    response_model=Invoice,
    status_code=status.HTTP_201_CREATED,
)
def create_invoice(
    invoice: Invoice,
    repository: InvoiceRepository = Depends(get_invoice_repository),  # noqa: B008
) -> Invoice:
    invoice_id = invoice.invoice_number

    if repository.get(invoice_id) is not None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Invoice already exists",
        )

    repository.save(invoice_id, invoice)
    return invoice


@router.get("", response_model=list[Invoice])
def list_invoices(
    repository: InvoiceRepository = Depends(get_invoice_repository),  # noqa: B008
) -> list[Invoice]:
    return repository.list_all()


@router.get("/{invoice_id}", response_model=Invoice)
def get_invoice(
    invoice_id: str,
    repository: InvoiceRepository = Depends(get_invoice_repository),  # noqa: B008
) -> Invoice:
    invoice = repository.get(invoice_id)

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
def delete_invoice(
    invoice_id: str,
    repository: InvoiceRepository = Depends(get_invoice_repository),  # noqa: B008
) -> Response:
    deleted = repository.delete(invoice_id)

    if not deleted:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Invoice not found",
        )

    return Response(status_code=status.HTTP_204_NO_CONTENT)
