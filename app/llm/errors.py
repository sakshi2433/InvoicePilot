class LLMError(Exception):
    """Base exception for LLM operations."""


class LLMAuthenticationError(LLMError):
    """Provider rejected the API credentials."""


class LLMRateLimitError(LLMError):
    """Provider rate limit was exceeded."""


class LLMProviderError(LLMError):
    """Provider returned an API or service error."""
