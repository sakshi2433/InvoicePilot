from collections.abc import AsyncIterator
from unittest.mock import AsyncMock, MagicMock, patch

import pytest

from app.llm.providers.anthropic import AnthropicProvider
from app.llm.providers.openai import OpenAIProvider
from app.llm.types import LLMRequest, Message, StreamDelta


@pytest.fixture
def llm_request() -> LLMRequest:
    return LLMRequest(
        model="test-model",
        messages=[Message(role="user", content="Hello")],
    )


async def fake_anthropic_stream() -> AsyncIterator[str]:
    yield "Hello"
    yield " world"


async def fake_openai_stream() -> AsyncIterator[MagicMock]:
    yield MagicMock(choices=[MagicMock(delta=MagicMock(content="Hello"))])
    yield MagicMock(choices=[MagicMock(delta=MagicMock(content=" world"))])


@pytest.mark.asyncio
async def test_anthropic_stream(llm_request: LLMRequest) -> None:
    provider = AnthropicProvider("test-key")
    mock_stream = MagicMock()
    mock_stream.text_stream = fake_anthropic_stream()

    context = MagicMock()
    context.__aenter__ = AsyncMock(return_value=mock_stream)
    context.__aexit__ = AsyncMock(return_value=None)

    with patch.object(provider.client.messages, "stream", return_value=context):
        chunks = [chunk async for chunk in provider.stream(llm_request)]

    assert chunks == [StreamDelta("Hello"), StreamDelta(" world")]


@pytest.mark.asyncio
async def test_openai_stream(llm_request: LLMRequest) -> None:
    provider = OpenAIProvider("test-key")

    with patch.object(
        provider.client.chat.completions,
        "create",
        new_callable=AsyncMock,
        return_value=fake_openai_stream(),
    ):
        chunks = [chunk async for chunk in provider.stream(llm_request)]

    assert chunks == [StreamDelta("Hello"), StreamDelta(" world")]
