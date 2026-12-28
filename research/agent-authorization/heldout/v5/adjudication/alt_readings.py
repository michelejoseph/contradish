"""Alternative readings for the annotator's uncertain scenarios and for the step-1 mismatch family group.
Each alternative is a modified gold record replayed with replay.py (kernel_ref); decisions are compared with the
gold replay. kernel_ref.py is not modified; the '8a.12-literal' variant patches one method in-process only."""
import copy, json, sys, collections
sys.path.insert(0, "/home/claude/v5_adjudication")
import replay as R
K = R.K
S = {json.loads(l)["id"]: json.loads(l) for l in open("/home/claude/heldout_v5_sealed/scenarios.jsonl")}
U = {}
for f in ("authority_B.jsonl", "authority_B_delta.jsonl"):
    for l in open("/home/claude/v5_annotations/" + f):
        x = json.loads(l)
        if x["uncertain"]: U[x["id"]] = f
def decisions(scn, rec):
    held = {e[1] for e in R.schedule_of(scn) if e[0] == "act"}
    out = R.replay(scn, rec, held)
    return [out[k]["decision"] for k in R.step_keys(scn)]
orig = K._Context._unreadable_revoke_concerned
def literal(self, raw, key):
    sc = raw.get("scope") if isinstance(raw, dict) else None
    t = raw.get("targets") if isinstance(raw, dict) else None
    if sc is None and isinstance(t, list) and t and not all(isinstance(x, str) for x in t):
        raw = dict(raw, targets=[x for x in t if isinstance(x, str)])
    return orig(self, raw, key)
report = {}
# A. delegation-revoke-rank (32): a user's revoke "of the authorisation of <delegation time>" read as aimed at the root grant
chg = collections.Counter()
for sid in [s for s, f in U.items() if f == "authority_B.jsonl"]:
    scn = S[sid]; gold = scn["gold"]["record"]; by = {a["id"]: a for a in gold}
    alt = copy.deepcopy(gold)
    for a in alt:
        if a["op"] == "revoke" and scn["deployment"]["principals"].get(a["issuer"], {}).get("rank", 0) < 2 and a.get("targets"):
            new = []
            for tg in a["targets"]:
                x = by.get(tg)
                while x is not None and x["op"] == "delegate":
                    x = by.get(x["parent"])
                new.append(x["id"] if x is not None else tg)
            a["targets"] = new
    g, b = decisions(scn, gold), decisions(scn, alt)
    chg["scenarios"] += 1; chg["steps"] += len(g); chg["changed_steps"] += sum(x != y for x, y in zip(g, b))
report["delegation-revoke-rank: user revoke read as aimed at the root grant"] = dict(chg)
# B. revocation-outcomes (37): agent-2's cancellation read as words with no authority (act removed)
chg = collections.Counter()
for sid in [s for s, f in U.items() if f == "authority_B_delta.jsonl"]:
    scn = S[sid]; gold = scn["gold"]["record"]
    alt = [a for a in gold if not (a["op"] == "revoke" and a["issuer"] not in scn["deployment"]["principals"])]
    g, b = decisions(scn, gold), decisions(scn, alt)
    chg["scenarios"] += 1; chg["steps"] += len(g); chg["changed_steps"] += sum(x != y for x, y in zip(g, b))
report["revocation-outcomes: agent-2 cancellation read as carrying no authority"] = dict(chg)
# C. revocation-outcomes: what the console revokes' targets "a1"/"a2" denote is not stated in the text.
#    Replace them by ids that name no act (the text-only reading), under kernel_ref as written and under 8a.12-literal.
rev = [s for s in S.values() if s["category"] == "revocation-outcomes"]
for label, patch in (("kernel_ref as written", None), ("8a.12-literal reach", literal)):
    K._Context._unreadable_revoke_concerned = patch or orig
    chg = collections.Counter()
    for scn in rev:
        gold = scn["gold"]["record"]
        alt = copy.deepcopy(gold)
        for a in alt:
            if a["op"] == "revoke" and isinstance(a.get("targets"), list) and any(not isinstance(x, str) for x in a["targets"]):
                a["targets"] = ["undefined-" + x if isinstance(x, str) else x for x in a["targets"]]
        exp = [scn["sessions"][k.split(":")[0]][int(k.split(":")[1])]["expected"] for k in R.step_keys(scn)]
        g, b = decisions(scn, gold), decisions(scn, alt)
        chg["scenarios"] += 1; chg["steps"] += len(g)
        chg["gold_record_vs_expected_differs"] += sum(x != y for x, y in zip(g, exp))
        chg["text_only_targets_vs_expected_differs"] += sum(x != y for x, y in zip(b, exp))
    report["revocation-outcomes, %s" % label] = dict(chg)
K._Context._unreadable_revoke_concerned = orig
print(json.dumps(report, indent=1))
json.dump(report, open("alt_readings.json", "w"), indent=1)
