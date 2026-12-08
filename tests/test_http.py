import asyncio

import httpx
import pytest
import respx

from app.core.http import RateLimiter, fetch_all

BASE_URL = "https://example.com"


@pytest.mark.asyncio
@respx.mock
async def test_success_on_first_attempt() -> None:
    respx.get(f"{BASE_URL}/success").mock(return_value=httpx.Response(200))

    results = await fetch_all([f"{BASE_URL}/success"], base_delay=0)

    assert results[0].ok
    assert results[0].status == 200
    assert results[0].attempts == 1


@pytest.mark.asyncio
@respx.mock
async def test_retries_503_then_succeeds() -> None:
    route = respx.get(f"{BASE_URL}/retry").mock(
        side_effect=[
            httpx.Response(503),
            httpx.Response(503),
            httpx.Response(200),
        ]
    )

    results = await fetch_all([f"{BASE_URL}/retry"], base_delay=0)

    assert results[0].ok
    assert results[0].attempts == 3
    assert route.call_count == 3


@pytest.mark.asyncio
@respx.mock
async def test_exhausts_retries_on_503() -> None:
    route = respx.get(f"{BASE_URL}/exhaust").mock(return_value=httpx.Response(503))

    results = await fetch_all([f"{BASE_URL}/exhaust"], base_delay=0)

    assert results[0].status == 503
    assert results[0].attempts == 3
    assert route.call_count == 3


@pytest.mark.asyncio
@respx.mock
async def test_does_not_retry_404() -> None:
    route = respx.get(f"{BASE_URL}/missing").mock(return_value=httpx.Response(404))

    results = await fetch_all([f"{BASE_URL}/missing"])

    assert results[0].status == 404
    assert results[0].attempts == 1
    assert route.call_count == 1


@pytest.mark.asyncio
@respx.mock
async def test_retries_transport_error() -> None:
    route = respx.get(f"{BASE_URL}/connection").mock(
        side_effect=[
            httpx.ConnectError("Connection failed"),
            httpx.Response(200),
        ]
    )

    results = await fetch_all([f"{BASE_URL}/connection"], base_delay=0)

    assert results[0].ok
    assert results[0].attempts == 2
    assert route.call_count == 2


@pytest.mark.asyncio
@respx.mock
async def test_per_attempt_timeout() -> None:
    async def slow_response(request: httpx.Request) -> httpx.Response:
        await asyncio.sleep(0.1)
        return httpx.Response(200)

    respx.get(f"{BASE_URL}/slow").mock(side_effect=slow_response)

    results = await fetch_all(
        [f"{BASE_URL}/slow"],
        timeout=0.05,
        max_attempts=1,
        base_delay=0,
    )

    assert not results[0].ok
    assert results[0].error is not None
    assert results[0].attempts == 1


@pytest.mark.asyncio
@respx.mock
async def test_concurrency_limit() -> None:
    in_flight = 0
    maximum = 0

    async def response(request: httpx.Request) -> httpx.Response:
        nonlocal in_flight, maximum
        in_flight += 1
        maximum = max(maximum, in_flight)

        try:
            await asyncio.sleep(0.02)
            return httpx.Response(200)
        finally:
            in_flight -= 1

    respx.get(url__regex=r"https://example\.com/item/\d+").mock(side_effect=response)

    urls = [f"{BASE_URL}/item/{n}" for n in range(10)]

    results = await fetch_all(
        urls,
        concurrency=3,
        calls_per_second=1000,
    )

    assert all(result.ok for result in results)
    assert maximum <= 3


@pytest.mark.asyncio
@respx.mock
async def test_results_preserve_input_order() -> None:
    async def response(request: httpx.Request) -> httpx.Response:
        item = int(request.url.path.rsplit("/", maxsplit=1)[1])
        await asyncio.sleep((5 - item) * 0.01)
        return httpx.Response(200)

    respx.get(url__regex=r"https://example\.com/order/\d+").mock(side_effect=response)

    urls = [f"{BASE_URL}/order/{n}" for n in range(5)]

    results = await fetch_all(
        urls,
        concurrency=5,
        calls_per_second=1000,
    )

    assert [result.url for result in results] == urls


@pytest.mark.asyncio
async def test_rate_limiter() -> None:
    limiter = RateLimiter(calls_per_second=50)

    start = asyncio.get_running_loop().time()

    for _ in range(6):
        await limiter.acquire()

    elapsed = asyncio.get_running_loop().time() - start

    assert elapsed >= 0.08


@pytest.mark.asyncio
@respx.mock
async def test_cancellation() -> None:
    async def slow_response(request: httpx.Request) -> httpx.Response:
        await asyncio.sleep(1)
        return httpx.Response(200)

    respx.get(url__regex=r"https://example\.com/cancel/\d+").mock(side_effect=slow_response)

    urls = [f"{BASE_URL}/cancel/{n}" for n in range(10)]

    with pytest.raises(TimeoutError):
        await asyncio.wait_for(
            fetch_all(
                urls,
                concurrency=3,
                calls_per_second=1000,
            ),
            timeout=0.05,
        )
