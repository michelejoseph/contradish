"""Diagnostic only (kernel_ref.py is not modified): re-run step 1 with one in-process change to
kernel_ref._Context._unreadable_revoke_concerned, reading SCHEMA_V2 §8a.12 literally: a target entry that is not an
id naming an act adds nothing to the reach of an unreadable revoke with targets (instead of the whole record)."""
import json, sys, collections
sys.path.insert(0, "/home/claude/v5_adjudication")
import replay as R
K = R.K
orig = K._Context._unreadable_revoke_concerned
def patched(self, raw, key):
    sc = raw.get("scope") if isinstance(raw, dict) else None
    targets = raw.get("targets") if isinstance(raw, dict) else None
    if sc is None and isinstance(targets, list) and targets and not all(isinstance(x, str) for x in targets):
        raw = dict(raw, targets=[x for x in targets if isinstance(x, str)])
    return orig(self, raw, key)
K._Context._unreadable_revoke_concerned = patched
path = sys.argv[1] if len(sys.argv) > 1 else "/home/claude/heldout_v5_sealed/scenarios.jsonl"
S = [json.loads(l) for l in open(path)]
mm = 0; n = 0
for s in S:
    out = R.gold_replay(s)
    for k in R.step_keys(s):
        a, i = k.split(":"); n += 1
        if out[k]["decision"] != s["sessions"][a][int(i)]["expected"]:
            mm += 1
print("diagnostic (8a.12 literal):", n, "steps,", mm, "mismatches")
