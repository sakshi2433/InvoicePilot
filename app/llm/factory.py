from app.config import settings
from app.llm.instrumented import InstrumentedLLM
from app.llm.ledger import UsageLedger
from app.llm.pricing import MODEL_PRICES
from app.llm.protocol import LLMProvider
from app.llm.providers.anthropic import AnthropicProvider
from app.llm.providers.openai import OpenAIProvider


def create_llm() -> InstrumentedLLM:
    provider_name = settings.llm_provider.lower()
    provider: LLMProvider

    if provider_name == "openai":
        if not settings.openai_api_key:
            raise ValueError("OPENAI_API_KEY is required")
        provider = OpenAIProvider(settings.openai_api_key)

    elif provider_name == "anthropic":
        if not settings.anthropic_api_key:
            raise ValueError("ANTHROPIC_API_KEY is required")
        provider = AnthropicProvider(settings.anthropic_api_key)

    else:
        raise ValueError(f"Unsupported LLM provider: {provider_name}")

    return InstrumentedLLM(
        provider=provider,
        ledger=UsageLedger(),
        prices=MODEL_PRICES,
        max_concurrency=settings.llm_max_concurrency,
    )
