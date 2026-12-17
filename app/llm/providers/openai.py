from collections.abc import AsyncIterator
from typing import cast

from openai import AsyncOpenAI
from openai.types.chat import ChatCompletionChunk, ChatCompletionMessageParam

from app.llm.types import LLMRequest, LLMResponse, StreamDelta, TokenUsage


class OpenAIProvider:
    def __init__(self, api_key: str) -> None:
        self.client = AsyncOpenAI(api_key=api_key)

    @staticmethod
    def _messages(request: LLMRequest) -> list[ChatCompletionMessageParam]:
        return [
            cast(
                ChatCompletionMessageParam,
                {"role": message.role, "content": message.content},
            )
            for message in request.messages
        ]

    async def complete(self, request: LLMRequest) -> LLMResponse:
        response = await self.client.chat.completions.create(
            model=request.model,
            messages=self._messages(request),
            max_completion_tokens=request.max_tokens,
            temperature=request.temperature,
        )

        content = response.choices[0].message.content or ""
        usage = response.usage

        return LLMResponse(
            content=content,
            model=response.model,
            usage=TokenUsage(
                input_tokens=usage.prompt_tokens if usage else 0,
                output_tokens=usage.completion_tokens if usage else 0,
            ),
        )

    async def stream(self, request: LLMRequest) -> AsyncIterator[StreamDelta]:
        response = await self.client.chat.completions.create(
            model=request.model,
            messages=self._messages(request),
            max_completion_tokens=request.max_tokens,
            temperature=request.temperature,
            stream=True,
        )

        stream = cast(AsyncIterator[ChatCompletionChunk], response)

        async for chunk in stream:
            if chunk.choices:
                text = chunk.choices[0].delta.content
                if text:
                    yield StreamDelta(text=text)
