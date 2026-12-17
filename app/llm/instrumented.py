from collections.abc import AsyncIterator, Mapping
from time import perf_counter

from app.domain.tracking import CostTrackingContext
from app.llm.error_mapping import map_provider_error
from app.llm.ledger import CallRecord, UsageLedger
from app.llm.protocol import LLMProvider
from app.llm.types import LLMRequest, LLMResponse, StreamDelta


class InstrumentedLLM:
    def __init__(
        self,
        provider: LLMProvider,
        ledger: UsageLedger,
        prices: Mapping[str, tuple[float, float]] | None = None,
        max_concurrency: int = 5,
    ) -> None:
        if max_concurrency < 1:
            raise ValueError("max_concurrency must be at least 1")

        import asyncio

        self.provider = provider
        self.ledger = ledger
        self.prices = prices or {}
        self._sem = asyncio.Semaphore(max_concurrency)

    def _calculate_cost(self, model: str, input_tokens: int, output_tokens: int) -> float | None:
        price = self.prices.get(model)
        if price is None:
            return None

        input_price, output_price = price
        return (input_tokens * input_price + output_tokens * output_price) / 1_000_000

    async def complete(self, request: LLMRequest) -> LLMResponse:
        started = perf_counter()

        async with self._sem:
            tracking_context = CostTrackingContext("llm.complete")

            try:
                with tracking_context as tracker:
                    response = await self.provider.complete(request)
                    cost = self._calculate_cost(
                        response.model,
                        response.usage.input_tokens,
                        response.usage.output_tokens,
                    )
                    tracker.cost = cost or 0.0

                latency = tracking_context.tracker.result
                self.ledger.add(
                    CallRecord(
                        operation="complete",
                        model=response.model,
                        latency_seconds=(
                            latency.latency_seconds if latency else perf_counter() - started
                        ),
                        input_tokens=response.usage.input_tokens,
                        output_tokens=response.usage.output_tokens,
                        cost=cost,
                        time_to_first_token=None,
                        success=True,
                    )
                )
                return response
            except Exception as error:
                self.ledger.add(
                    CallRecord(
                        operation="complete",
                        model=request.model,
                        latency_seconds=perf_counter() - started,
                        input_tokens=None,
                        output_tokens=None,
                        cost=None,
                        time_to_first_token=None,
                        success=False,
                    )
                )
                raise map_provider_error(error) from error

    async def stream(self, request: LLMRequest) -> AsyncIterator[StreamDelta]:
        started = perf_counter()
        first_token_at: float | None = None
        success = False

        async with self._sem:
            try:
                async for delta in self.provider.stream(request):
                    if first_token_at is None:
                        first_token_at = perf_counter()
                    yield delta
                success = True
            finally:
                finished = perf_counter()
                self.ledger.add(
                    CallRecord(
                        operation="stream",
                        model=request.model,
                        latency_seconds=finished - started,
                        input_tokens=None,
                        output_tokens=None,
                        cost=None,
                        time_to_first_token=(
                            first_token_at - started if first_token_at is not None else None
                        ),
                        success=success,
                    )
                )
