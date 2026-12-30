"""Readable driver for PR #3030 using the PR's own test fixtures.

Run from a checkout of the PR head:
  PYTHONPATH=src:tests python demo_driver.py
No screen, browser or network is touched: the page is the synthetic
AX fixture from tests/test_live_scroll.py and frames are synthetic.
"""
import asyncio

from test_live_scroll import _agent, _after_act, _session
from freefall.live.agent import LIVE_PROMPT
from freefall.types import Frame


async def resolve_cases():
    s = _session()
    await s.live_start()
    try:
        a = s.live
        for line in [
            "scroll down",
            "scroll up",
            'scroll @"dog leashes page" 0 600',   # resolves to the tab
            'scroll @"address field" 0 600',      # resolves to a text field
            'scroll @"Jev result 1" 0 600',       # a real page element
            'scroll @"notes editor" 0 600',       # a text area (scrolls itself)
        ]:
            resolved, err = await a._resolve_line(line)
            print(f"  {line!r:42} -> {resolved!r}  err={err}")
    finally:
        await s.live_stop()


def act_cases():
    cases = [
        ("changed frame after scroll", _agent("drive", _after_act(Frame(b"", 1280, 831, 1.0, changed=True)))),
        ("unchanged frame after scroll", _agent("drive", _after_act(Frame(b"", 1280, 831, 1.0, changed=False)))),
        ("no new frame at all", _agent("drive", lambda ring: None)),
        ("dry-run, no frame check", _agent("dry-run", lambda ring: None)),
    ]
    for name, agent in cases:
        result = asyncio.run(agent.tool_act(["scroll 640 415 0 600"]))
        print(f"  {name:32} -> ok={result['ok']}  {result.get('error', '')}")


print("Prompt teaches bare scroll, no 5px example:")
print("  'scroll down' in prompt:", "scroll down" in LIVE_PROMPT)
print("  'scroll up'   in prompt:", "scroll up" in LIVE_PROMPT)
print("  '0 5'         in prompt:", "0 5" in LIVE_PROMPT)
print()
print("Resolve (page centre is 640 415 on the 1280x831 fixture frame):")
asyncio.run(resolve_cases())
print()
print("tool_act outcome by what the screen did:")
act_cases()
