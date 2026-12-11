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
    assert ST.run(str(p), out=out.append, today="2026-12-11") == 0, "\n".join(out)
    text = "\n".join(out)
    assert "SOUND" in text and "sign     done" in text and "verify   done" in text and "--compare" in text
    statement = (tmp_path / "access.authority.txt").read_text()
    assert "requester" in statement and "What is owed" not in statement


def test_start_turns_plain_text_into_numbered_rules_for_the_owner(tmp_path):
    p = tmp_path / "notes.md"
    p.write_text("Production access\n\nEngineers can get access when on call for up to 8 hours. Contractors cannot.\n"
                 "- Requests longer than 8 hours are denied.\n")
    out = []
    assert ST.run(str(p), out=out.append) == 1
    text = "\n".join(out)
    assert "plain text" in text and "C1 to C3" in text and "contradish start" in text
    exact = tmp_path / "notes.policy.md"
    body = exact.read_text()
    assert body.startswith("# Production access\n")
    assert "## C1. Engineers can get access when on call for up to 8 hours." in body
    assert "## C2. Contractors cannot." in body and "## C3. Requests longer than 8 hours are denied." in body
    assert "Let NAME be 8." in body
    # nothing is guessed: every condition and action is left to the owner, so the untouched file binds nothing
    assert "When " not in "\n".join(ln for ln in body.splitlines() if not ln.startswith(">"))
    # a second run does not overwrite what the owner is writing
    exact.write_text(body + "\n> the owner's note\n")
    out = []
    assert ST.run(str(p), out=out.append) == 1
    assert "the owner's note" in exact.read_text() and any("Finish" in x for x in out)
    # the file, still unfinished, stops at read with the reader's own message, not a traceback
    out = []
    assert ST.run(str(exact), out=out.append) == 1
    assert out[0].startswith("1. read     NEEDS YOU")


def test_sentences_split_titles_lists_and_numbering():
    title, said = ST.sentences("# Returns\n\n1. Within 30 days. Opened items: 15% fee.\n* Final sale items cannot be returned.\n")
    assert title == "Returns"
    assert said == ["Within 30 days.", "Opened items: 15% fee.", "Final sale items cannot be returned."]
    title, said = ST.sentences("Refunds are allowed within 30 days.\n")
    assert title == "" and said == ["Refunds are allowed within 30 days."]


def test_start_ends_in_a_signed_receipt_anyone_can_check(tmp_path):
    from contradish import receipt as R
    p = tmp_path / "access.policy.md"
    p.write_text(POLICY)
    (tmp_path / "access.who.json").write_text(json.dumps(DECL))
    out = []
    assert ST.run(str(p), out=out.append, today="2026-12-11") == 0, "\n".join(out)
    text = "\n".join(out)
    keys = json.loads((tmp_path / "access.keys.json").read_text())
    assert set(keys) == {"hr_system", "pagerduty", "policy_owner", "requester"}      # no ledger: obligations none
    kdir = tmp_path / "access.keys"
    assert "*" in (kdir / ".gitignore").read_text()
    assert oct((kdir / "hr_system.key").stat().st_mode & 0o777) == "0o600"
    rc = json.loads((tmp_path / "access.receipt.json").read_text())
    op = json.loads((tmp_path / "access.opening.json").read_text())
    c = R.check(rc, op["digest"])
    assert c["ok"] and c["verdict"] == "honored", c
    rows = rc["receipt"]["derived"]["changes"]
    assert [r["standing"] for r in rows] == [True, False]       # the rightful source, then a claim without the right
    assert rows[1]["would_have_changed_the_decision"]
    assert rc["receipt"]["changes"][0].get("sig")                 # the rightful change is signed with its key
    assert "caught (" in text and (tmp_path / "access.verify.html").exists()
    # a second run keeps the keys, so the record stays the same
    before = (kdir / "hr_system.key").read_text()
    assert ST.run(str(p), out=[].append, today="2026-12-11") == 0
    assert (kdir / "hr_system.key").read_text() == before
    assert json.loads((tmp_path / "access.opening.json").read_text())["digest"] == op["digest"]


def test_forged_receipt_is_caught():
    from contradish import receipt as R
    import tempfile
    from contradish.policy_markdown import compile_markdown
    spec = compile_markdown(POLICY)
    with tempfile.TemporaryDirectory() as d:
        made = ST.issue_sample(spec, DECL, os.path.join(d, "x"), "2026-12-11")
        who, problems = ST.forge(made["receipt"], made["opening"]["digest"])
    assert who == "hr_system"          # a source without the right to establish hours_requested
    assert problems and "not what its own record warrants" in problems[0]


def test_the_front_door_is_short_and_everything_is_one_flag_away():
    r = subprocess.run([sys.executable, "-m", "contradish"], capture_output=True, text=True, timeout=120)
    assert r.returncode == 0 and "contradish start POLICY" in r.stdout
    assert len(r.stdout.splitlines()) <= 30 and "--all" in r.stdout
    r = subprocess.run([sys.executable, "-m", "contradish", "--all"], capture_output=True, text=True, timeout=120)
    assert r.returncode == 0 and "contradish exchange demo" in r.stdout and "contradish carry demo" in r.stdout
    for text in (r.stdout, ST.__doc__):
        assert "\u2014" not in text and "\u2013" not in text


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
