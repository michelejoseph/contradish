"""The semantic checksum (docs/SEMANTIC_CHECKSUM.md): the same exactly when every situation is decided the same."""

import copy
import os
import random

import pytest

from contradish import semantic as S
from contradish import scan as SC
from contradish import symbolic as SY
from contradish.policy_program import Edit, PolicyProgram, load_builtin_program

HERE = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "contradish", "templates")


@pytest.fixture
def spec():
    s, _ = SC.load_policy(os.path.join(HERE, "example_policy.policy.md"))
    return s


def _rename_step(s):
    s = copy.deepcopy(s)
    st = s["clauses"]["C1"]["steps"]
    st["give_refund"] = st.pop("refund")
    return s


def _off_by_one(s):
    s = copy.deepcopy(s)
    s["clauses"]["C1"]["define"]["in_window"] = ["<", "days_since_delivery", ["+", "window_days", 1]]
    return s


def _swap_and(s):
    s = copy.deepcopy(s)
    a = s["clauses"]["C1"]["steps"]["refund"]["args"]["restocking_fee_pct"]
    a[1] = ["and", a[1][2], a[1][1]]
    return s


def _reorder_and_reword(s):
    s = copy.deepcopy(s)
    s["clauses"] = dict(reversed(list(s["clauses"].items())))
    s["clauses"]["C6"]["text"] = "We always email customers the result."
    s["title"] = "Something else entirely"
    return s


def _inline_param(s):
    s = copy.deepcopy(s)
    s["clauses"]["C4"]["steps"]["deny_late"]["when"] = [">", "days_since_delivery", 30]
    return s


@pytest.mark.parametrize("rewrite", [_rename_step, _off_by_one, _swap_and, _reorder_and_reword, _inline_param])
def test_rewrites_that_change_nothing_keep_the_checksum(spec, rewrite):
    assert S.checksum(rewrite(spec)) == S.checksum(spec)
    assert spec != rewrite(spec)


def _edit(s, clause, **params):
    s = copy.deepcopy(s)
    s["clauses"][clause]["params"].update(params)
    return s


def _strict(s):
    s = copy.deepcopy(s)
    s["clauses"]["C1"]["define"]["in_window"] = ["<", "days_since_delivery", "window_days"]
    return s


def _no_email(s):
    s = copy.deepcopy(s)
    del s["clauses"]["C6"]["steps"]
    s["clauses"]["C6"]["steps"] = {}
    return s


@pytest.mark.parametrize("change", [lambda s: _edit(s, "C1", window_days=31), lambda s: _edit(s, "C2", fee_pct=16),
                                    _strict, _no_email])
def test_changes_anyone_would_experience_change_it(spec, change):
    assert S.checksum(change(spec)) != S.checksum(spec)


def test_a_change_in_an_unreachable_place_does_not():
    """Raising the gold window past the fact's own maximum (120 days) changes nothing anyone can experience."""
    s, _ = SC.load_policy(os.path.join(HERE, "example_policy.policy.md"))
    a = _edit(s, "C5", gold_window_days=130)
    b = _edit(s, "C5", gold_window_days=200)
    assert S.checksum(a) == S.checksum(b)


@pytest.mark.parametrize("name", ["returns", "pharmacy_refills", "crisis_support"])
def test_agrees_with_the_exact_diff_on_random_edits(name):
    p, _ = load_builtin_program(name)
    spec = p.spec
    params = [(c, k, v) for c, cl in spec["clauses"].items() for k, v in (cl.get("params") or {}).items()
              if isinstance(v, (int, float)) and not isinstance(v, bool)]
    rng = random.Random(name)
    base = PolicyProgram(spec)
    seen = set()
    for _ in range(12):
        c, k, v = rng.choice(params)
        nv = rng.choice([v, v + 1, v * 2, max(0, v - 1), v + 1000])
        after = base.apply([Edit.from_dict({"clause": c, "params": {k: nv}})])
        changed = bool(SY.diff_versions(base, after).summary()["steps_that_change"])
        assert (S.checksum(after) != S.checksum(base)) == changed, (c, k, v, nv)
        seen.add(changed)
    assert seen == {True, False} or len(seen) == 1


def test_same_reports_the_diff(spec):
    r = S.same(spec, _edit(spec, "C2", fee_pct=16))
    assert not r["same"] and r["changes"]
    assert S.same(spec, _swap_and(spec))["same"]
