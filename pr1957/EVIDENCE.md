# Demo evidence: walidboulanouar/freefall PR #1957

Recorded 2026-12-30 on Linux, Python 3.12.3, pytest 9.2.0.
PR head: `65b7d3514900d1e323b07f83997a137b2600a528` (branch `fix-1955-async-blocking`, sx4im fork).
Video: `pr1957-demo.mp4` (1280x720, ~51 s, static terminal frames, hard cuts).
Nothing was posted to GitHub; this folder is local evidence only.

## Problem

Async paths ran blocking work on the event loop: `subprocess.run` for
`pkill`/`open` in `bench_live.py`, sync log open/read and `make_wav`, and the
control endpoint write/remove in `server/__init__.py`. See `code-before.txt`
(grep of upstream main).

## Fix on the PR head

`bench_live._run` wraps `asyncio.create_subprocess_exec`; the file operations
go through `asyncio.to_thread`. See `code-after.txt` (grep of the PR head).

## Measured demo (real run)

`demo_heartbeat.py` ticks a heartbeat every 10 ms while a 0.5 s child runs.
Before uses the old `subprocess.run` pattern; after imports `_run` from the PR
checkout. The `sleep` child stands in for `pkill`/`open` so the stall is
measurable. Exact output (`heartbeat-output.txt`):

```
python 3.12.3, heartbeat every 10 ms, child = sleep 0.5
BEFORE subprocess.run (main)      : child ran 0.50s, heartbeat ticks=1, max extra lag=504 ms
AFTER  bench_live._run (PR #1957) : child ran 0.51s, heartbeat ticks=50, max extra lag=2 ms
```

Command: `PYTHONPATH=<pr-checkout>/src python demo_heartbeat.py`
(the checkout had the project installed in a venv: `pip install -e .` plus pytest).

## Tests (real run on PR head)

```
PYTHONPATH=src python -m pytest tests/test_bench_client.py tests/test_bench_live.py tests/test_windows_control.py -v
22 passed, 1 skipped in 1.36s
```

Full output in `pytest-output.txt`. The new tests pin the offloading:
`subprocess.run` is patched to fail if called from `fixture_up`, and
`asyncio.to_thread` calls are tracked for the log/control paths.

## Honest limits

- The live bench was not run: it needs the macOS FixtureApp.
- The Windows control path was not run on Windows; its test ran on Linux
  (one test in that file skipped).
- The heartbeat child is `sleep`, not `pkill`/`open`; it measures the same
  blocking-vs-async mechanism through the PR's actual `_run`.
- Video frames are rendered terminal text of the real commands/outputs above,
  not a screen recording.

## Agent log

Not included. The maintainer's evidence gate also asks for an agent log; that
conflicts with Saim's no-AI-trace rule for PRs, so whether/how to provide one
is Saim's call. No agent log was fabricated here.

## Draft PR comment (for Saim to post with the video attached)

> Demo attached (`pr1957-demo.mp4`). It shows the blocking calls on main, the
> offloaded versions on this branch, and a heartbeat test: with the old
> `subprocess.run` pattern the loop froze for the whole 0.5 s child (1 tick,
> 504 ms lag); through the new `_run` it kept ticking (50 ticks, 2 ms lag).
> Tests on this head: `test_bench_client.py`, `test_bench_live.py` and
> `test_windows_control.py` pass, 22 passed and 1 skipped. The live bench
> itself still needs a Mac with FixtureApp, so that part is covered by the
> unit tests rather than the video.
