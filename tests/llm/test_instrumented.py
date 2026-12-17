from collections.abc import AsyncIterator

import pytest

from app.llm.errors import LLMRateLimitError
from app.llm.instrumented import InstrumentedLLM
from app.llm.ledger import UsageLedger
from app.llm.types import LLMRequest, LLMResponse, Message, StreamDelta, TokenUsage


class FakeLLM:
    def __init__(self) -> None:
        self.calls = 0

    async def complete(self, llm_request: LLMRequest) -> LLMResponse:
        self.calls += 1
        return LLMResponse(
            content="Invoice extracted",
            model=llm_request.model,
            usage=TokenUsage(input_tokens=100, output_tokens=50),
        )

    async def stream(self, llm_request: LLMRequest) -> AsyncIterator[StreamDelta]:
        yield StreamDelta(text="Hello")
        yield StreamDelta(text=" world")


class FailingLLM:
    async def complete(self, llm_request: LLMRequest) -> LLMResponse:
        raise RuntimeError("provider failed")

    async def stream(self, llm_request: LLMRequest) -> AsyncIterator[StreamDelta]:
        raise RuntimeError("provider failed")
        yield


@pytest.fixture
def llm_request() -> LLMRequest:
    return LLMRequest(
        model="test-model",
        messages=[Message(role="user", content="Extract this invoice")],
    )


@pytest.mark.asyncio
async def test_complete_records_usage(llm_request: LLMRequest) -> None:
    ledger = UsageLedger()
    llm = InstrumentedLLM(
        FakeLLM(),
        ledger,
        prices={"test-model": (1.0, 2.0)},
    )

    response = await llm.complete(llm_request)

    assert response.content == "Invoice extracted"
    assert ledger.total_input_tokens == 100
    assert ledger.total_output_tokens == 50
    assert ledger.total_cost == pytest.approx(0.0002)
    assert ledger.records[0].success


@pytest.mark.asyncio
async def test_complete_without_price_records_unknown_cost(
    llm_request: LLMRequest,
) -> None:
    ledger = UsageLedger()
    llm = InstrumentedLLM(FakeLLM(), ledger)

    await llm.complete(llm_request)

    assert ledger.records[0].cost is None


@pytest.mark.asyncio
async def test_stream_records_time_to_first_token(llm_request: LLMRequest) -> None:
    ledger = UsageLedger()
    llm = InstrumentedLLM(FakeLLM(), ledger)

    chunks = [chunk async for chunk in llm.stream(llm_request)]

    assert "".join(chunk.text for chunk in chunks) == "Hello world"
    assert ledger.records[0].time_to_first_token is not None
    assert ledger.records[0].success


@pytest.mark.asyncio
async def test_stream_failure_is_recorded(llm_request: LLMRequest) -> None:
    ledger = UsageLedger()
    llm = InstrumentedLLM(FailingLLM(), ledger)

    with pytest.raises(RuntimeError):
        async for _ in llm.stream(llm_request):
            pass

    assert not ledger.records[0].success


@pytest.mark.asyncio
async def test_complete_failure_is_recorded(llm_request: LLMRequest) -> None:
    ledger = UsageLedger()
    llm = InstrumentedLLM(FailingLLM(), ledger)

    with pytest.raises(RuntimeError):
        await llm.complete(llm_request)

    assert not ledger.records[0].success


def test_invalid_concurrency_is_rejected() -> None:
    with pytest.raises(ValueError):
        InstrumentedLLM(FakeLLM(), UsageLedger(), max_concurrency=0)


def test_rate_limit_error_mapping() -> None:
    import openai

    from app.llm.error_mapping import map_provider_error

    error = openai.RateLimitError(
        "Rate limit exceeded",
        response=__import__("httpx").Response(
            429, request=__import__("httpx").Request("POST", "https://api.openai.com")
        ),
        body=None,
    )

    mapped = map_provider_error(error)

    assert isinstance(mapped, LLMRateLimitError)
