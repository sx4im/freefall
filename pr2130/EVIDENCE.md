# PR #2130 demo evidence (Linux side only, NOT the Mac recording)

PR: walidboulanouar/freefall#2130, fixes #2124
Head verified live 2026-12-30: `f9c3b438cbcdfd4d5b74aacf3b7ce6a90bfcfa85`
Branch: `fix-2124-broken-codex` (sx4im/freefall), mergeable/blocked, `needs-evidence`
Run on: Linux x86_64, Python 3.12.3, pytest 9.2.0. No Mac, no Swift toolchain.
Deadline for the maintainer evidence gate: 2027-01-01.

## The Mac gap, first

The maintainer explicitly requires a recording on a real Mac, with
macOS version and chip, for this PR. **That recording is still owed
and cannot be produced here.** This VM is Linux, there is no Mac
available, and `swiftc` / `swift` / `xcodebuild` are not installed, so
the Swift diff (the actual remaining PR change) was not compiled or
run. Saim needs a Mac for the required recording, or a maintainer
exception for that item. Nothing in this folder should be presented
as the Mac recording.

## What was run

Fresh shallow clone of the fork branch at the head above. Remaining
diff vs main: Swift (`ChatGPTPlan.swift`, `AgentAccounts.swift`,
`ChatGPTPlanOption.swift` + Swift tests) and a 2-line change in
`tests/test_accounts.py` (fakes answer `--version`). The Python
discovery the Swift side mirrors already landed upstream.

```
PYTHONPATH=src:tests python -m pytest -p no:cacheprovider -o addopts= -v tests/test_accounts.py
# 8 passed in 4.42s    (full output: pytest-test_accounts.log)

PYTHONPATH=src:tests python demo_driver.py
# exit 0               (full output: demo-driver.log, driver: demo_driver.py)
```

Driver: fake Codex scripts in a throwaway home, the #2124 shape. A
broken one in `$HOME/.local/bin` (exits 1 for everything), a working
signed-in one in
`$HOME/Applications/ChatGPT.app/Contents/Resources/codex-cli/bin`
(last candidate). Real executed output: `find_codex` skips the broken
first candidate and picks the ChatGPT app one; `accounts.detect`
reports `{'codex': 'signed-in'}` instead of the signed-out a broken
first pick used to give. Candidate search is restricted to the
throwaway home, as the repo's own tests do, so no real install on this
machine was picked or run.

Static Swift check only (`swift-static-check.log`): the new tests
`aBrokenCodexIsSkippedForTheNextCandidate` (ChatGPTPlanTests.swift:36)
and `aSlowCodexIsSkippedForTheNextCandidate`
(AgentAccountsTests.swift:52) exist; `ChatGPTPlan.candidateDirectories`
appends `/Applications/ChatGPT.app/Contents/Resources/codex-cli/bin`
last; `find` in both `ChatGPTPlan` and `AgentAccounts` now requires
`runs(candidate)` (explicit broken choice refused too), wired to
`AgentAccounts.codexRuns` (`--version` exit 0) in onboarding and agent
accounts; sign-in discovery moved off the button UI path. Read, not run.

Video: `demo-pr2130.mp4` (1280x720, h264, 33s, 562KB). Static terminal
frames, hard cuts, whole terminal visible, no zoom. Title frame says
plainly it is Linux-side evidence, not the Mac recording. It shows the
real driver/test output and the static check, nothing staged.

## Limits, plainly

- Swift not compiled, not run. No real Mac, no ChatGPT app, no real
  Codex install tested.
- The Python behaviour shown already exists on upstream main; it
  demonstrates the selection logic, it does not prove the Swift port.
- Agent log: not included and not fabricated. Whether to share one is
  Saim's call (it conflicts with his no-AI-trace rule); nothing here
  decides that.

## Draft PR comment (not posted)

> I re-ran what I can on the current head (f9c3b43). On Linux the
> Python side behaves as intended: with a broken Codex first in the
> search and a working one in the ChatGPT app folder last, discovery
> skips the broken one, picks the app one, and reports signed-in
> instead of signed-out. tests/test_accounts.py passes (8 tests).
> Video and logs attached.
>
> I want to be straight about the gap: that is not the Mac recording
> you asked for. I do not have a Mac available right now, so the Swift
> side and the real ChatGPT app path are still untested by me, and I
> cannot give you a macOS version and chip from a machine I do not
> have. If the recording is a hard gate, I need to get time on a real
> Mac to do it; I would rather say that than dress up Linux output as
> Mac evidence.
