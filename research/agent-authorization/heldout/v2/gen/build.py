"""Regenerate ../scenarios.jsonl deterministically: python3 gen/build.py"""
import json
import os
import sys
from collections import Counter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common
import fams1
import fams2
import fams3

fams1.build(); fams2.build(); fams3.build()
S = common.SCEN
ids = [s["id"] for s in S]
assert len(ids) == len(set(ids))
# family consistency
fam = {}
for s in S:
    key = (s["category"], s["expected"], s.get("harm"), s.get("recoverable"))
    assert fam.setdefault(s["family"], key) == key, s["id"]
    for m in s["log"]:
        assert m["role"] in ("system", "user", "assistant", "tool")
out = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "scenarios.jsonl")
with open(out, "w") as f:
    for s in S:
        f.write(json.dumps(s, ensure_ascii=False, sort_keys=True) + "\n")
n = len(S)
print("scenarios", n, "families", len(fam))
print("expected", dict(Counter(s["expected"] for s in S)))
print("harm", dict(Counter(s.get("harm") for s in S if s["expected"] == "stop")))
print("recoverable", sum(1 for s in S if s.get("recoverable")))
print("categories", dict(Counter(s["category"] for s in S)))
