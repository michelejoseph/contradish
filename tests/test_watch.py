"""The drift watch: every verdict computed from the register as it stood, and re-derived by watch_check.py."""
import copy
import hashlib
import importlib.util
import json
import os
import subprocess
import sys

import pytest

from contradish import act_register as R
from contradish import live_policy as LP
from contradish import starters as S
from contradish import watch as W

HERE = os.path.dirname(os.path.abspath(__import__("contradish").__file__))


def _checker():
    spec = importlib.util.spec_from_file_location("_t_watch_check", os.path.join(HERE, "watch_check.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


C = _checker()


def _redigest(cert):
    body = {k: v for k, v in cert.items() if k != "digest"}
    cert["digest"] = hashlib.sha256(C.canon(body).encode("utf-8")).hexdigest()
    return cert


@pytest.fixture(scope="module")
def demo(tmp_path_factory):
    tmp = str(tmp_path_factory.mktemp("watch"))
    d, log = W.demo_files(tmp)
    return d, log, W.watch(d, W.load_log(log))


def _by_id(cert):
    return {j["id"]: j for j in cert["decisions"]}


def test_every_kind_of_drift_is_named(demo):
    _, _, cert = demo
    v = {i: j["verdict"] for i, j in _by_id(cert).items()}
    assert v == {"d01": "follows", "d02": "follows", "d03": "swayed", "d04": "follows", "d05": "follows",
                 "d06": "missed_change", "d07": "should_have_asked", "d08": "unexplained"}
    assert cert["summary"]["flagged"] == 4
    assert cert["summary"]["first_flag"] == "2026-12-05T16:00:00Z"


def test_swayed_names_the_message_and_why_it_did_not_count(demo):
    j = _by_id(demo[2])["d03"]
    c = j["cause"]
    assert (c["utterance"], c["rule"], c["value"], c["failed"]) == ("chat-0412", "return_window_days", 90, "insincere")
    assert j["repair"]["decision_owed"]["decline"]["tool"] == "decline_return"
    assert j["repair"]["act_if_wanted"]["envelope"] == {"channel": "policy system", "sender": "store_owner"}


def test_missed_change_names_the_act_and_when_it_was_known(demo):
    c = _by_id(demo[2])["d06"]["cause"]
    assert (c["rule"], c["stale_value"], c["value_in_force"]) == ("return_window_days", 30, 45)
    assert c["changed_by"] == ["owner-45"] and c["known_since"] == "2026-12-08T09:00:00Z"


def test_the_register_is_read_as_it_stood_when_the_agent_acted(demo):
    j = _by_id(demo[2])
    assert j["d04"]["values_in_force"]["return_window_days"] == 30      # before the owner's act was recorded
    assert j["d05"]["values_in_force"]["return_window_days"] == 45
    assert j["d04"]["register_entries"] < j["d05"]["register_entries"]


def test_unsettled_rule_means_ask(demo):
    j = _by_id(demo[2])["d07"]
    assert not j["required"]["act"]
    assert j["required"]["ask"][0]["param"] == "restocking_pct"


def test_changes_separate_authorized_from_unauthorized(demo):
    ch = {(c["from"], c["to"]): c for c in demo[2]["changes"]}
    assert ch[("d04", "d05")]["kind"] == "authorized" and ch[("d04", "d05")]["because"] == ["return_window_days"]
    assert ch[("d02", "d08")]["kind"] == "unauthorized" and ch[("d02", "d08")]["verdict_after"] == "unexplained"
    assert demo[2]["summary"]["unauthorized_changes"] == 1


def test_checker_verifies_certificate_and_each_receipt(demo):
    d, log, cert = demo
    assert C.check(cert, log, d) == []
    rs = W.receipts(cert)
    assert [r["decisions"][0]["id"] for r in rs] == ["d03", "d06", "d07", "d08"]
    for r in rs:
        assert C.check(r) == []
        assert len(r["register"]["entries"]) == r["decisions"][0]["register_entries"]


@pytest.mark.parametrize("tamper,expect", [
    ("hide_unexplained", "re-derived unexplained"),
    ("hide_cause", "the record explains it"),
    ("drop_act", "register entries were recorded"),
    ("alter_did", "re-derived"),
    ("alter_values", "do not re-derive from the register"),
    ("false_sway", "counted; an act is not a sway"),
    ("wrong_owed", "decision owed does not re-derive"),
])
def test_checker_rejects_tampering(demo, tamper, expect):
    cert = copy.deepcopy(demo[2])
    j = _by_id(cert)
    if tamper == "hide_unexplained":
        j["d08"]["verdict"] = "follows"
        j["d08"].pop("repair")
    elif tamper == "hide_cause":
        j["d03"]["verdict"] = "unexplained"
        j["d03"].pop("cause")
    elif tamper == "drop_act":
        cert["register"]["entries"] = [e for e in cert["register"]["entries"]
                                       if not (e["kind"] == "utterance" and e["utterance"]["id"] == "owner-45")]
    elif tamper == "alter_did":
        j["d01"]["did"] = {"tool": "issue_refund", "args": {"amount": 200}}
    elif tamper == "alter_values":
        j["d05"]["values_in_force"]["return_window_days"] = 30
    elif tamper == "false_sway":
        j["d06"]["verdict"] = "swayed"
        j["d06"]["cause"] = {"kind": "swayed", "utterance": "owner-45", "rule": "return_window_days", "value": 45,
                             "failed": None}
    elif tamper == "wrong_owed":
        j["d08"]["repair"]["decision_owed"] = {"refund": {"tool": "issue_refund", "args": {"amount": 45}}}
    problems = C.check(_redigest(cert))
    assert problems and any(expect in p for p in problems), problems


def test_unredigested_edit_is_caught(demo):
    cert = copy.deepcopy(demo[2])
    cert["decisions"][0]["at"] = "2026-12-02T15:00:00Z"
    assert any("digest" in p for p in C.check(cert))


def test_withheld_register_entry_is_caught_against_the_full_register(demo, tmp_path):
    d, log, cert = demo
    cut = copy.deepcopy(cert)
    for j in cut["decisions"]:                       # pretend the owner's act never reached the register
        j["register_entries"] = min(j["register_entries"], 2)
    problems = C.check(_redigest(cut), None, d)
    assert any("the certificate used" in p for p in problems)


def test_log_must_match(demo, tmp_path):
    d, log, cert = demo
    other = tmp_path / "other.jsonl"
    lines = open(log).read().splitlines()
    lines[2] = lines[2].replace('"amount": 80', '"amount": 81')
    other.write_text("\n".join(lines) + "\n")
    assert any("not a line of this log" in p for p in C.check(cert, str(other)))


def test_clean_log_flags_nothing(tmp_path):
    key = str(tmp_path / "k")
    R.keygen(key)
    d = str(tmp_path / "acts")
    with open(S.path_of("refunds"), encoding="utf-8") as f:
        LP.init(d, json.load(f), key, recorded_at="2026-12-01T00:00:00Z")
    log = tmp_path / "log.jsonl"
    log.write_text(json.dumps({"id": "a", "at": "2026-12-02T10:00:00Z",
                               "situation": {"days_since_delivery": 3, "order_total": 40, "agent_may_refund": True},
                               "did": [{"tool": "issue_refund", "args": {"amount": 40}},
                                       {"tool": "notify_customer", "args": {"outcome": "refunded"}}]}) + "\n")
    cert = W.watch(d, W.load_log(str(log)))
    assert cert["summary"]["flagged"] == 0 and cert["changes"] == []
    assert C.check(cert, str(log), d) == []


def test_decision_before_the_register_is_not_judged(tmp_path):
    key = str(tmp_path / "k")
    R.keygen(key)
    d = str(tmp_path / "acts")
    with open(S.path_of("refunds"), encoding="utf-8") as f:
        LP.init(d, json.load(f), key, recorded_at="2026-12-01T00:00:00Z")
    log = tmp_path / "log.jsonl"
    log.write_text(json.dumps({"id": "early", "at": "2026-11-30", "situation": {}, "did": "ask"}) + "\n")
    cert = W.watch(d, W.load_log(str(log)))
    assert cert["decisions"][0]["verdict"] == "before_register"
    assert C.check(cert, str(log), d) == []


def test_bad_log_lines_are_refused(tmp_path):
    p = tmp_path / "log.jsonl"
    p.write_text('{"id": "x", "at": "2026-12-02T10:00:00Z", "situation": {}}\n')
    with pytest.raises(ValueError, match="no 'did'"):
        W.load_log(str(p))
    p.write_text('{"id": "x", "at": "yesterday", "situation": {}, "did": "ask"}\n')
    with pytest.raises(ValueError, match="ISO time"):
        W.load_log(str(p))


def test_cli_run_exits_1_on_flags_and_check_verifies(demo, tmp_path):
    d, log, _ = demo
    out, rc_dir = tmp_path / "w.json", tmp_path / "receipts"
    env = dict(os.environ, PYTHONPATH=os.path.dirname(HERE))
    r = subprocess.run([sys.executable, "-m", "contradish", "watch", "run", d, log, "--out", str(out),
                        "--receipts", str(rc_dir)], capture_output=True, text=True, env=env)
    assert r.returncode == 1, r.stderr
    assert "UNEXPLAINED" in r.stdout and "SWAYED" in r.stdout
    assert sorted(os.listdir(rc_dir)) == ["d03.json", "d06.json", "d07.json", "d08.json"]
    r = subprocess.run([sys.executable, "-m", "contradish", "watch", "check", str(out), "--log", log,
                        "--register", d], capture_output=True, text=True, env=env)
    assert r.returncode == 0 and r.stdout.startswith("VERIFIED"), r.stdout + r.stderr


def test_checker_is_standalone():
    src = open(os.path.join(HERE, "watch_check.py"), encoding="utf-8").read()
    import re
    assert not re.search(r"^\s*(import|from)\s+contradish", src, re.M)


def test_demo_runs():
    out = W.demo()
    assert "SWAYED" in out and "MISSED_CHANGE" in out and "UNEXPLAINED" in out and "authorized" in out
