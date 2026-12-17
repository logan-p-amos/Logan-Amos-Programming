"""Solutions for lesson 22."""
import asyncio
import threading
from concurrent.futures import ThreadPoolExecutor


async def fetch(name, delay):            # copied from the lesson so this file runs alone
    await asyncio.sleep(delay)
    return f"{name} fetched"


def run_in_threads(func, items, workers=4):
    with ThreadPoolExecutor(max_workers=workers) as pool:
        return list(pool.map(func, items))


class SafeCounter:
    def __init__(self):
        self.value = 0
        self.lock = threading.Lock()

    def increment(self, amount=1):
        with self.lock:
            self.value += amount


async def download_all(jobs):
    return await asyncio.gather(*(fetch(name, delay) for name, delay in jobs))
    # gather returns a list, in the same order as the jobs


async def with_timeout(coro, seconds, default=None):
    try:
        return await asyncio.wait_for(coro, timeout=seconds)
    except TimeoutError:
        return default


async def gather_limited(job_funcs, limit):
    sem = asyncio.Semaphore(limit)

    async def run_one(func):
        async with sem:                  # waits here if `limit` jobs are already running
            return await func()

    return await asyncio.gather(*(run_one(f) for f in job_funcs))
