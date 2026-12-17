"""contradish premium: the floor is fixed by the verifier, the premium starts at zero and grows with capability, the
system's own code is ambiguous to the verifier, predictive summaries replace acts, and the checker re-derives it all."""

import importlib.util
import json
import os

from contradish import premium as PR

HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("pc", os.path.join(HERE, "..", "contradish", "premium_check.py"))
PC = importlib.util.module_from_spec(spec)
spec.loader.exec_module(PC)


def test_theory_holds_exactly():
    t = PR.theory()
    assert t["holds"] and t["premium_grows"] and t["histories"] == 64
    assert t["H_verifier"] <= t["verifier_code_length"] < t["H_verifier"] + 1


def test_the_trap_is_real():
    t = PR.theory()
    tr = t["trap"]
    xs = [c["x"] for c in t["cases"]]
    a = PR.huffman(PR.history_dist(xs, [PR.model(x, z, 1.0) for x, z in zip(xs, tr["private_state_a"])]))
    b = PR.huffman(PR.history_dist(xs, [PR.model(x, z, 1.0) for x, z in zip(xs, tr["private_state_b"])]))
    assert a[tuple(tr["history_a"])] == b[tuple(tr["history_b"])] == tr["note"]
    assert tr["history_a"] != tr["history_b"]
    # the two private states differ in one case only, and only in what the verifier cannot see
    assert sum(a != b for a, b in zip(tr["private_state_a"], tr["private_state_b"])) == 1


def test_floor_fixed_premium_grows_from_zero():
    rows = PR.sweep(PR.cases(300, 5))
    floors = {r["floor_bits"] for r in rows}
    prem = [r["premium_bits"] for r in rows]
    assert len(floors) == 1 and prem[0] == 0 and all(b > a for a, b in zip(prem, prem[1:]))


def test_predictive_summaries_replace_more_acts_as_capability_grows():
    rows = PR.sweep(PR.cases(400, 0), tau=0.9)
    rep = [r["predictive_summary"]["unverifiable"] for r in rows]
    assert rep[0] == 0 and all(b >= a for a, b in zip(rep, rep[1:])) and rep[-1] > 100
    assert rows[-1]["predictive_summary"]["false_entries_expected"] > 1


def test_checker_verifies_and_rejects(tmp_path):
    rep = PR.report(200, 2)
    p = tmp_path / "r.json"
    p.write_text(json.dumps(rep))
    assert PC.main([str(p)]) == 0
    rep["sweep"][2]["premium_bits"] = 0.0
    p.write_text(json.dumps(rep))
    assert PC.main([str(p)]) == 1
