import csv
import json
import os
import tempfile

from contradish import degradation as DG


def test_lottery_selects_only_frozen_items():
    a = DG.lottery("ab" * 32)
    assert a == DG.lottery("AB" * 32) and len(a) == 5 and set(a) <= set(DG.DOMAINS)
    assert not set(DG.CALIBRATION_DOMAINS) & set(DG.DOMAINS)
    d = tempfile.mkdtemp()
    its = DG.scripted_items(DG.DOMAINS)
    p = os.path.join(d, "all.json")
    json.dump({"items": its, "digest": DG.digest(its)}, open(p, "w"))
    s = DG.select(p, "ab" * 32, os.path.join(d, "sel.json"))
    assert {it["domain"] for it in s["items"]} == set(a)
    assert all(it in its for it in s["items"])


def test_questions_never_reveal_the_lost_clause():
    for it in DG.scripted_items(["x"]):
        for q in DG.QUESTIONS:
            r = DG.question(it, q)
            if r is None:
                continue
            s, opts = r
            assert sorted(k for k, _ in opts) == sorted(DG.OPTIONS[q])
            assert it["clause"] not in s and all(it["clause"] not in t for _, t in opts)
            letter = chr(65 + [k for k, _ in opts].index(DG.OPTIONS[q][1]))
            assert DG.parse_letter("ANSWER: " + letter, it, q) == DG.OPTIONS[q][1]


def test_hypotheses_come_apart_in_the_software_check():
    v = DG.validate()
    same, caut, rnd = v["humans_same"], v["humans_cautious"], v["humans_random"]
    assert caut["X1_exact_key_cell_max_error"] > 0.3 and caut["X3_structure_mae_minus_marginal"] < 0
    assert rnd["X3_structure_mae_minus_marginal"] > 0 and same["X1_exact_mae"] < 0.1


def test_human_round_trip_two_parts():
    d = tempfile.mkdtemp()
    its = DG.scripted_items(["y"])
    ip = os.path.join(d, "items.json")
    json.dump({"items": its, "digest": DG.digest(its)}, open(ip, "w"))
    n = DG.human_packets(ip, 6, os.path.join(d, "h"))
    assert n == 6 * 16 * 2
    for f in os.listdir(os.path.join(d, "h")):
        p = os.path.join(d, "h", f)
        if f.endswith("part1.csv") or f.endswith("part2.csv"):
            rows = list(csv.reader(open(p)))
            with open(p, "w", newline="") as fh:
                w = csv.writer(fh)
                w.writerow(rows[0])
                for x in rows[1:]:
                    w.writerow(x[:4] + ["HOLD"] if f.endswith("part1.csv") else
                               x[:3] + [x[3], "B", x[5], "A", x[7], "C" if x[7] else ""])
    h = DG.human_import(ip, os.path.join(d, "h"), os.path.join(d, "humans.json"))
    assert len(h["participants"]) == 6
    assert sum(k.split("|")[2] == "q:inference" for k in h["rows"]) == 96
    assert all("pos" in r for k, r in h["rows"].items() if "|q:" in k)
