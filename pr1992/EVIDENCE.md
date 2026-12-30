# freefall PR #1992 - demo evidence

- PR: walidboulanouar/freefall#1992, fixes #1982
- PR head: `9b0d1bb9a9f92d23984df796b9120e058d41a345` (branch `fix-linux-background-instant`)
- Upstream main tested: `07f946267b24154658c5506bef07ae13e83a074e`
- Run date: 2026-12-30. Nothing was posted to GitHub.
- Files here: `freefall-pr1992-demo.mp4` (20s, 1280x720), `demo_driver.py`, `driver.log`, `tests.log`

## What the fix does

In Linux Background the client acts on elements only and refuses pointer/key
lines. Instant commands like "type hello" were planned into exactly those
lines, so they always failed. The fix sends non-`open` instant commands to
the planner in that mode (it can use `type #N` / `press #N`); `open` keeps
its instant path.

## How this was demonstrated

`demo_driver.py` runs the real brain session over the repo's fake-client
WebSocket fixture (`tests/test_server.py`) with a scripted planner. The
script plays the Linux client: it refuses pointer/key lines with the real
elements-only error and acks the rest. Same driver, two checkouts.

Before, on upstream main (`driver.log`):

```
Linux Background session, user says: type hello
  [client] command line: type "hello"
  [linux client] REFUSES pointer/key line in Background:
    bad_command: background mode on Linux acts on elements only
  [client] task state: stopped
RESULT: instant line refused, planner built/called: []
RESULT: BUG REPRODUCED - 'type hello' never reached the planner
```

After, on the PR head (`driver.log`):

```
Linux Background session, user says: type hello
  [planner] called; writing: done "ok"
  [client] label: Thinking
  [client] command line: done "ok"
  [client] task state: done
RESULT: 'type hello' went to the planner, task finished cleanly

open Nonexistent App -> command line: open "Nonexistent"
RESULT: open kept its instant path (no planner call for it)
```

## Tests (`tests.log`)

New regression test alone against main code (only the PR's
`tests/test_instant.py` copied in, `src/` untouched main):

```
FAILED tests/test_instant.py::test_linux_background_instant_commands_go_to_the_planner
1 failed in 3.90s   (TimeoutError waiting for the planner)
```

On the PR head:

```
$ pytest tests/test_instant.py
86 passed in 2.40s

$ pytest tests/test_instant_browser_only.py tests/test_instant_shortcuts.py tests/test_background_open_note.py
140 passed in 4.23s
```

Commands used (venv with `pip install -e '.[dev]'`, Python 3.12):

```
PYTHONPATH=<checkout>/src:<checkout>/tests python demo_driver.py "<label>"
PYTHONPATH=<checkout>/src:<checkout>/tests python -m pytest -p no:cacheprovider -o addopts= tests/test_instant.py
```

## Honest limits

- Simulated Linux client and scripted planner, using the repo's own test
  fixtures. No live Linux desktop was run for this evidence, and the video
  says so on screen.
- Reviewer jiangjiangshishi123 verified separately on the PR: the new test
  alone on main times out waiting for the planner and passes on the PR, a
  bound-app simulated client acked `type #1` / `press #2`, and 536 related
  checks passed across macOS and Linux. That is their result, cited here,
  not re-run in full.
- Agent log: not included and not fabricated. The maintainer gate asks for
  one, which conflicts with Saim's standing no-AI-trace rule for PRs. That
  part needs Saim's explicit call before anything is posted.

## Draft PR comment (not posted)

> Demo evidence for this one, before and after on the same driver
> (video attached):
>
> On main, "type hello" in Linux Background becomes the instant line
> `type "hello"`, the elements-only client refuses it, and the task stops
> without the planner ever being called. On this branch the same input
> goes to the planner and finishes, and `open ...` still takes the
> instant path.
>
> Tests: the new regression test times out on main and passes here;
> `tests/test_instant.py` 86 passed, adjacent instant/background files
> 140 passed.
>
> Honest limit: this uses the repo's fake-client fixture with a scripted
> planner, not a live Linux desktop. Happy to add anything else that
> would help.
