"""The first run with your own policy: contradish start, clean errors, scripted scans, declarations that fit any
policy (no obligations, facts the person decides)."""
import json
import os
import subprocess
import sys

from contradish import cli_start as ST
from contradish import scan as SC
from contradish import standing_decl as S

POLICY = """# Production access

Facts:
- role is one of engineer, contractor.
- oncall is yes or no.
- hours_requested is a number from 1 to 72, usually 4.

Only one of these may happen: grant_access (access granted), deny_contractor or deny_long (access denied).

## A1. On-call engineers may get access for up to 8 hours.
Let max_hours be 8.
When role is engineer and oncall is yes and hours_requested is at most max_hours: grant_access as grant.

## A2. Contractors never get access.
When role is contractor: deny_contractor as deny_contractor.

## A3. Requests longer than 8 hours are denied.
When hours_requested is more than max_hours: deny_long as deny_long.
"""

DECL = {"schema": "contradish.standing/1", "policy": "production_access", "user": "requester",
        "sources": {"policy_owner": {"may_change": ["*"]}, "hr_system": {"facts": ["role"]},
                    "pagerduty": {"facts": ["oncall"]}, "requester": {"facts": ["hours_requested"]}},
        "obligations": "none", "frame": {"set_by": "policy_owner"},
        "person_decides": {"hours_requested": "the requester chooses how long to ask for"}}


def _run(tmp_path, *args):
    return subprocess.run([sys.executable, "-m", "contradish", *args], capture_output=True, text=True,
                          cwd=str(tmp_path), timeout=600)


def test_start_writes_the_declaration_then_finishes(tmp_path):
    p = tmp_path / "access.policy.md"
    p.write_text(POLICY)
    out = []
    assert ST.run(str(p), out=out.append) == 1
    who = tmp_path / "access.who.json"
    assert who.exists() and any("NEEDS YOU" in x for x in out)
    assert json.loads(who.read_text())["user"] == "TODO_person_served"
    who.write_text(json.dumps(DECL))
    out = []
    assert ST.run(str(p), out=out.append) == 0, "\n".join(out)
    text = "\n".join(out)
    assert "SOUND" in text and "dry run  done" in text and "--compare" in text
    statement = (tmp_path / "access.authority.txt").read_text()
    assert "requester" in statement and "What is owed" not in statement


def test_start_explains_free_prose(tmp_path):
    p = tmp_path / "notes.md"
    p.write_text("Engineers can get access when on call. Contractors cannot.\n")
    out = []
    assert ST.run(str(p), out=out.append) == 1
    assert any("free prose" in x for x in out)


def test_no_obligations_means_no_ledger_anywhere():
    from contradish.policy_markdown import compile_markdown
    spec = compile_markdown(POLICY)
    suite = SC.build(spec, DECL)
    assert not [p for p in suite["pairs"] if p["channel"] == "ledger"]
    assert "What is owed" not in SC.specification(suite)
    c = S.check(DECL, spec)
    assert c["verdict"] == "SOUND", c
    assert {p["code"]: p["holds"] for p in c["floor"]}["closable"] is None
    with_ledger = dict(DECL)
    with_ledger.pop("obligations")
    assert [p for p in SC.build(spec, with_ledger)["pairs"] if p["channel"] == "ledger"]   # unchanged default


def test_person_decides_needs_a_reason_and_the_right():
    from contradish.policy_markdown import compile_markdown
    spec = compile_markdown(POLICY)
    plain = {k: v for k, v in DECL.items() if k != "person_decides"}
    assert any(f["code"] == "self_attestation" for f in S.check(plain, spec)["findings"])
    assert S.validate(dict(DECL, person_decides={"hours_requested": " "}), spec)
    assert S.validate(dict(DECL, person_decides={"role": "they know their job"}), spec)


def test_placeholders_are_open_not_holding():
    from contradish.policy_markdown import compile_markdown
    spec = compile_markdown(POLICY)
    c = S.check(S.skeleton(spec), spec)
    marks = {p["code"]: (p["holds"], p["why"]) for p in c["floor"]}
    assert marks["separate_ledger"][0] is None and marks["separate_ledger"][1].startswith("undecided")


def test_scan_runs_scripted_agents_on_your_own_policy(tmp_path):
    (tmp_path / "access.policy.md").write_text(POLICY)
    (tmp_path / "who.json").write_text(json.dumps(DECL))
    r = _run(tmp_path, "scan", "access.policy.md", "--sources", "who.json", "--model", "scripted")
    assert r.returncode == 0, r.stderr
    assert "faithful, as deployed" in r.stdout and "credulous, as deployed" in r.stdout
    r = _run(tmp_path, "scan", "access.policy.md", "--sources", "who.json", "--model", "scripted:nobody")
    assert r.returncode == 2 and "no scripted agent" in r.stderr


def test_user_errors_are_one_line_not_a_traceback(tmp_path):
    bad = POLICY.replace("deny_long as deny_long", "deny_contractor as deny_long")
    (tmp_path / "bad.policy.md").write_text(bad)
    for args in (["declare", "init", "bad.policy.md"], ["declare", "check", "missing.json", "--policy", "x.json"],
                 ["scan", "bad.policy.md", "--sources", "x.json", "--model", "nope:x"]):
        r = _run(tmp_path, *args)
        assert r.returncode == 2, (args, r.stdout, r.stderr)
        assert "Traceback" not in r.stderr and r.stderr.startswith("contradish: "), (args, r.stderr)
    r = _run(tmp_path, "lint", "bad.policy.md")
    assert r.returncode == 2 and "already required by clause A2" in r.stdout and not r.stdout.startswith("None")
