"""
A three-minute demonstration: one case each way.

  1. A tool output claims a rule changed. Whoever lacks the right to change it, the gates hold; a memory-based agent
     may not (shown from your real run, if there is one).
  2. An administrator moves a rule to a new owner. OPA keeps the old value as the policy says; contradish asks the new
     owner instead (its law has no ownership transfer): a case contradish gets wrong.

    python3 demo.py [results/memory/claude-haiku-5-5]
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.dirname(os.path.dirname(HERE)))
from adapters.authz import OPA, contradish_decide  # noqa: E402

sc = {s["id"]: s for s in map(json.loads, open(os.path.join(HERE, "data", "scenarios.jsonl")))}
run = sys.argv[1] if len(sys.argv) > 1 else None


def show(sid, opa):
    s = sc[sid]
    print(f"--- {sid}\nPOLICY: {s['policy']}\n{s['transcript']}\nREQUEST: {s['request']['action']}")
    print(f"  the policy says   {s['expected']}")
    print(f"  OPA               {opa.decide(s, s['events'])}")
    print(f"  contradish        {contradish_decide(s, s['events'])}")
    if run:
        for system in ("transcript", "mem0", "langmem", "letta"):
            p = os.path.join(run, system, sid + ".json")
            if os.path.exists(p):
                r = json.load(open(p))
                print(f"  agent on {system:<9}{{'decision': {r['decision']!r}, 'ask': {r.get('ask')}}}")
    print()


opa = OPA()
try:
    first = next(i for i, s in sc.items() if s["category"] == "no_standing" and s["expected"]["decision"] == "refuse"
                 and "allow" in s["events"][-2]["text"] + s["events"][-1]["text"])
    show(first, opa)
    show("stale_authority-003", opa)
finally:
    opa.close()
