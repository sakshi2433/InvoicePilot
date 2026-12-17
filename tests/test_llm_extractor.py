import json
from collections.abc import AsyncIterator

import pytest

from app.domain.extractor import InvoiceExtractionError
from app.domain.invoice import Invoice
from app.domain.llm_extractor import LLMInvoiceExtractor
from app.llm.types import LLMRequest, LLMResponse, StreamDelta, TokenUsage
from tests.test_invoice import make_invoice


class FakeLLM:
    def __init__(self, content: str) -> None:
        self.content = content
        self.calls = 0
        self.last_request: LLMRequest | None = None

    async def complete(self, request: LLMRequest) -> LLMResponse:
        self.calls += 1
        self.last_request = request
        return LLMResponse(
            content=self.content,
            model=request.model,
            usage=TokenUsage(input_tokens=100, output_tokens=50),
        )

    async def stream(self, request: LLMRequest) -> AsyncIterator[StreamDelta]:
        if False:
            yield StreamDelta(text="")


class FailingLLM:
    async def complete(self, request: LLMRequest) -> LLMResponse:
        raise RuntimeError("Provider unavailable")

    async def stream(self, request: LLMRequest) -> AsyncIterator[StreamDelta]:
        if False:
            yield StreamDelta(text="")


@pytest.fixture
def invoice() -> Invoice:
    return make_invoice()


@pytest.mark.asyncio
async def test_extract_valid_invoice(invoice: Invoice) -> None:
    llm = FakeLLM(invoice.model_dump_json())
    extractor = LLMInvoiceExtractor(llm, model="test-model")

    result = await extractor.extract("Example invoice text")

    assert result == invoice
    assert llm.calls == 1
    assert llm.last_request is not None
    assert llm.last_request.model == "test-model"
    assert len(llm.last_request.messages) == 2
    assert llm.last_request.messages[0].role == "system"
    assert llm.last_request.messages[1].role == "user"


@pytest.mark.asyncio
async def test_extract_invalid_json() -> None:
    extractor = LLMInvoiceExtractor(
        FakeLLM('{"vendor_name":'),
        model="test-model",
    )

    with pytest.raises(InvoiceExtractionError, match="invalid JSON"):
        await extractor.extract("Example invoice text")


@pytest.mark.asyncio
async def test_extract_invalid_invoice_data(invoice: Invoice) -> None:
    payload = invoice.model_dump(mode="json")
    payload["lines"] = []

    extractor = LLMInvoiceExtractor(
        FakeLLM(json.dumps(payload)),
        model="test-model",
    )

    with pytest.raises(InvoiceExtractionError, match="valid invoice"):
        await extractor.extract("Example invoice text")


@pytest.mark.asyncio
async def test_empty_input_does_not_call_llm() -> None:
    llm = FakeLLM("{}")
    extractor = LLMInvoiceExtractor(llm, model="test-model")

    with pytest.raises(InvoiceExtractionError, match="cannot be empty"):
        await extractor.extract("   ")

    assert llm.calls == 0


@pytest.mark.asyncio
async def test_provider_failure_is_wrapped() -> None:
    extractor = LLMInvoiceExtractor(
        FailingLLM(),
        model="test-model",
    )

    with pytest.raises(InvoiceExtractionError, match="LLM invoice extraction failed"):
        await extractor.extract("Example invoice text")
