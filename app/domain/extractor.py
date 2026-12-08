import json
from typing import Protocol

from pydantic import ValidationError

from app.domain.invoice import Invoice


class InvoiceExtractionError(ValueError):
    """Raised when invoice data cannot be extracted or validated."""


class InvoiceExtractor(Protocol):
    """Interface for extracting structured invoice data from a document."""

    def extract(self, content: bytes) -> Invoice:
        """Extract an Invoice from raw document bytes."""
        ...


class JsonInvoiceExtractor:
    """Extract and validate an invoice from a JSON document."""

    def extract(self, content: bytes) -> Invoice:
        """Parse JSON bytes and validate the resulting invoice."""
        try:
            data = json.loads(content)
        except (json.JSONDecodeError, UnicodeDecodeError) as exc:
            raise InvoiceExtractionError("Document is not valid JSON.") from exc

        try:
            return Invoice.model_validate(data)
        except ValidationError as exc:
            raise InvoiceExtractionError("JSON document does not contain a valid invoice.") from exc
