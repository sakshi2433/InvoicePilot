import asyncio
from time import perf_counter

from app.config import settings
from app.llm.factory import create_llm
from app.llm.types import LLMRequest, Message


async def main() -> None:
    provider = settings.llm_provider.lower()

    if provider == "openai":
        model = settings.openai_model
    elif provider == "anthropic":
        model = settings.anthropic_model
    else:
        raise ValueError(f"Unsupported LLM provider: {provider}")

    llm = create_llm()
    request = LLMRequest(
        model=model,
        messages=[
            Message(role="system", content="Reply concisely."),
            Message(
                role="user",
                content="Reply with exactly: InvoicePilot live probe successful",
            ),
        ],
        max_tokens=40,
        temperature=0,
    )

    started = perf_counter()
    response = await llm.complete(request)
    latency = perf_counter() - started

    print(f"Provider: {provider}")
    print(f"Model: {response.model}")
    print(f"Latency: {latency:.3f}s")
    print(f"Input tokens: {response.usage.input_tokens}")
    print(f"Output tokens: {response.usage.output_tokens}")
    print("Live probe: successful")


if __name__ == "__main__":
    asyncio.run(main())
