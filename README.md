# Freefall demo evidence — prepared 2026-12-30

Gate (maintainer walidboulanouar): agent log + real demo video before/after,
deadline 2027-01-01, else close. PRs #1957, #1992, #2117, #2118, #2130, #3030.
Nothing posted to GitHub yet. Each folder has EVIDENCE.md (commands, outputs,
head SHA, honest limits, draft PR comment), the demo mp4, driver/test logs.

| PR | Video | Real run result | Still owed |
|---|---|---|---|
| #1957 async off event loop | pr1957/pr1957-demo.mp4 (51s) | heartbeat: sync 1 tick/504ms lag vs _run 50 ticks/2ms; tests 22 passed 1 skipped | agent log |
| #1992 Linux instant to planner | pr1992/freefall-pr1992-demo.mp4 (20s) | main: refused+stopped, planner never called; PR: planner finishes, open stays instant; new test fails on main, 86+140 passed on PR | agent log |
| #2117 Linux hint + recovery | pr2117/freefall-pr2117-demo.mp4 (20s) | main: 1 turn stopped; PR: hint shown, refusal feedback, retry done; 21+33+11 passed | agent log |
| #2118 AppImage HOME grep | pr2118/pr2118-demo.mp4 (45s) | main pattern false-positives AT-SPI root path; PR pattern flags only real leaks; reviewer full root build cited | agent log |
| #2130 broken Codex skip | pr2130/demo-pr2130.mp4 (33s) | Linux-side only: test_accounts 8 passed, driver picks ChatGPT-app candidate; Swift not compiled | agent log + REAL MAC recording (macOS version+chip) — cannot produce on Linux |
| #3030 Live scroll page | pr3030/demo-pr3030.mp4 (30s) | test_live_scroll 11 passed; driver redirect/moved outcomes | agent log; real Mac Chrome behaviour unproven |

## Decisions needed from Saim before posting
1. Agent log: maintainer requires every prompt/message sent to the AI agent.
   That conflicts with the standing no-AI-trace rule. Posting it is a
   disclosure decision only Saim can make, per PR or blanket for freefall.
   No log was fabricated.
2. #2130 Mac recording: needs a real Mac (or maintainer exception).
3. Posting: videos should be attached/uploaded on each PR (GitHub upload or
   Loom-style link) with the draft comment in each EVIDENCE.md. Browser upload
   is the reliable route; API cannot attach files.
