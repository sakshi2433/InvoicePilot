import asyncio
import time


async def blocking_task() -> None:
    time.sleep(1)  # noqa : ASYNC251


async def async_task() -> None:
    await asyncio.sleep(1)


async def main() -> None:
    print("1. Blocking time.sleep()")
    start = time.monotonic()
    await asyncio.gather(*(blocking_task() for _ in range(5)))
    print(f"Time taken: {time.monotonic() - start:.2f}s")

    print("\n2. Non-blocking asyncio.sleep()")
    start = time.monotonic()
    await asyncio.gather(*(async_task() for _ in range(5)))
    print(f"Time taken: {time.monotonic() - start:.2f}s")

    print("\n3. Blocking function with asyncio.to_thread()")
    start = time.monotonic()
    await asyncio.gather(*(asyncio.to_thread(time.sleep, 1) for _ in range(5)))
    print(f"Time taken: {time.monotonic() - start:.2f}s")


if __name__ == "__main__":
    asyncio.run(main())
