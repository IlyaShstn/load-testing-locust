import asyncio
import os
import random
import time
from fastapi import FastAPI, HTTPException, Query

app = FastAPI(title="Load Test Mock API")

BASE_DELAY_MS = int(os.getenv("MOCK_BASE_DELAY_MS", "40"))
MAX_CONCURRENT_SEARCH = int(os.getenv("MOCK_MAX_CONCURRENT_SEARCH", "12"))
ERROR_BURST_RATE = float(os.getenv("MOCK_ERROR_BURST_RATE", "0.0"))  # например 0.05

_search_semaphore = asyncio.Semaphore(MAX_CONCURRENT_SEARCH)
_active_searches = 0

COUNTRIES = [{"code": "ES", "name": "Spain"}, {"code": "NL", "name": "Netherlands"}, {"code": "DE", "name": "Germany"}]
CURRENCIES = [{"code": "EUR", "symbol": "€"}, {"code": "USD", "symbol": "$"}]


@app.get("/health")
async def health():
    return {"status": "ok"}


@app.get("/catalog/countries")
async def get_countries():
    await asyncio.sleep(BASE_DELAY_MS / 1000 * 0.4)
    return {"items": COUNTRIES}


@app.get("/catalog/currencies")
async def get_currencies():
    await asyncio.sleep(BASE_DELAY_MS / 1000 * 0.3)
    return {"items": CURRENCIES}


@app.get("/search")
async def search(q: str = Query("flight"), limit: int = Query(20, ge=1, le=100)):
    global _active_searches

    if ERROR_BURST_RATE > 0 and random.random() < ERROR_BURST_RATE:
        raise HTTPException(status_code=503, detail="Simulated upstream overload")

    # Если параллельных поисков больше лимита — часть ждёт в очереди (растёт p95)
    started = time.perf_counter()
    async with _search_semaphore:
        _active_searches += 1
        try:
            queue_wait_ms = (time.perf_counter() - started) * 1000
            jitter_ms = random.uniform(0, BASE_DELAY_MS)
            # Имитация деградации при росте очереди
            penalty_ms = max(0.0, (queue_wait_ms - 100) * 0.5)
            await asyncio.sleep((BASE_DELAY_MS + jitter_ms + penalty_ms) / 1000)
            return {
                "query": q,
                "limit": limit,
                "queue_wait_ms": round(queue_wait_ms, 1),
                "results": [{"id": i, "title": f"{q}-{i}"} for i in range(limit)],
            }
        finally:
            _active_searches -= 1
