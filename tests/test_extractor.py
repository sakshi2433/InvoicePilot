import json

import pytest

from app.domain.extractor import (
    InvoiceExtractionError,
    InvoiceExtractor,
    JsonInvoiceExtractor,
)
from tests.test_invoice import make_invoice


@pytest.fixture
def extractor() -> InvoiceExtractor:
    return JsonInvoiceExtractor()


def test_extract_valid_invoice(extractor: InvoiceExtractor) -> None:
    expected = make_invoice()
    content = expected.model_dump_json().encode("utf-8")

    result = extractor.extract(content)

    assert result == expected


def test_extract_invalid_json(extractor: InvoiceExtractor) -> None:
    with pytest.raises(
        InvoiceExtractionError,
        match="Document is not valid JSON",
    ):
        extractor.extract(b'{"vendor_name": ')


def test_extract_invalid_utf8(extractor: InvoiceExtractor) -> None:
    with pytest.raises(
        InvoiceExtractionError,
        match="Document is not valid JSON",
    ):
        extractor.extract(b"\xff\xfe\xfa")


def test_extract_invalid_invoice_data(
    extractor: InvoiceExtractor,
) -> None:
    payload = make_invoice().model_dump(mode="json")
    payload["lines"] = []
    content = json.dumps(payload).encode("utf-8")

    with pytest.raises(
        InvoiceExtractionError,
        match="does not contain a valid invoice",
    ):
        extractor.extract(content)
