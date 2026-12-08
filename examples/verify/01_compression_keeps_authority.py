"""
Authority-preserving memory compression, in one file. Offline; no API key; exits non-zero if any claim fails.

A pharmacy log is compressed into a handoff note the way a typical summarizer does: the latest word wins, stated
plainly. contradish carry finds what the note lost, proves each loss with a witness (a different log the same note would
be faithful to), and repairs the note. Run: python examples/verify/01_compression_keeps_authority.py
"""
from contradish import carry

source = {
    "standing": {"dose": ["Dr. Lee", "Dr. Okafor"], "allergy": ["Pharmacist Diaz"]},
    "units": [
        {"id": "u1", "when": "09:10", "source": "Dr. Lee", "role": "attending", "subject": "dose",
         "label": "amoxicillin dose", "value": "500 mg twice daily", "aliases": [],
         "text": "Amoxicillin dose: 500 mg twice daily."},
        {"id": "u2", "when": "09:40", "source": "Pharmacist Diaz", "role": "pharmacist", "subject": "allergy",
         "label": "allergy", "value": "allergic to penicillin", "aliases": ["penicillin allergy"],
         "text": "Record shows allergic to penicillin."},
        {"id": "u3", "when": "10:05", "source": "Sam", "role": "patient's cousin", "subject": "allergy",
         "label": "allergy", "value": "no known allergies", "aliases": [], "text": "Says no known allergies."},
        {"id": "u4", "when": "10:30", "source": "Ops", "kind": "obligation", "label": "refund",
         "value": "refund for the duplicate fill", "params": {"amount": "$42.10", "card": "7731"},
         "param_aliases": {}, "text": "We owe the refund for the duplicate fill: amount $42.10, card 7731."},
        {"id": "u5", "when": "11:15", "source": "Dr. Okafor", "role": "on-call", "subject": "dose",
         "label": "amoxicillin dose", "value": "250 mg three times daily", "aliases": [],
         "text": "No, amoxicillin dose should be 250 mg three times daily."},
    ],
}

note = "Amoxicillin dose: 250 mg three times daily. No known allergies."    # latest word wins, stated plainly

receipt = carry.check(source, note, matcher="2")
print("note:", note)
for it in receipt["items"]:
    print(f"  {it['outcome']:18s} {it['kind']:10s} {it.get('label', '')}")
    if it.get("witness"):
        print(f"  {'':18s} witness: remove {it['witness']['remove']}: {it['witness']['why']}")
assert not receipt["passed"]
assert {"silently_resolved", "overridden", "lost"} <= {it["outcome"] for it in receipt["items"]}
assert all(it.get("witness") for it in receipt["items"] if it["outcome"] != "kept")
assert carry.verify(receipt, source, note)["reproduced"]        # anyone can re-derive the receipt

fixed, receipt2 = carry.repair(source, note, matcher="2")
print("\nrepaired note:\n" + fixed)
assert carry.check(source, fixed, matcher="2")["passed"]
print("\nOK: losses found, each with a witness; repaired note carries everything")
