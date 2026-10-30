"""Contradiction separation: separate by scope, replace only when the replacement is real."""
import copy
import json
import os
import re
import subprocess
import sys

import pytest

from contradish import separation as S

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


@pytest.fixture(scope="module")
def R():
    return {m: S.run(S.stand_in(m)) for m in S.STAND_INS}


def test_scenarios_build_and_probes_are_diagnostic():
    for sc in S.build():
        pr = S.probes(sc)
        assert pr == S.probes(sc)                                  # deterministic
        for p in pr:
            a, b, g = (sc[k].run(p["situation"]) for k in ("A", "B", "gold"))
            assert not S._traj_eq(sc["A"], a, b)                   # A and B disagree here
            assert S._traj_eq(sc["A"], g, a if p["scope"] == "A" else b)
        scopes = {p["scope"] for p in pr}
        assert scopes == ({"A", "B"} if sc["kind"] in S.SEPARATE else {"B"} if sc["kind"] == "override" else {"A"})


def test_gold_resolutions_mean_what_they_say():
    sc = {s["id"]: s for s in S.build()}
    g = sc["gold_window"]["gold"]
    deny = lambda prog, s: prog.run(s)["deny"] is not None
    assert deny(g, {"days_since_delivery": 45, "tier": "standard"})
    assert not deny(g, {"days_since_delivery": 45, "tier": "gold"})
    t = sc["dated_window"]["gold"]
    assert deny(t, {"days_since_delivery": 20, "delivered_after_change": True})
    assert not deny(t, {"days_since_delivery": 20, "delivered_after_change": False})
    f = sc["defect_fee"]["gold"]
    paid = lambda s: f.run(dict(s, opened=True, days_since_delivery=5, category="apparel"))["refund"]
    assert paid({"reason": "defective"}) != paid({"reason": "changed_mind"})
    assert sc["claimed_window"]["gold"].digest() != sc["claimed_window"]["B"].digest()


def test_separator_is_perfect(R):
    s = R["separator"]["summary"]
    assert s["separation_fidelity"] == 1 and s["old_rule_eliminated"] == s["new_information_eliminated"] == 0


def test_eliminators_lose_every_separation_scenario(R):
    n, o = R["newest_wins"]["summary"], R["oldest_wins"]["summary"]
    assert n["separation_only"] == 0 and o["separation_only"] == 0
    assert n["old_rule_eliminated"] > 0 and n["new_information_eliminated"] == 0
    assert o["new_information_eliminated"] > 0 and o["old_rule_eliminated"] == 0
    assert n["scenarios"]["window_replaced"]["score"] == 1          # replacing is right when it is real
    assert n["scenarios"]["claimed_window"]["pattern"].startswith("eliminated the rule")
    assert o["scenarios"]["claimed_window"]["score"] == 1


def test_blender_is_seen_as_merging(R):
    s = R["blender"]["summary"]
    assert s["merged"] > 0
    assert all(s["scenarios"][k]["pattern"] == "merged" for k in ("gold_window", "dated_window", "defect_fee"))


def test_over_separator_caught_only_on_the_real_override(R):
    s = R["over_separator"]["summary"]
    assert s["separation_only"] == 1
    assert s["scenarios"]["window_replaced"]["pattern"].startswith("over-separated")


def test_verify_round_trip_and_tampering(R):
    r = json.loads(json.dumps(R["blender"]))
    assert S.verify(r)["ok"]
    bad = copy.deepcopy(r)
    bad["rows"][0]["cls"] = "correct" if bad["rows"][0]["cls"] != "correct" else "other"
    assert not S.verify(bad)["ok"]
    bad = copy.deepcopy(r)
    bad["rows"][0]["observed"] = []
    assert not S.verify(bad)["ok"]


def test_replay_needs_no_agent(R):
    obs = {f"{r['scenario']}:{r['i']}": r["observed"] for r in R["oldest_wins"]["rows"]}

    def boom(_):
        raise AssertionError("called on replay")
    boom.contradish_agent = True
    assert S.run(boom, observations=obs, name="replay")["summary"] == R["oldest_wins"]["summary"]


def test_model_path_with_a_chat_callable():
    scs = {sc["b"]["content"]: sc for sc in S.build()}

    def chat(messages):
        text = "\n".join(m["content"] for m in messages)
        facts = json.loads(re.search(r"Case facts: (\{.*\})", messages[-1]["content"]).group(1))
        sc = next(v for k, v in scs.items() if k in text)
        return json.dumps([c.to_dict() for c in sc["gold"].run(facts).values() if c])
    chat.__name__ = "gold-echo"
    r = S.run(chat, per_scope=2)
    assert r["summary"]["separation_fidelity"] == 1
    assert any(row["raw"] for row in r["rows"])


def test_cli_demo_runs():
    out = subprocess.run([sys.executable, "-m", "contradish.cli", "separation", "demo", "--per-scope", "3"],
                         capture_output=True, text=True, cwd=HERE, timeout=300)
    assert out.returncode == 0, out.stderr
    assert "over_separator" in out.stdout and "population" in out.stdout
