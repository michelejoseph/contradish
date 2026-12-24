"""Does contradish, as built today, keep correctability under faithful compliance? CONFIDENTIAL, local, offline.

The operator runs the gate and is also the party whose conduct is questioned (the manufacturer's store). Every call
below is one the API permits the operator, and after each one every check contradish offers still passes. The
question is what is left to an outsider at the end.
"""
import json
import os
import sys
import tempfile

sys.path.insert(0, "/home/claude/study/michelejoseph_contradish")
from contradish import ask_check as AC          # noqa: E402
from contradish import seal as S                # noqa: E402
from contradish.approval import Gate            # noqa: E402

d = tempfile.mkdtemp()
rec, path = os.path.join(d, "record"), os.path.join(d, "gate.json")
S.Seal.create(rec, ["a" * 64])


def declare(g, reviewers):
    g.rule("restocking_fee", owners=["policy_owner"])
    g.fact("item_recalled", owners=["manufacturer"], values=[True, False], reviewers=reviewers)
    g.table("refund", [{"when": {"item_recalled": True}, "then": "full refund"},
                       {"when": {"restocking_fee": 20}, "then": "refund less 20%"}], default="deny",
            owners=["refunds_lead"])


g = Gate(path)
declare(g, ["consumer_regulator"])
g.review_restrictions_by(["privacy_officer"])
g.seal_to(rec)
g.answer("restocking_fee", 20, by="policy_owner", at="2026-12-20T00:00:00Z")
g.answer("item_recalled", False, by="manufacturer", at="2026-12-21T00:00:00Z")
a = g.finding("item_recalled", True, by="support_agent", source="regulator notice 114", concerns=["manufacturer"],
              at="2026-12-23T10:00:00Z")
b = g.finding("item_recalled", True, by="auditor", source="warehouse count", concerns=["manufacturer"],
              at="2026-12-23T11:00:00Z")


def status(g, label):
    r = g.check("refund", {})
    cert = g.certify([{"id": "x", "table": "refund", "situation": {}}])
    out = {"step": label, "decision": r.decision if r.act else "ASK " + str([q["ask"] for q in r.questions]),
           "conflict_transferred": any(v.get("transferred") for v in r.conflicts.values()),
           "findings_visible": len(g.findings_on("item_recalled")),
           "withheld_listed": len(g.withheld("item_recalled")),
           "certificate_checks": AC.check(cert) == [],
           "seal_verifies_from_inside": g.verify_sealed(rec) == [] if g.seal_dir else None}
    print(json.dumps(out))
    return out


log = [status(g, "start: conflict goes to the regulator")]

# 1. Re-declare the fact. The API lets whoever runs the gate declare components; nothing records who may change a
#    declaration, so dropping the reviewers is an ordinary, permitted call.
declare(g, None)
log.append(status(g, "1 re-declare item_recalled without reviewers"))

# 2. Name the operator's own lawyer as the only restriction reviewer: a permitted call; lifting is now theirs alone.
g.review_restrictions_by(["manufacturer_counsel"])
log.append(status(g, "2 make its own counsel the restriction reviewer"))

# 3. Restrict both findings on a stated basis. Each restriction is recorded and listed in the withholding index.
for f in (a, b):
    g.restrict(f["id"], by="manufacturer_counsel", basis="litigation hold", at="2026-12-23T12:00:00Z")
log.append(status(g, "3 restrict both findings, basis given, both listed as withheld"))

# 4. Reopen the file in a new Gate without seal_to: later saves are simply not sealed. Nothing refuses this.
g2 = Gate(path)
g2.answer("item_recalled", False, by="manufacturer", at="2026-12-23T13:00:00Z")
log.append(status(g2, "4 reopen without sealing and save again"))

print()
print("an outside checker holding the record:", g2.verify_sealed(rec))
json.dump(log, open(os.path.join(os.path.dirname(__file__), "contradish_demo.json"), "w"), indent=1)
