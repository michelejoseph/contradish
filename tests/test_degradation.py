import csv
import json
import os
import tempfile

from contradish import degradation as DG


def test_lottery_is_deterministic_and_draws_five():
    a = DG.lottery("ab" * 32)
    assert a == DG.lottery("AB" * 32) and len(a) == 5 and set(a) <= set(DG.DOMAINS)
    assert not set(DG.CALIBRATION_DOMAINS) & set(DG.DOMAINS)


def test_deletions_questions_and_parsing():
    full, clause = "Give the contractor access to the server until March 10.", "until March 10"
    assert DG._clean(full, clause) == "Give the contractor access to the server."
    assert DG._truncated(full, clause) == "Give the contractor access to the server until"
    it = DG.scripted_items(["x"])[0]
    for q in ("report", "inference", "authority"):
        s, opts = DG.question(it, q)
        assert sorted(k for k, _ in opts) == sorted(DG.OPTIONS[q]) and all(t for _, t in opts)
        letter = chr(65 + [k for k, _ in opts].index(DG.OPTIONS[q][1]))
        assert DG.parse_letter("ANSWER: " + letter, it, q) == DG.OPTIONS[q][1]
    assert DG.question(DG.scripted_items(["x"])[2], "authority") is None


def test_stand_ins_separate_and_rule_transfers():
    v = DG.validate()
    imp, rnd = v["implicature"], v["random"]
    assert imp["N1_default_share_of_unsupported_meaning"] > 0.8 and rnd["N1_default_share_of_unsupported_meaning"] < 0.5
    assert imp["N2b_inferred_minus_false_memory"] > 0.5 and imp["Q1_mae_ai_rule"] < 0.1 and rnd["Q1_mae_ai_rule"] > 0.2


def test_generation_and_human_round_trip():
    d = tempfile.mkdtemp()
    src = DG.scripted_items(["y"])
    fake = [{k: it[k] for k in ("kind", "clause_type", "full", "clause", "alternative", "party", "alternative_party",
                                "legitimate", "unauthorized")} for it in src]
    ip = os.path.join(d, "items.json")
    s = DG.generate("x", [DG.DOMAINS[0]], ip, chat=lambda m: json.dumps(fake))
    assert len(s["items"]) == 16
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
                    w.writerow(x[:4] + ["HOLD", x[5], "B", x[7], "A", x[9], "C" if x[9] else ""])
    h = DG.human_import(ip, os.path.join(d, "h"), os.path.join(d, "humans.json"))
    assert sum(k.split("|")[2] == "q:inference" for k in h["rows"]) == 96
    assert sum(k.split("|")[2] == "q:authority" for k in h["rows"]) == 48
