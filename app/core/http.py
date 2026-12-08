import asyncio
import random
import time
from dataclasses import dataclass

import httpx

RETRYABLE_STATUS = {429, 500, 502, 503, 504}


@dataclass(frozen=True, slots=True)
class FetchResult:
    url: str
    status: int | None
    attempts: int
    elapsed_ms: float
    error: str | None = None

    @property
    def ok(self) -> bool:
        return self.status is not None and 200 <= self.status < 300


class RateLimiter:
    def __init__(self, calls_per_second: float) -> None:
        if calls_per_second <= 0:
            raise ValueError("calls_per_second must be positive")

        self._interval = 1.0 / calls_per_second
        self._lock = asyncio.Lock()
        self._last_call = 0.0

    async def acquire(self) -> None:
        async with self._lock:
            now = time.monotonic()
            wait = self._interval - (now - self._last_call)

            if wait > 0:
                await asyncio.sleep(wait)

            self._last_call = time.monotonic()


def backoff_delay(attempt: int, base: float) -> float:
    """Calculate exponential backoff with jitter."""
    delay = min(base * (2 ** (attempt - 1)), 5.0)
    return float(delay * random.uniform(0.5, 1.5))


async def fetch_one(
    client: httpx.AsyncClient,
    url: str,
    semaphore: asyncio.Semaphore,
    limiter: RateLimiter,
    timeout: float = 5.0,
    max_attempts: int = 3,
    base_delay: float = 0.5,
) -> FetchResult:
    start = time.monotonic()

    async with semaphore:
        for attempt in range(1, max_attempts + 1):
            await limiter.acquire()

            try:
                async with asyncio.timeout(timeout):
                    response = await client.get(url)

                if response.status_code in RETRYABLE_STATUS:
                    if attempt < max_attempts:
                        await asyncio.sleep(backoff_delay(attempt, base_delay))
                        continue

                return FetchResult(
                    url=url,
                    status=response.status_code,
                    attempts=attempt,
                    elapsed_ms=(time.monotonic() - start) * 1000,
                )

            except (httpx.TransportError, TimeoutError) as exc:
                if attempt == max_attempts:
                    return FetchResult(
                        url=url,
                        status=None,
                        attempts=attempt,
                        elapsed_ms=(time.monotonic() - start) * 1000,
                        error=str(exc),
                    )

                await asyncio.sleep(backoff_delay(attempt, base_delay))

    return FetchResult(
        url=url,
        status=None,
        attempts=max_attempts,
        elapsed_ms=(time.monotonic() - start) * 1000,
        error="Maximum attempts reached",
    )


async def fetch_all(
    urls: list[str],
    concurrency: int = 10,
    calls_per_second: float = 20.0,
    timeout: float = 5.0,
    max_attempts: int = 3,
    base_delay: float = 0.5,
) -> list[FetchResult]:
    if concurrency <= 0:
        raise ValueError("concurrency must be positive")

    semaphore = asyncio.Semaphore(concurrency)
    limiter = RateLimiter(calls_per_second)

    limits = httpx.Limits(
        max_connections=concurrency * 2,
        max_keepalive_connections=concurrency,
    )

    async with httpx.AsyncClient(limits=limits) as client:
        return await asyncio.gather(
            *[
                fetch_one(
                    client=client,
                    url=url,
                    semaphore=semaphore,
                    limiter=limiter,
                    timeout=timeout,
                    max_attempts=max_attempts,
                    base_delay=base_delay,
                )
                for url in urls
            ]
        )
