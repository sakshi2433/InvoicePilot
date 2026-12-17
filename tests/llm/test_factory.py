import pytest

from app.config import settings
from app.llm.factory import create_llm
from app.llm.instrumented import InstrumentedLLM
from app.llm.providers.anthropic import AnthropicProvider
from app.llm.providers.openai import OpenAIProvider


def test_create_openai_provider(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(settings, "llm_provider", "openai")
    monkeypatch.setattr(settings, "openai_api_key", "test-key")

    llm = create_llm()

    assert isinstance(llm, InstrumentedLLM)
    assert isinstance(llm.provider, OpenAIProvider)


def test_create_anthropic_provider(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(settings, "llm_provider", "anthropic")
    monkeypatch.setattr(settings, "anthropic_api_key", "test-key")

    llm = create_llm()

    assert isinstance(llm, InstrumentedLLM)
    assert isinstance(llm.provider, AnthropicProvider)


def test_openai_missing_key(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(settings, "llm_provider", "openai")
    monkeypatch.setattr(settings, "openai_api_key", None)

    with pytest.raises(ValueError, match="OPENAI_API_KEY"):
        create_llm()


def test_anthropic_missing_key(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(settings, "llm_provider", "anthropic")
    monkeypatch.setattr(settings, "anthropic_api_key", None)

    with pytest.raises(ValueError, match="ANTHROPIC_API_KEY"):
        create_llm()


def test_unsupported_provider(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(settings, "llm_provider", "unsupported")

    with pytest.raises(ValueError, match="Unsupported LLM provider"):
        create_llm()
