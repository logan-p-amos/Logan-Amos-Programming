"""
LESSON 22 - Doing Several Things at Once: Threads and asyncio
=============================================================

Downloading 50 files one after another, while each one spends most of
its time WAITING on the network, wastes time. Concurrency lets your
program wait on many things at once. This lesson covers threads, race
conditions and locks, and async/await, which Discord bots, web servers
and modern scrapers are all built on.
"""

import asyncio
import threading
import time
from concurrent.futures import ThreadPoolExecutor

# ---------------------------------------------------------------------------
# 1. Concepts first
# ---------------------------------------------------------------------------
# CONCURRENCY: juggling several tasks, switching whenever one is waiting.
# PARALLELISM: literally running several things at the same instant on
#              several CPU cores.
#
# I/O-BOUND work spends its time waiting (network, disk, database, sleep).
#   -> threads or asyncio help a lot.
# CPU-BOUND work spends its time calculating (math, image processing).
#   -> needs multiple PROCESSES (multiprocessing / ProcessPoolExecutor).
#
# Why? Standard Python has the GIL (Global Interpreter Lock): only one
# thread runs Python code at a time. Threads still speed up WAITING,
# because a waiting thread releases the GIL. (Python 3.13+ also offers an
# optional "free-threaded" build without the GIL, but it isn't the default.)
#
# Java comparison: Java threads run truly in parallel. Python threads are
# best thought of as "good for waiting on many things".

def slow_download(name):
    time.sleep(0.2)                  # pretend we're waiting on the network
    return f"{name} downloaded"

# ---------------------------------------------------------------------------
# 2. Threads the easy way: ThreadPoolExecutor
# ---------------------------------------------------------------------------
files = ["a.txt", "b.txt", "c.txt", "d.txt", "e.txt"]

start = time.perf_counter()
results = [slow_download(f) for f in files]                  # one at a time
print(f"sequential: {time.perf_counter() - start:.2f}s")     # ~1.0s

start = time.perf_counter()
with ThreadPoolExecutor(max_workers=5) as pool:              # a context manager!
    results = list(pool.map(slow_download, files))           # same order as input
print(f"threaded:   {time.perf_counter() - start:.2f}s")     # ~0.2s
print(results[:2])

# pool.map is like the built-in map, but runs the calls on worker threads.
# pool.submit(func, arg) starts one call and returns a Future;
# future.result() waits for its answer.

# ---------------------------------------------------------------------------
# 3. The danger: race conditions
# ---------------------------------------------------------------------------
# When threads share data, they can interleave in the middle of an update:
#   thread A reads counter (5)
#   thread B reads counter (5)
#   thread A writes 6
#   thread B writes 6          <- one increment is LOST
counter = 0

def unsafe_add():
    global counter
    for _ in range(500):
        current = counter
        time.sleep(0)              # let another thread jump in right here
        counter = current + 1

threads = [threading.Thread(target=unsafe_add) for _ in range(4)]
for t in threads:
    t.start()
for t in threads:
    t.join()                       # wait for each thread to finish
print("unsafe total:", counter, "(should be 2000)")

# FIX: a Lock. Only one thread at a time can hold it.
counter = 0
lock = threading.Lock()

def safe_add():
    global counter
    for _ in range(500):
        with lock:                 # acquire... release, even on errors (lesson 14)
            current = counter
            time.sleep(0)
            counter = current + 1

threads = [threading.Thread(target=safe_add) for _ in range(4)]
for t in threads:
    t.start()
for t in threads:
    t.join()
print("safe total:  ", counter)

# Race bugs are nasty because they're random: tests pass 99 times and
# fail once. Best defense: share as little as possible between threads.
# pool.map returning results (instead of threads writing to shared lists)
# is a good example.

# ---------------------------------------------------------------------------
# 4. asyncio: concurrency on ONE thread with async / await
# ---------------------------------------------------------------------------
# Instead of the OS switching threads at random moments, YOUR code says
# exactly where it's willing to pause: at each `await`. No surprise
# interleaving, so far fewer race conditions.

async def fetch(name, delay):        # `async def` makes a COROUTINE function
    await asyncio.sleep(delay)       # pause HERE and let other tasks run
    return f"{name} fetched"

async def main_demo():
    start = time.perf_counter()
    # gather runs coroutines concurrently and returns results IN ORDER
    results = await asyncio.gather(
        fetch("weather", 0.2),
        fetch("scores", 0.2),
        fetch("news", 0.2),
    )
    print(results, f"in {time.perf_counter() - start:.2f}s")   # ~0.2s, not 0.6s

asyncio.run(main_demo())             # starts the "event loop" and runs main_demo

# Key rules:
# - Calling fetch("x", 1) does NOT run it. It creates a coroutine object
#   (like calling a generator function - lesson 08). Something must
#   `await` it, or pass it to gather / asyncio.run.
# - You can only use `await` inside an `async def`.
# - NEVER call time.sleep() or other slow blocking code inside async
#   code. It freezes EVERY task. Use await asyncio.sleep(), and async
#   libraries (httpx, aiohttp) instead of blocking ones (requests).

# create_task starts something in the background right away:
async def background_demo():
    task = asyncio.create_task(fetch("report", 0.1))
    print("doing other work while the report downloads...")
    print(await task)                 # now wait for it

asyncio.run(background_demo())

# Timeouts: stop waiting after N seconds
async def timeout_demo():
    try:
        await asyncio.wait_for(fetch("slow site", 5), timeout=0.1)
    except TimeoutError:
        print("gave up after 0.1s")

asyncio.run(timeout_demo())

# Which should I use?
#   A few blocking calls you want to overlap (requests, file I/O)  -> ThreadPoolExecutor
#   Lots of network connections, bots, web servers                 -> asyncio
#   Heavy math on all your CPU cores                                -> ProcessPoolExecutor


# ===========================================================================
# EXERCISES
# ===========================================================================

def run_in_threads(func, items, workers=4):
    """1. Call func(item) for every item using a ThreadPoolExecutor with
    `workers` threads. Return the results in the same order as items.
    """
    raise NotImplementedError


class SafeCounter:
    """2. A counter many threads can increment at once without losing counts.
    - self.lock must be a threading.Lock()
    - increment(amount=1) adds to self.value while holding the lock
    - self.value starts at 0
    """
    def __init__(self):
        raise NotImplementedError

    def increment(self, amount=1):
        raise NotImplementedError


async def download_all(jobs):
    """3. jobs is a list of (name, delay) pairs. Use the lesson's fetch()
    coroutine on each, all CONCURRENTLY with asyncio.gather, and return the
    list of results in order.
    await download_all([("a", 0.1), ("b", 0.1)]) -> ["a fetched", "b fetched"]
    """
    raise NotImplementedError


async def with_timeout(coro, seconds, default=None):
    """4. Await coro, but give up after `seconds` and return default instead.
    Hint: asyncio.wait_for, and catch TimeoutError.
    """
    raise NotImplementedError


async def gather_limited(job_funcs, limit):
    """5. job_funcs is a list of zero-argument async functions. Run them all
    and return their results in order, but never more than `limit` at the
    same time. (Real APIs ban you if you open 500 connections at once.)
    Hint: create one asyncio.Semaphore(limit). Write a helper coroutine that
    does `async with sem:` and then `return await func()`, and gather the
    helper for every function.
    """
    raise NotImplementedError


# ===========================================================================
# CHECKS - don't edit below this line
# ===========================================================================
def _tests():
    def t_threads():
        def work(n):
            time.sleep(0.1)
            return n * n
        start = time.perf_counter()
        assert run_in_threads(work, list(range(8)), workers=4) == [n * n for n in range(8)]
        elapsed = time.perf_counter() - start
        assert elapsed < 0.5, f"took {elapsed:.2f}s - are the calls running at the same time?"

    def t_counter():
        c = SafeCounter()
        assert c.value == 0
        assert isinstance(c.lock, type(threading.Lock())), "self.lock should be a threading.Lock()"

        def hammer():
            for _ in range(2000):
                c.increment()
        threads = [threading.Thread(target=hammer) for _ in range(8)]
        for t in threads:
            t.start()
        for t in threads:
            t.join()
        assert c.value == 16000, f"lost updates: {c.value}"
        c.increment(5)
        assert c.value == 16005

    def t_download():
        jobs = [(f"file{i}", 0.2) for i in range(5)]
        start = time.perf_counter()
        result = asyncio.run(download_all(jobs))
        elapsed = time.perf_counter() - start
        assert result == [f"file{i} fetched" for i in range(5)]
        assert elapsed < 0.6, f"took {elapsed:.2f}s - use asyncio.gather"

    def t_timeout():
        fast, slow = fetch("fast", 0.01), fetch("slow", 5)
        try:
            assert asyncio.run(with_timeout(fast, 1)) == "fast fetched"
            start = time.perf_counter()
            assert asyncio.run(with_timeout(slow, 0.05, default="nope")) == "nope"
            assert time.perf_counter() - start < 1, "didn't stop waiting"
        finally:
            fast.close()
            slow.close()

    def t_limited():
        active = 0
        peak = 0

        def make_job(n):
            async def job():
                nonlocal active, peak
                active += 1
                peak = max(peak, active)
                await asyncio.sleep(0.05)
                active -= 1
                return n
            return job

        result = asyncio.run(gather_limited([make_job(n) for n in range(10)], 3))
        assert result == list(range(10)), "results out of order"
        assert peak <= 3, f"{peak} jobs ran at once (limit was 3)"
        assert peak == 3, "jobs should still run concurrently, up to the limit"

    return [
        ("run_in_threads", t_threads),
        ("SafeCounter", t_counter),
        ("download_all", t_download),
        ("with_timeout", t_timeout),
        ("gather_limited", t_limited),
    ]


# Further reading:
#   asyncio "Coroutines and Tasks": https://docs.python.org/3/library/asyncio-task.html
#   concurrent.futures: https://docs.python.org/3/library/concurrent.futures.html
#   Real Python, "Speed Up Your Python Program With Concurrency"
#     https://realpython.com/python-concurrency/

if __name__ == "__main__":
    from checker import run
    run(__file__, _tests())
