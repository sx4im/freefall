"""Event-loop stall demo for freefall PR #1957.

A heartbeat task ticks every 10 ms while a 0.5 s child process runs.
Before: subprocess.run(...) inside async code (the old bench_live pattern
for pkill/open) freezes the loop, so the heartbeat cannot tick.
After: bench_live._run(...) from the PR head, which uses
asyncio.create_subprocess_exec, so the heartbeat keeps ticking.
The slow `sleep` child stands in for pkill/open so the stall is measurable;
the code path under test (_run) is imported from the PR checkout.
Usage: PYTHONPATH=<pr-checkout>/src python demo_heartbeat.py
"""
import asyncio
import subprocess
import sys
import time

from freefall.bench_live import _run


async def measure(label, coro_factory):
    ticks = 0
    max_lag = 0.0
    stop = False

    async def heartbeat():
        nonlocal ticks, max_lag
        last = time.monotonic()
        while not stop:
            await asyncio.sleep(0.01)
            now = time.monotonic()
            max_lag = max(max_lag, now - last - 0.01)
            last = now
            ticks += 1

    task = asyncio.create_task(heartbeat())
    await asyncio.sleep(0.05)
    ticks = 0
    max_lag = 0.0
    start = time.monotonic()
    await coro_factory()
    elapsed = time.monotonic() - start
    stop = True
    await task
    print(f"{label}: child ran {elapsed:.2f}s, heartbeat ticks={ticks}, "
          f"max extra lag={max_lag * 1000:.0f} ms")


async def before():
    # Old code on main: subprocess.run(["pkill", ...]) / (["open", ...])
    # called directly from async fixture_up / bench_live.
    subprocess.run(["sleep", "0.5"], check=False)


async def after():
    # PR head: await _run("pkill", ...) / await _run("open", ..., check=True)
    await _run("sleep", "0.5")


async def main():
    print(f"python {sys.version.split()[0]}, heartbeat every 10 ms, child = sleep 0.5")
    await measure("BEFORE subprocess.run (main)      ", before)
    await measure("AFTER  bench_live._run (PR #1957) ", after)


asyncio.run(main())
