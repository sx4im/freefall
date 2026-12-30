"""Readable driver for PR #2130, Python side only, on Linux.

Run from a checkout of the PR head:
  PYTHONPATH=src:tests python demo_driver.py

The remaining PR diff is Swift (ChatGPTPlan/AgentAccounts), which cannot
build here: no Swift toolchain on this Linux VM. What runs below is the
Python discovery the Swift side mirrors (already on upstream main; the
PR's Python change is the test fake answering --version). Fake Codex
scripts in a throwaway home: a broken one first, a working one in the
ChatGPT app folder last, exactly the #2124 shape.
"""
import os
import stat
import tempfile
from pathlib import Path

from freefall import accounts
from freefall.providers import chatgpt


def fake(path: Path, script: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("#!/bin/sh\n" + script + "\n")
    path.chmod(0o755)


with tempfile.TemporaryDirectory() as td:
    home = Path(td)
    broken = home / ".local/bin/codex"
    app_codex = home / "Applications/ChatGPT.app/Contents/Resources/codex-cli/bin/codex"
    # Broken npm wrapper: exits 1 for every command, --version included.
    fake(broken, "exit 1")
    # Working bundled Codex: --version ok, signed in.
    fake(app_codex, '[ "$1" = "--version" ] && exit 0; echo "Logged in using ChatGPT"')

    # Only folders under the throwaway home, as tests/test_accounts.py does,
    # so a real install on this machine can never be picked or run.
    real = chatgpt._candidate_dirs
    chatgpt._candidate_dirs = lambda h: [d for d in real(h) if d.startswith(str(home))]
    try:
        print("Candidate folders under the throwaway home, in search order:")
        for d in chatgpt._candidate_dirs(home):
            print("  ", d.replace(str(home), "$HOME"))
        env = {"HOME": str(home), "PATH": ""}
        print()
        print("find_codex picks:")
        print("  ", str(chatgpt.find_codex(None, env=env, home=home)).replace(str(home), "$HOME"))
        print("  (broken $HOME/.local/bin/codex skipped, ChatGPT app one chosen)")
        print()
        codex = next(c for c in accounts.CLIS if c.id == "codex")
        print("accounts.detect for codex:", accounts.detect((codex,), env=env, home=home))
        print("  (signed-in, not the signed-out a broken first pick used to give)")
    finally:
        chatgpt._candidate_dirs = real

print()
print("Swift side (the actual remaining PR diff) was NOT run:")
print("  no swiftc/swift/xcodebuild on this Linux VM, and no Mac available.")
