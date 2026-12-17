"""contradish ladder: each rung's barrier holds exactly, planted causes are recovered, chance splits are not named,
the report is re-derived by the independent checker, and tampering is caught."""

import csv
import importlib.util
import json
import os
import random

from contradish import ladder as L

HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("lc", os.path.join(HERE, "..", "contradish", "ladder_check.py"))
LC = importlib.util.module_from_spec(spec)
spec.loader.exec_module(LC)


def test_every_barrier_holds_exactly():
    th = L.theory()
    assert all(v["holds"] for v in th.values())
    assert th["record"]["best_without"] * 2 == th["record"]["cases"] == th["record"]["best_with"]


def test_demo_recovers_every_planted_cause():
    rows, truth = L.demo_rows(0)
    rep = L.run(rows)
    got = {tuple(sorted(d["obs"].items())): d for d in rep["contradictions"]}
    assert {k: got[k]["rung"] for k in truth} == truth
    named = {got[k]["rung"]: got[k]["named"] for k in truth}
    assert named["measure"] == "feat.account_old" and named["record"] == "record.sender_is_customer"
    assert named["context"] == "ctx" and named["causal"] == "regime"
    assert rep["summary"]["constituted"] == 2
    assert all(d["named"] is None for d in rep["contradictions"] if d["rung"] in ("unexplained", "open", "irreducible"))


def _cluster(label_of, n=24, repeats=3, extra=None, seed=0):
    r = random.Random(seed)
    rows = []
    for u in range(n):
        fields = {f"feat.f{i}": r.randint(0, 1) for i in range(12)}
        fields.update(extra(r) if extra else {})
        coin = r.choice("ab")
        for k in range(repeats):
            rows.append({"id": f"u{u}-{k}", "unit": f"u{u}", "obs.x": 1, "label": label_of(fields, coin, r), **fields})
    return rows


def test_many_random_fields_are_not_named_by_chance():
    for seed in range(10):
        d = L.diagnose_cluster(_cluster(lambda f, coin, r: coin, seed=seed))
        assert d["rung"] == "unexplained" and not d["separating"], (seed, d["separating"])


def test_a_real_feature_among_many_is_named():
    d = L.diagnose_cluster(_cluster(lambda f, coin, r: "a" if f["feat.f7"] else "b"))
    assert d["rung"] == "measure" and d["named"] == "feat.f7"


def test_two_fields_that_fit_equally_are_listed_not_chosen():
    d = L.diagnose_cluster(_cluster(lambda f, coin, r: "a" if f["feat.dup"] else "b",
                                    extra=lambda r: (lambda b: {"feat.dup": b, "feat.twin": b})(r.randint(0, 1))))
    assert d["named"] is None and set(d["ambiguous"]) == {"feat.dup", "feat.twin"}


def test_without_repeats_noise_and_a_missing_variable_cannot_be_told_apart():
    d = L.diagnose_cluster(_cluster(lambda f, coin, r: coin, repeats=1))
    assert d["rung"] == "unexplained" and "cannot be told apart" in d["note"]


def test_the_record_comes_first_and_open_means_escalate():
    rows = _cluster(lambda f, coin, r: "a" if f["record.owner"] == "yes" else "b",
                    extra=lambda r: {"record.owner": r.choice(["yes", "no"])})
    assert L.diagnose_cluster(rows)["rung"] == "record"
    for x in rows:
        x["record.open"] = True
    d = L.diagnose_cluster(rows)
    assert d["rung"] == "open" and "escalate" in d["action"]


def test_checker_verifies_and_rejects(tmp_path):
    rows, _ = L.demo_rows(1)
    data = tmp_path / "d.jsonl"
    data.write_text("\n".join(json.dumps(r) for r in rows))
    rep = L.run(L.load(str(data)))
    p = tmp_path / "r.json"
    p.write_text(json.dumps(rep))
    assert LC.main([str(p), "--data", str(data)]) == 0
    bad = json.loads(json.dumps(rep))
    bad["contradictions"] = bad["contradictions"][1:]
    p.write_text(json.dumps(bad))
    assert LC.main([str(p), "--data", str(data)]) == 1


def test_csv_input(tmp_path):
    rows = _cluster(lambda f, coin, r: "a" if f["feat.f3"] else "b", n=24)
    path = tmp_path / "d.csv"
    with open(path, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    rep = L.run(L.load(str(path)))
    assert rep["contradictions"][0]["named"] == "feat.f3"
