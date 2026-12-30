# freefall PR #2117 - demo evidence

- PR: walidboulanouar/freefall#2117, fixes #2113
- PR head: `632086e75fa4ef1d5c1cad3fdb1db3eb02aa9472` (branch `fix-2113-linux-background-hint`)
- Upstream main tested: `07f946267b24154658c5506bef07ae13e83a074e`
- Run date: 2026-12-30. Nothing was posted to GitHub.
- Files here: `freefall-pr2117-demo.mp4` (20s, 1280x720), `demo_driver.py`, `driver.log`, `tests.log`

## What the fix does

The Linux Background planner was never told the client is elements-only, so
its first click/key line was refused and the task stopped. The fix adds a
Linux background hint every turn (only `press #N` / `type #N` reach the app),
turns the elements-only refusal into recovery feedback bounded by
`MAX_RECOVERIES`, and keeps other `bad_command` errors and Drive mode
stopping the task.

## How this was demonstrated

`demo_driver.py` runs the real brain session over the repo's fake-client
WebSocket fixture (`tests/test_server.py`) with a scripted planner that
first writes `click 10 10`, as in #2113. The script plays the Linux client
and refuses the click with the exact elements-only error. Same driver, two
checkouts.

Before, on upstream main (`driver.log`):

```
user: go to youtube and search for test
  [planner] turn 1 writes: click 10 10
  [planner turn 1 context] (no Linux background guidance)
  [linux client] REFUSES: bad_command: background mode on Linux acts on elements only ...
  [client] task state: stopped
RESULT: planner turns: 1, session stopped: True
RESULT: BUG REPRODUCED - one refusal stopped the task
```

After, on the PR head (`driver.log`):

```
  [planner turn 1 context] Mode: background on Linux... only element
    commands reach the app: press #N and type #N from this turn's
    element list. Clicks, coordinates, focus and key presses ... are
    refused in this mode; they need Drive mode...
  [linux client] REFUSES: bad_command: ... elements only ...
  [planner] turn 2 writes: done "typed"
  [planner turn 2 feedback] click 10 10 did not run (bad_command):
    background mode on Linux acts on elements only. Use press #N or
    type #N from this turn's element list; clicks, coordinates, focus
    and key presses (including press return) are refused here and
    need Drive mode. If the page needs a key no element can send,
    say so with say.
  [client] task state: done
RESULT: planner turns: 2, session stopped: False
RESULT: refusal became feedback, planner retried, task finished
```

## Tests (`tests.log`)

New test file against main code (only the PR's
`tests/test_background_recovery.py` copied in, `src/` untouched main) cannot
even import, because the hint/recovery symbols do not exist on main:

```
ImportError: cannot import name 'LINUX_BACKGROUND_HINT' from 'freefall.brain.prompt'
1 error in 0.24s
```

That only proves the symbols are new; the driver above is the behavioural
before/after. On the PR head:

```
$ pytest tests/test_background_recovery.py
21 passed in 9.87s

$ pytest tests/test_background_open_note.py tests/test_issue86_background_done.py tests/test_windows_background_chords.py
33 passed in 8.84s

$ pytest tests/test_commands.py
11 passed in 0.64s
```

Commands used (venv with `pip install -e '.[dev]'`, Python 3.12):

```
PYTHONPATH=<checkout>/src:<checkout>/tests python demo_driver.py "<label>"
PYTHONPATH=<checkout>/src:<checkout>/tests python -m pytest -p no:cacheprovider -o addopts= tests/test_background_recovery.py
```

## Honest limits

- Simulated Linux client and scripted planner, using the repo's own test
  fixtures. No live Linux desktop was run for this evidence, and the video
  says so on screen.
- Reviewer fraco-oxza live-tested this on Hyprland + Brave: on main, 2 of 3
  runs stopped on the refusal; on the PR, three `press #N` commands ran
  with ok=true and tabs switched. That is their live result, cited here,
  not reproduced in this recording.
- Agent log: not included and not fabricated. The maintainer gate asks for
  one, which conflicts with Saim's standing no-AI-trace rule for PRs. That
  part needs Saim's explicit call before anything is posted.

## Draft PR comment (not posted)

> Demo evidence for this one, before and after on the same driver
> (video attached):
>
> On main the planner gets no Linux background guidance, writes a click,
> the client refuses it as elements-only, and the task stops after one
> turn. On this branch the planner is told up front that only
> `press #N` / `type #N` reach the app, and when the click is still
> refused it comes back as feedback ("Use press #N or type #N...") and
> the planner retries instead of the task dying.
>
> Tests: `tests/test_background_recovery.py` 21 passed, adjacent
> background files 33 passed, `tests/test_commands.py` 11 passed.
>
> Honest limit: this uses the repo's fake-client fixture with a scripted
> planner, not a live desktop. fraco-oxza's Hyprland + Brave run above
> covers the live side. Happy to add anything else that would help.
