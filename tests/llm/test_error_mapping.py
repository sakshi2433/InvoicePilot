from typing import Any

import anthropic
import httpx
import openai

from app.llm.error_mapping import map_provider_error
from app.llm.errors import (
    LLMAuthenticationError,
    LLMProviderError,
    LLMRateLimitError,
)


def make_response(status_code: int, url: str) -> Any:
    return httpx.Response(
        status_code,
        request=httpx.Request("POST", url),
    )


def make_request(url: str) -> Any:
    return httpx.Request("POST", url)


def test_openai_authentication_error() -> None:
    error = openai.AuthenticationError(
        "Unauthorized",
        response=make_response(401, "https://api.openai.com"),
        body=None,
    )
    assert isinstance(map_provider_error(error), LLMAuthenticationError)


def test_anthropic_authentication_error() -> None:
    error = anthropic.AuthenticationError(
        "Unauthorized",
        response=make_response(401, "https://api.anthropic.com"),
        body=None,
    )
    assert isinstance(map_provider_error(error), LLMAuthenticationError)


def test_openai_api_error() -> None:
    error = openai.APIError(
        "Provider failed",
        request=make_request("https://api.openai.com"),
        body=None,
    )
    assert isinstance(map_provider_error(error), LLMProviderError)


def test_anthropic_api_error() -> None:
    error = anthropic.APIError(
        "Provider failed",
        request=make_request("https://api.anthropic.com"),
        body=None,
    )
    assert isinstance(map_provider_error(error), LLMProviderError)


def test_unknown_error_is_preserved() -> None:
    error = RuntimeError("Unexpected failure")
    assert map_provider_error(error) is error


def test_rate_limit_error_mapping() -> None:
    error = openai.RateLimitError(
        "Rate limit exceeded",
        response=make_response(429, "https://api.openai.com"),
        body=None,
    )
    assert isinstance(map_provider_error(error), LLMRateLimitError)
