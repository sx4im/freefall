"""Demo driver for freefall #2117 (issue #2113).

Runs the real brain session over the repo's fake-client WebSocket fixture
(tests/test_server.py) with a scripted planner. No desktop, no model, no
real input: the "Linux client" here is this script refusing the click with
the exact elements-only error the Linux Background client sends, then
acking the planner's next line.

Usage: PYTHONPATH=<checkout>/src:<checkout>/tests python demo_driver.py "<label>"
"""

import asyncio
import json
import os
import sys
import tempfile

os.environ.setdefault("FREEFALL_MODELS_DIR", tempfile.mkdtemp(prefix="ff-models-"))
os.environ.pop("FREEFALL_DATA_DIR", None)
os.environ.pop("FREEFALL_RUNS_DIR", None)
os.environ["OPENROUTER_API_KEY"] = "test-key"  # stand-in; planner below is scripted

from brain_host import as_brain_host  # noqa: E402
from test_server import client, send  # noqa: E402
import freefall.server.session as session_module  # noqa: E402
from freefall.brain.loop import Brain  # noqa: E402
from freefall.providers.fake import FakeProvider  # noqa: E402

Brain._unnamed_point = lambda self, cmd: ""  # same stub as tests/conftest.py


class MP:
    def setattr(self, obj, name, value):
        setattr(obj, name, value)


seen = []
TURNS = [["click 10 10"], ['done "typed"']]


class Planner(FakeProvider):
    async def stream(self, messages, *a, **kw):
        seen.append((messages[0].content, messages[-1].content))
        turn = TURNS[min(len(seen), len(TURNS)) - 1]
        print(f"  [planner] turn {len(seen)} writes: {turn[0]}")
        for line in turn:
            yield line + "\n"


session_module.get_provider = lambda *a, **kw: Planner()
as_brain_host(MP(), "linux")

REFUSAL = (
    "bad_command: background mode on Linux acts on elements only "
    "(press #N, type #N, focus #N); pointer and keys need drive mode"
)


async def recv_events(ws, seconds=4.0):
    events = []
    try:
        async with asyncio.timeout(seconds):
            while True:
                event = json.loads(await ws.recv())
                events.append(event)
                kind, data = event["type"], event["data"]
                if kind == "computer.commands":
                    for c in data["cmds"]:
                        print(f"  [client] command line: {c['line']}")
                elif kind == "error":
                    print(f"  [client] error ({data.get('code')}): {data.get('message')}")
                elif kind == "task.updated":
                    print(f"  [client] task state: {data.get('state')}")
    except TimeoutError:
        pass
    return events


def commands(events):
    return [c for e in events if e["type"] == "computer.commands" for c in e["data"]["cmds"]]


async def ack(ws, c, ok=True, error=None):
    r = dict(cmd_id=c["cmd_id"], at=1, ok=ok)
    if error:
        r["error"] = error
    await send(ws, "computer.command.results", results=[r])


def show_context(title, text):
    flat = " ".join(text.split())
    for key in ("did not run", "Mode: background on Linux"):
        i = flat.find(key)
        if i >= 0:
            print(f"  [{title}] ...{flat[max(0, i - 40):i + 380]}...")
            return
    print(f"  [{title}] (no Linux background guidance)")


async def main():
    label = sys.argv[1] if len(sys.argv) > 1 else "checkout"
    print(f"=== #2117 demo on {label} ===")
    print("Linux Background session, user says: go to youtube and search for test")
    print("(scripted planner first writes a click, as in #2113)")
    async with client("background", platform="linux", drive_consent=True) as (ws, s):
        s.cfg.provider = "openrouter:test/planner"
        await send(ws, "input.text.append", text="go to youtube and search for test")
        events = await recv_events(ws, 3.0)
        cmds = commands(events)
        if seen:
            show_context("planner turn 1 context", seen[0][1])
        if not cmds:
            print("RESULT: no command reached the client")
            return
        print(f"  [linux client] REFUSES: {REFUSAL}")
        await ack(ws, cmds[0], ok=False, error=REFUSAL)
        events = await recv_events(ws, 3.0)
        cmds2 = commands(events)
        if len(seen) > 1:
            show_context("planner turn 2 feedback", seen[1][1])
        for c in cmds2:
            await ack(ws, c)
        if cmds2:
            await recv_events(ws, 2.0)
        print(f"RESULT: planner turns: {len(seen)}, session stopped: {bool(s.stopped)}")
        if len(seen) > 1 and cmds2:
            print("RESULT: refusal became feedback, planner retried, task finished")
        else:
            print("RESULT: BUG REPRODUCED - one refusal stopped the task")


asyncio.run(main())
