import asyncio
import random

from fastapi import FastAPI, HTTPException

app = FastAPI()


@app.get("/item/{n}")
async def get_item(n: int) -> dict[str, int]:
    delay = random.uniform(0.05, 0.4)
    await asyncio.sleep(delay)

    failure = random.random()

    if failure < 0.15:
        raise HTTPException(status_code=503, detail="Temporary server error")

    if failure < 0.20:
        await asyncio.sleep(10)

    return {"n": n}
