from collections.abc import AsyncIterator
from typing import cast

from anthropic import AsyncAnthropic
from anthropic.types import MessageParam

from app.llm.types import LLMRequest, LLMResponse, StreamDelta, TokenUsage


class AnthropicProvider:
    def __init__(self, api_key: str) -> None:
        self.client = AsyncAnthropic(api_key=api_key)

    @staticmethod
    def _messages(request: LLMRequest) -> tuple[str, list[MessageParam]]:
        system = "\n".join(
            message.content for message in request.messages if message.role == "system"
        )
        messages = [
            cast(
                MessageParam,
                {"role": message.role, "content": message.content},
            )
            for message in request.messages
            if message.role != "system"
        ]
        return system, messages

    async def complete(self, request: LLMRequest) -> LLMResponse:
        system, messages = self._messages(request)

        response = await self.client.messages.create(
            model=request.model,
            max_tokens=request.max_tokens,
            system=system,
            messages=messages,
        )

        content = "".join(block.text for block in response.content if block.type == "text")

        return LLMResponse(
            content=content,
            model=response.model,
            usage=TokenUsage(
                input_tokens=response.usage.input_tokens,
                output_tokens=response.usage.output_tokens,
            ),
        )

    async def stream(self, request: LLMRequest) -> AsyncIterator[StreamDelta]:
        system, messages = self._messages(request)

        async with self.client.messages.stream(
            model=request.model,
            max_tokens=request.max_tokens,
            system=system,
            messages=messages,
        ) as stream:
            async for text in stream.text_stream:
                yield StreamDelta(text=text)
