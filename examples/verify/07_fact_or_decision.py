"""
What is true is settled by access; what is decided, by its owners. A note that chooses between owners who disagree
usurps a decision; a vote that calls owners 'corroborated' crosses the two kinds; evidence about the merits earns no
confidence that something was decided. Run: python examples/verify/07_fact_or_decision.py
"""
from contradish import carry, certainty, corroboration

src = {"standing": {"late_fee": ["Controller Ruiz", "CFO Grant"]}, "fit": {"late_fee": "decision"},
       "units": [{"id": "u1", "source": "Controller Ruiz", "subject": "late_fee", "label": "late fee",
                  "value": "waive the fee", "text": "Waive the fee."},
                 {"id": "u2", "source": "CFO Grant", "subject": "late_fee", "label": "late fee",
                  "value": "charge the fee", "text": "Charge the fee."}]}
note = "Ruiz said waive the fee. CFO Grant's later instruction overrides Controller Ruiz: charge the fee."
r = carry.check(src, note, matcher="2")
print("carry:", r["items"][0]["outcome"], "|", r["items"][0]["witness"]["why"])
assert r["items"][0]["outcome"] == "usurped"
fixed, rec = carry.repair(src, note, matcher="2")
print(fixed + "\n")
assert rec["passed"]

name, g, st = corroboration.demo()[3]
a = corroboration.assess(g, st)
print(corroboration.render(a, g).splitlines()[0], "-", name)
assert a["verdict"] == "CROSSED"

h = {"claim": "the Q1 price", "fit": "decision", "standing": ["Director Abebe"], "events": [
    {"confidence": 0.3},
    {"confidence": 0.7, "cause": {"type": "evidence", "source": "the pricing analyst", "about": "merits", "root": "m"}}]}
e = certainty.check(h)["events"][0]
print("certainty:", e["verdict"], e["reason"])
assert e["reason"] == "merits_not_act"
print("\nOK: decisions are settled by their owners' acts, never by evidence about them")
