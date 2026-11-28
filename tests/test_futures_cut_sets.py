"""Every future: revocations of three or more grants at once are checked when together they cut every chain of an
authority (1.70). Before 1.70 only single and pair revocations were checked, so this change was certified SAFE."""
import copy
import importlib.util
import json
import os

import pytest

import contradish.transform as TR
from contradish.memory_compiler import compile_memory
from contradish.transform import check_transform

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
T = os.path.join(HERE, "contradish", "templates")
POLICY = os.path.join(T, "memory_policy.json")
DAY = "2026-09-30"
_s = importlib.util.spec_from_file_location("mc_cut", os.path.join(HERE, "contradish", "memory_check.py"))
MC = importlib.util.module_from_spec(_s)
_s.loader.exec_module(MC)


def _one(g):
    return {"links": [{"id": g, "issuer": "pharmacy_owner"}], "from": DAY, "until": "2026-10-10"}


@pytest.fixture(scope="module")
def pair():
    with open(os.path.join(T, "memory_history.json")) as f:
        m = compile_memory(POLICY, json.load(f), "agent", DAY)["memory"]
    before = copy.deepcopy(m)
    before["authority"]["agent_may_dispense"]["chains"] = [_one("G3"), _one("G4"), _one("G5")]
    after = copy.deepcopy(before)       # a summary that keeps the authority even after all three grants go
    after["authority"]["agent_may_dispense"]["chains"].append({"links": [], "from": DAY, "until": "2026-10-10"})
    return before, after


def test_triple_revocation_is_found(pair):
    v = check_transform(POLICY, *pair, DAY)
    assert v["verdict"] == "UNSAFE" and list(v["violations_by_kind"]) == ["authority_expansion"]
    assert "G3" in v["counterexamples"][0]["future"] and "G5" in v["counterexamples"][0]["future"]
    assert MC.check_verdict(v)["verdict"] == "VERIFIED"


def test_singles_and_pairs_alone_miss_it(pair, monkeypatch):
    monkeypatch.setattr(TR, "_cut_sets", lambda memories: [])
    assert check_transform(POLICY, *pair, DAY)["verdict"] == "SAFE"


def test_cut_sets_are_minimal_and_agree_with_the_checker(pair):
    chains = [{"links": [{"id": "a", "issuer": "x"}, {"id": "b", "issuer": "y"}]}, {"links": [{"id": "c", "issuer": "x"}]}]
    mem = {"authority": {"k": {"chains": chains}}}
    assert TR._cut_sets([mem]) == MC._cut_sets([mem]) == [("a", "c"), ("b", "c")] + [("a", "b", "c")]
    assert TR._cut_sets(list(pair)) == MC._cut_sets(list(pair))


def test_old_verdicts_still_verify_with_a_note(pair, monkeypatch):
    monkeypatch.setattr(TR, "_cut_sets", lambda memories: [])
    v = check_transform(POLICY, *pair, DAY)
    r = MC.check_verdict(v)
    assert r["verdict"] == "VERIFIED" and any("before 1.70" in n for n in r["notes"])
