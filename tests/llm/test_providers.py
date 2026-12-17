from unittest.mock import AsyncMock, MagicMock, patch

import pytest

from app.llm.providers.anthropic import AnthropicProvider
from app.llm.providers.openai import OpenAIProvider
from app.llm.types import LLMRequest, Message


@pytest.fixture
def llm_request() -> LLMRequest:
    return LLMRequest(
        model="test-model",
        messages=[
            Message(role="system", content="You extract invoices."),
            Message(role="user", content="Extract this invoice."),
        ],
    )


@pytest.mark.asyncio
async def test_anthropic_complete(llm_request: LLMRequest) -> None:
    provider = AnthropicProvider("test-key")
    mock_response = MagicMock(
        model="test-model",
        content=[MagicMock(type="text", text="Invoice extracted")],
        usage=MagicMock(input_tokens=10, output_tokens=5),
    )

    with patch.object(
        provider.client.messages,
        "create",
        new_callable=AsyncMock,
        return_value=mock_response,
    ):
        result = await provider.complete(llm_request)

    assert result.content == "Invoice extracted"
    assert result.usage.input_tokens == 10
    assert result.usage.output_tokens == 5


@pytest.mark.asyncio
async def test_openai_complete(llm_request: LLMRequest) -> None:
    provider = OpenAIProvider("test-key")
    mock_response = MagicMock(
        model="test-model",
        choices=[MagicMock(message=MagicMock(content="Invoice extracted"))],
        usage=MagicMock(prompt_tokens=10, completion_tokens=5),
    )

    with patch.object(
        provider.client.chat.completions,
        "create",
        new_callable=AsyncMock,
        return_value=mock_response,
    ):
        result = await provider.complete(llm_request)

    assert result.content == "Invoice extracted"
    assert result.usage.input_tokens == 10
    assert result.usage.output_tokens == 5


def test_anthropic_removes_system_messages(llm_request: LLMRequest) -> None:
    system, messages = AnthropicProvider._messages(llm_request)

    assert system == "You extract invoices."
    assert len(messages) == 1


def test_openai_preserves_system_messages(llm_request: LLMRequest) -> None:
    messages = OpenAIProvider._messages(llm_request)

    assert len(messages) == 2
    assert messages[0]["role"] == "system"
