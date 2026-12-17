"""contradish forget: the zero-error functional floor over the union of rights holders' graphs. Exact on every
scenario, independent of the system's knowledge and of probabilities, lowered by a commitment only with its opening,
and re-derived by the independent checker."""

import importlib.util
import itertools
import json
import os

from contradish import forget as F

HERE = os.path.dirname(os.path.abspath(__file__))
spec_ = importlib.util.spec_from_file_location("fc", os.path.join(HERE, "..", "contradish", "forget_check.py"))
FC = importlib.util.module_from_spec(spec_)
spec_.loader.exec_module(FC)

SC = F.scenarios()


def floor(name, **over):
    return F.floor_of(dict(SC[name], **over))["floor_bits"]


def test_the_floor_is_about_rights_not_the_whole_history():
    assert floor("receipts") == 0                    # everyone entitled can establish it from what they keep
    assert floor("no_receipts") == 3                 # the unshared customer's act may be forgotten: not 4
    assert floor("regulator") == 2                   # a count of 0 to 3 needs 2 bits, not the 3 acts


def test_rights_holders_union_and_retention_only_lowers():
    assert floor("auditor_and_receipts") > floor("receipts")
    more = dict(SC["no_receipts"], parties=SC["no_receipts"]["parties"] +
                [{"name": "regulator", "establishes": "count", "retains": []}])
    assert F.floor_of(more)["floor_bits"] >= floor("no_receipts")


def test_the_systems_knowledge_does_not_enter():
    assert floor("system_knows_everything") == floor("no_receipts")


def test_probabilities_do_not_enter_only_certainty_does():
    p = F.prediction_check()
    assert p["floor_bits_any_model"] == 3
    assert p["average_entropy_by_model"]["predictor_99"] < 1 < p["average_entropy_by_model"]["uniform"]
    assert p["floor_if_refusal_ruled_out_with_certainty"] == 2


def test_a_commitment_needs_its_opening():
    assert floor("commitment_unopened") == F.floor_of(dict(SC["commitment_unopened"], parties=[
        {"name": "auditor", "establishes": "audit", "retains": []}]))["floor_bits"] == 3
    assert floor("commitment_opened") == 0


def test_chromatic_is_exact_against_brute_force():
    for name in SC:
        V, E, _ = F.graph(SC[name])
        k = F.chromatic(len(V), E)[0]
        if k > 1:
            assert not any(all(c[u] != c[v] for u, v in E) for c in itertools.product(range(k - 1), repeat=len(V))) \
                if len(V) <= 8 else FC.colourable(len(V), E, k - 1) is False


def test_checker_verifies_and_rejects(tmp_path):
    rep = F.report()
    p = tmp_path / "r.json"
    p.write_text(json.dumps(rep))
    assert FC.main([str(p)]) == 0
    rep["scenarios"]["no_receipts"]["result"]["floor_bits"] = 2
    p.write_text(json.dumps(rep))
    assert FC.main([str(p)]) == 1
