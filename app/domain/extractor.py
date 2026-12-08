from typing import Protocol

from app.domain.invoice import Invoice


class InvoiceExtractor(Protocol):
    """Interface for extracting structured invoice data from a document."""

    def extract(self, content: bytes) -> Invoice:
        """Extract an Invoice from raw document bytes."""
        ...
