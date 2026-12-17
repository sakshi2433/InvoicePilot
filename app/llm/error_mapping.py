import anthropic
import openai

from app.llm.errors import (
    LLMAuthenticationError,
    LLMProviderError,
    LLMRateLimitError,
)


def map_provider_error(error: Exception) -> Exception:
    if isinstance(error, anthropic.AuthenticationError | openai.AuthenticationError):
        return LLMAuthenticationError("LLM provider authentication failed")

    if isinstance(error, anthropic.RateLimitError | openai.RateLimitError):
        return LLMRateLimitError("LLM provider rate limit exceeded")

    if isinstance(error, anthropic.APIError | openai.APIError):
        return LLMProviderError("LLM provider request failed")

    return error
