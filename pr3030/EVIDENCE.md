# PR #3030 demo evidence (offline, Linux)

PR: walidboulanouar/freefall#3030, fixes #3026
Head verified live 2026-12-30: `cb49378658bab9ab0f098081e11a12515ccf35a3`
Branch: `fix/live-scroll-page` (sx4im/freefall), mergeable/blocked, `needs-evidence`
Run on: Linux x86_64, Python 3.12.3, pytest 9.2.0, synthetic fixtures only.
Deadline for the maintainer evidence gate: 2027-01-01.

## What was run

Fresh shallow clone of the fork branch at the head above.

```
PYTHONPATH=src:tests python -m pytest -p no:cacheprovider -o addopts= -v tests/test_live_scroll.py
# 11 passed in 0.82s   (full output: pytest-test_live_scroll.log)

PYTHONPATH=src:tests python demo_driver.py
# exit 0               (full output: demo-driver.log, driver: demo_driver.py)
```

The driver reuses the PR's own fixtures from `tests/test_live_scroll.py`
(the reporter's page: tab and web area share the title "dog leashes -
Google Search", 1280x831 frame). Real executed output:

- Prompt: `scroll down` / `scroll up` present, old `0 5` example gone.
- `scroll down` -> `scroll 640 415 0 600`; `scroll up` -> `scroll 640 415 0 -600`
  (page centre, about 600px).
- `scroll @"dog leashes page" 0 600` (resolves to the tab) -> redirected
  to `scroll 640 415 0 600`. Same for the address field.
- A real page element keeps its point (`scroll 952 620 0 600`), and a
  text area keeps its own (`scroll 300 300 0 600`).
- `tool_act`: changed frame after the scroll -> `ok=True`; unchanged
  frame -> `ok=False`, "scroll sent, but nothing on screen moved"; no
  new frame -> `ok=False`, "no new screen frame came..."; dry-run is
  not frame-checked -> `ok=True`.

Video: `demo-pr3030.mp4` (1280x720, h264, 30s, 389KB). Static terminal
frames, hard cuts, whole terminal visible, no zoom. It shows the real
test and driver output above, nothing staged.

## Limits, plainly

- This is offline evidence on Linux with synthetic page/frame fixtures.
  It is NOT a recording on a real Mac with Chrome, and it does not prove
  the live behaviour there. That check is still owed and cannot be done
  on this machine. Saim needs a Mac for it, or a maintainer exception.
- Before/after against base main was not run in this pass; only the PR
  head was executed. The new test file does not exist on main, so there
  is no same-file before run to show without extra work.
- Agent log: not included and not fabricated. Whether to share one is
  Saim's call (it conflicts with his no-AI-trace rule); nothing here
  decides that.

## Draft PR comment (not posted)

> I ran the offline side again on the current head (cb49378): the 11
> tests in tests/test_live_scroll.py pass, and a small driver using the
> same fixtures shows scroll down/up aiming at the page centre
> (640 415, 600px), the tab and address-field targets redirecting to
> the page centre, a real element keeping its point, and tool_act
> reporting an error when nothing moved or no new frame came, instead
> of success. Video and logs attached.
>
> Honest limit: this was Linux with synthetic fixtures. I still have
> not tested it on a real Mac with Chrome, so that part is not proven
> by this. If that recording is required before merge, I need access
> to a Mac to do it properly rather than fake it.
