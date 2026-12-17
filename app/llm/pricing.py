"""Standard LLM API pricing in USD per one million tokens.

Verify provider pricing before production use. Cached tokens and
special processing tiers may have different rates.
"""

MODEL_PRICES: dict[str, tuple[float, float]] = {
    # (input USD / 1M tokens, output USD / 1M tokens)
    "gpt-6.2-sol": (2.0, 10.0),
    "claude-sonnet-5": (2.0, 10.0),
}
