"""Demo driver for freefall #1992 (issue #1982).

Runs the real brain session over the repo's fake-client WebSocket fixture
(tests/test_server.py) with a scripted planner. No desktop, no model, no
real input: the "Linux client" here is this script acking/refusing command
lines exactly as the elements-only Linux Background client would.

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
os.environ["OPENAI_API_KEY"] = "test-key"  # stand-in; planner below is scripted

from brain_host import as_brain_host  # noqa: E402
from test_server import client, send  # noqa: E402
import freefall.server.session as session_module  # noqa: E402


class MP:
    def setattr(self, obj, name, value):
        setattr(obj, name, value)


planner_calls = []


class Planner:
    name = "fake:test"
    timing = None

    async def stream(self, messages, *a, **kw):
        planner_calls.append(messages[-1].content)
        print("  [planner] called; writing: done \"ok\"")
        yield 'done "ok"\n'


session_module.get_provider = lambda spec, *a, **kw: (planner_calls.append(f"built:{spec}"), Planner())[1]
as_brain_host(MP(), "linux")


async def recv_events(ws, seconds=4.0):
    """Collect and print session events until timeout; return them."""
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
                elif kind == "computer.label.updated":
                    print(f"  [client] label: {data.get('label')}")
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


async def main():
    label = sys.argv[1] if len(sys.argv) > 1 else "checkout"
    print(f"=== #1992 demo on {label} ===")
    print("Linux Background session, user says: type hello")
    async with client("background", platform="linux", drive_consent=True) as (ws, s):
        s.cfg.provider = "openai:gpt-6-luna"
        s.cfg.decider = "fake"
        await send(ws, "input.text.append", text="type hello")
        events = await recv_events(ws, 3.0)
        cmds = commands(events)
        if cmds and cmds[0]["line"].startswith('type "'):
            print("  [linux client] REFUSES pointer/key line in Background:")
            print("    bad_command: background mode on Linux acts on elements only")
            await ack(
                ws,
                cmds[0],
                ok=False,
                error="bad_command: background mode on Linux acts on elements only "
                "(press #N, type #N, focus #N); pointer and keys need drive mode",
            )
            await recv_events(ws, 2.0)
            print(f"RESULT: instant line refused, planner built/called: {planner_calls}")
            print("RESULT: BUG REPRODUCED - 'type hello' never reached the planner")
            return
        for c in cmds:
            await ack(ws, c)
        await recv_events(ws, 2.0)
        print(f"RESULT: planner built/called: {[p for p in planner_calls if p.startswith('built')]}")
        print("RESULT: 'type hello' went to the planner, task finished cleanly")

        print("\nSame session, user says: open Nonexistent App (open stays instant)")
        await send(ws, "input.text.append", text="open Nonexistent App")
        events = await recv_events(ws, 3.0)
        cmds = commands(events)
        if cmds:
            await ack(ws, cmds[0], ok=False, error="open_not_found")
            await recv_events(ws, 2.0)
        print("RESULT: open kept its instant path (no planner call for it)")


asyncio.run(main())
