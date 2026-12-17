from collections.abc import AsyncIterator
from typing import Protocol

from app.llm.types import LLMRequest, LLMResponse, StreamDelta


class LLMProvider(Protocol):
    async def complete(self, request: LLMRequest) -> LLMResponse: ...

    def stream(self, request: LLMRequest) -> AsyncIterator[StreamDelta]: ...
