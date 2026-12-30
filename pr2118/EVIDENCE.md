# Demo evidence: walidboulanouar/freefall PR #2118

Recorded 2026-12-30 on Linux.
PR head: `a5cdc043993cb4ba11e36f46475be914f19f2188` (branch `fix-2114-appimage-home-check`, sx4im fork).
One file changed: `clients/linux/packaging/build-appimage.sh`, +6/-1.
Video: `pr2118-demo.mp4` (1280x720, ~45 s, static terminal frames, hard cuts).
Nothing was posted to GitHub; this folder is local evidence only.

## Problem

Step 5 of the AppImage build greps shipped files for build-machine paths:

```sh
# upstream main, line 130
LEAKS=$(grep -rlF --binary-files=text -e "$HOME" -e "$ROOT" "${OURS[@]}" || true)
```

Building as root, `HOME=/root` substring-matches the AT-SPI object path
`/org/a11y/atspi/accessible/root` compiled into the client, so a clean build
fails step 5 (#2114).

## Fix on the PR head

```sh
# PR head, line 98
LEAKS=$(grep -rlF --binary-files=text -e "${HOME%/}/" -e "$ROOT" "${OURS[@]}" || true)
```

Trailing slash on `HOME` only (a leaked home path always has more after it);
`$ROOT` stays bare so a standalone checkout path is still caught.
`bash -n` on the PR script: OK.

## Demo (real run)

`demo_grep.sh` runs both exact patterns with `HOME=/root`,
`ROOT=/home/builder/freefall` against sample shipped files in `sample/`
(clean client binary containing the AT-SPI path, a clean module, a real
`/root/.cargo/...` leak, and a bare checkout path). Exact output
(`grep-output.txt`):

```
HOME=/root  ROOT=/home/builder/freefall

== sample files ==
sample/usr/bin/freefall-linux:atspi path: /org/a11y/atspi/accessible/root
sample/site-packages/freefall/__init__.py:clean module, no build paths
sample/site-packages/freefall/leaked.py:leaked: /root/.cargo/registry/src/index.crates.io-abc
sample/site-packages/freefall/checkout.py:checkout: /home/builder/freefall/clients

== BEFORE (main): grep -rlF -e "$HOME" -e "$ROOT" ==
sample/usr/bin/freefall-linux
sample/site-packages/freefall/leaked.py
sample/site-packages/freefall/checkout.py
-> step 5 would FAIL the build (false positive: AT-SPI .../root)

== AFTER (PR #2118): grep -rlF -e "${HOME%/}/" -e "$ROOT" ==
sample/site-packages/freefall/leaked.py
sample/site-packages/freefall/checkout.py
-> real leaks still caught (/root/.cargo/... and bare $ROOT),
   AT-SPI false positive gone
```

Command: `bash demo_grep.sh`

## Honest limits

- This demo runs the exact step-5 grep patterns on sample files. It does
  **not** rerun the full AppImage build.
- Reviewer YichengQiao already ran the full root AppImage build both ways on
  this PR: the old script stopped at step 5, the new one built and extracted,
  and the binaries were identical. That result is cited, not reproduced here.
- Video frames are rendered terminal text of the real commands/outputs above,
  not a screen recording.

## Agent log

Not included. The maintainer's evidence gate also asks for an agent log; that
conflicts with Saim's no-AI-trace rule for PRs, so whether/how to provide one
is Saim's call. No agent log was fabricated here.

## Draft PR comment (for Saim to post with the video attached)

> Demo attached (`pr2118-demo.mp4`). With `HOME=/root`, the current step-5
> grep flags a clean client binary because `/root` matches the AT-SPI path
> `/org/a11y/atspi/accessible/root`. With the trailing slash on `$HOME` that
> false positive is gone, and the demo shows real leaks still being caught:
> a `/root/.cargo/...` path and the bare checkout path. This runs the exact
> grep patterns on sample files rather than a full build; the full root
> AppImage build both ways is already covered in YichengQiao's review above.
