import asyncio
import statistics
import sys
import time

from app.core.http import fetch_all


async def main() -> None:
    count = int(sys.argv[1]) if len(sys.argv) > 1 else 50
    concurrency = int(sys.argv[2]) if len(sys.argv) > 2 else 10
    calls_per_second = float(sys.argv[3]) if len(sys.argv) > 3 else 20

    base_url = "http://127.0.0.1:8001"
    urls = [f"{base_url}/item/{n}" for n in range(count)]

    print(f"Fetching {count} URLs")
    print(f"Concurrency: {concurrency}")
    print(f"Rate limit: {calls_per_second} requests/second")

    start = time.monotonic()

    results = await fetch_all(
        urls,
        concurrency=concurrency,
        calls_per_second=calls_per_second,
    )

    wall_time = time.monotonic() - start

    successful = [result for result in results if result.ok]
    failed = [result for result in results if not result.ok]
    latencies = [result.elapsed_ms for result in successful]
    retried = [result for result in results if result.attempts > 1]

    p50 = statistics.median(latencies) if latencies else 0.0
    p95 = sorted(latencies)[int(len(latencies) * 0.95)] if latencies else 0.0

    print("\n--- Results ---")
    print(f"Successful: {len(successful)}/{count}")
    print(f"Failed: {len(failed)}")
    print(f"Retried: {len(retried)}")
    print(f"Wall time: {wall_time:.2f}s")
    print(f"P50 latency: {p50:.2f}ms")
    print(f"P95 latency: {p95:.2f}ms")


if __name__ == "__main__":
    asyncio.run(main())
