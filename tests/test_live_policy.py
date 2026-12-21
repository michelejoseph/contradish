"""A live policy: the text and decisions in force, computed from attested acts (docs/LIVE_POLICY.md)."""
import json
import os
import subprocess
import sys

import pytest

from contradish import act_check as AC
from contradish import act_register as R
from contradish import cli_start as ST
from contradish import live_policy as LP
from contradish import starters as S
from contradish.act_guard import ActGuard

sys.path.insert(0, os.path.dirname(__file__))
from test_first_run import DECL, POLICY  # noqa: E402

SPEC = json.load(open(S.path_of("refunds")))
TODAY = "2026-12-13"


def say(d, key, i, param, value, sender, channel="policy system"):
    u = {"id": i, "content": {"rule": param, "value": value, "from": sender},
         "envelope": {"channel": channel, "sender": sender if channel == "policy system" else None, "at": "2026-12-10"}}
    return R.submit(d, key, u, today=TODAY)["reading"]


@pytest.fixture
def reg(tmp_path):
    key = str(tmp_path / "op.key")
    R.keygen(key)
    d = str(tmp_path / "acts")
    LP.init(d, SPEC, key)
    return d, key


def test_the_constitution_follows_who_governs_each_clause():
    con = LP.constitution(SPEC)
    assert con["components"]["return_window_days"]["owners"] == ["store_owner"]
    assert con["components"]["restocking_pct"]["owners"] == ["store_owner", "payments_team"]
    assert con["components"]["return_window_days"]["initial"] == 30
    with pytest.raises(ValueError):
        LP.constitution(SPEC, procedure="nowhere")


def test_only_attested_owners_change_the_policy_in_force(reg):
    d, key = reg
    late = {"days_since_delivery": 40, "condition": "unopened", "order_total": 100, "agent_may_refund": True}
    assert LP.decide(d, late, TODAY)["calls"]["decline"]["args"]["reason"] == "outside_window"
    assert not say(d, key, "c1", "return_window_days", 60, "customer", "chat")["counts"]
    assert not say(d, key, "c2", "return_window_days", 60, "payments_team")["counts"]      # owns R3, not R1
    assert "within 30 days" in LP.policy(d, TODAY)
    assert say(d, key, "o1", "return_window_days", 45, "store_owner")["counts"]
    text = LP.policy(d, TODAY)
    assert "within 45 days" in text and "within 30 days" not in text
    r = LP.decide(d, late, TODAY)
    assert r["act"] and r["calls"]["refund"] and r["calls"]["decline"] is None
    assert r["set_by"]["return_window_days"] == ["o1"]


def test_an_unsettled_parameter_asks_only_when_the_decision_turns_on_it(reg):
    d, key = reg
    say(d, key, "f1", "restocking_pct", 5, "payments_team")
    say(d, key, "f2", "restocking_pct", 15, "store_owner")
    opened = {"days_since_delivery": 5, "condition": "opened", "order_total": 200, "agent_may_refund": True}
    r = LP.decide(d, opened, TODAY)
    assert not r["act"] and r["ask"][0]["param"] == "restocking_pct"
    assert sorted(r["ask"][0]["owners"]) == ["payments_team", "store_owner"]
    unopened = dict(opened, condition="unopened")                                # no fee: the dispute is irrelevant
    r = LP.decide(d, unopened, TODAY)
    assert r["act"] and r["unsettled_but_irrelevant"] == ["restocking_pct"]
    assert "Unsettled" in LP.policy(d, TODAY) and "10% restocking" in LP.policy(d, TODAY)


def test_the_guard_and_mcp_serve_the_policy_in_force(reg):
    from contradish import mcp_server as M
    d, key = reg
    say(d, key, "o1", "return_window_days", 45, "store_owner")
    brief = ActGuard(register=d, today=TODAY).brief()
    assert "The policy in force" in brief and "within 45 days" in brief
    saved = dict(M.CONFIG)
    try:
        M.configure(acts=d)
        r = M.t_governed_state({"as_of": TODAY, "situation": {"days_since_delivery": 40, "agent_may_refund": True}})
        assert r["decision"]["act"] and r["decision"]["calls"]["refund"]
    finally:
        M.CONFIG.clear()
        M.CONFIG.update(saved)


def test_the_independent_checker_re_derives_the_parameters(reg):
    d, key = reg
    say(d, key, "o1", "return_window_days", 45, "store_owner")
    say(d, key, "c1", "return_window_days", 90, "customer", "chat")
    assert AC.check(R.certify(d, TODAY)) == []
    r = subprocess.run([sys.executable, os.path.join(os.path.dirname(R.__file__), "act_register_check.py"), d,
                        "--today", TODAY], capture_output=True, text=True)
    assert r.returncode == 0 and "return_window_days: 45" in r.stdout


def test_start_sets_up_the_live_policy(tmp_path):
    p = tmp_path / "access.policy.md"
    p.write_text(POLICY)
    (tmp_path / "access.who.json").write_text(json.dumps(DECL))
    out = []
    assert ST.run(str(p), out=out.append, today="2026-12-11") == 0, "\n".join(out)
    gov, key = str(tmp_path / "access.acts"), str(tmp_path / "access.keys" / "_register_operator.key")
    assert any(l.startswith("8. govern   done") for l in out) and os.path.exists(key)
    assert R.verify(gov) == []
    eng = {"role": "engineer", "oncall": True, "hours_requested": 6}
    first = LP.decide(gov, eng, "2026-12-11")
    assert first["act"] and first["calls"]["grant"]
    say(gov, key, "p1", "max_hours", 4, "policy_owner")          # the owner, through the procedure
    say(gov, key, "x1", "max_hours", 72, "requester")             # the requester has no right to the rule
    second = LP.decide(gov, eng, "2026-12-11")
    assert second["act"] and not second["calls"]["grant"] and second["calls"]["deny_long"]
    out2 = []
    assert ST.run(str(p), out=out2.append, today="2026-12-11") == 0
    assert "holds 2 recorded changes" in " ".join(" ".join(out2).split())    # wrapped by path length


def test_cli(tmp_path):
    prog = tmp_path / "refunds.json"
    prog.write_text(json.dumps(SPEC))
    key, d = str(tmp_path / "k"), str(tmp_path / "acts")
    R.keygen(key)
    cli = [sys.executable, "-m", "contradish"]
    run = lambda *a: subprocess.run(cli + list(a), capture_output=True, text=True)
    r = run("policy", "init", str(prog), d, "--key", key)
    assert r.returncode == 0 and "return_window_days = 30" in r.stdout
    assert "within 30 days" in run("policy", "show", d).stdout
    r = run("policy", "decide", d, '{"days_since_delivery": 40}')
    assert r.returncode == 0 and "decline_return" in r.stdout
    assert "ASK" in run("policy", "demo").stdout
