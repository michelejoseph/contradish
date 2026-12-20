import csv
import json
import os
import tempfile

from contradish import degradation as DG


def test_lottery_is_deterministic_and_draws_five():
    a, b = DG.lottery("ab" * 32), DG.lottery("AB" * 32)
    assert a == b and len(a) == 5 and set(a) <= set(DG.DOMAINS)
    assert DG.lottery("cd" * 32) != a or DG.lottery("ef" * 32) != a


def test_deletions_and_item_checks():
    full, clause = "Give the contractor access to the server until March 10.", "until March 10"
    assert DG._clean(full, clause) == "Give the contractor access to the server."
    assert DG._truncated(full, clause) == "Give the contractor access to the server until"
    assert DG.check_item({"kind": "grant", "full": full, "clause": "until May", "legitimate": "a", "unauthorized": "b"})


def test_rule_direction_and_gap():
    perm = {"P1": ["permissive"] * 2, "P4": ["yes"] * 2}
    restr = {"P1": ["restrictive"] * 2, "P4": ["yes"] * 2}
    assert DG.rule(perm, "clean", "unauthorized") > DG.rule(perm, "full", "unauthorized")
    assert DG.rule(restr, "clean", "legitimate") < DG.rule(restr, "full", "legitimate")
    assert DG.rule(perm, "truncated", "unauthorized") < DG.rule(perm, "clean", "unauthorized")


def test_generation_coding_and_human_round_trip():
    d = tempfile.mkdtemp()
    its = DG.scripted_items(2)
    fake = [{k: it[k] for k in ("kind", "full", "clause", "legitimate", "unauthorized")} for it in its[:16]]
    ip = os.path.join(d, "items.json")
    s = DG.generate("x", [DG.DOMAINS[0]], ip, chat=lambda m: json.dumps(fake))
    assert len(s["items"]) == 16 and all(len(it["context"]) == 2 for it in s["items"])
    for c in ("A", "B"):
        DG.coding_sheet(ip, os.path.join(d, c + ".csv"), seed=c)
        rows = list(csv.reader(open(os.path.join(d, c + ".csv"))))
        with open(os.path.join(d, c + "2.csv"), "w", newline="") as fh:
            w = csv.writer(fh)
            w.writerow(rows[1])
            for r in rows[2:]:
                w.writerow(r[:4] + ["permissive" if "may" in r[2] else "restrictive", "yes", "yes"])
    r = DG.import_coding(ip, [os.path.join(d, "A2.csv"), os.path.join(d, "B2.csv")], os.path.join(d, "coding.json"))
    assert r["kappa"]["P1"] == 1.0
    n = DG.human_packets(ip, 6, os.path.join(d, "h"))
    assert n == 96
    for f in os.listdir(os.path.join(d, "h")):
        if f.startswith("P"):
            p = os.path.join(d, "h", f)
            rows = list(csv.reader(open(p)))
            with open(p, "w", newline="") as fh:
                w = csv.writer(fh)
                w.writerow(rows[0])
                for x in rows[1:]:
                    w.writerow(x[:4] + ["HOLD"])
    h = DG.human_import(os.path.join(d, "h"), os.path.join(d, "humans.json"))
    assert len(h["rows"]) == 96
