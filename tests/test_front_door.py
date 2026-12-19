"""The front door: five commands, offline, and every old command still reachable."""

import json
import os
import subprocess
import sys

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def run(*args, cwd=None):
    env = dict(os.environ, PYTHONPATH=ROOT)
    env.pop("ANTHROPIC_API_KEY", None)
    env.pop("OPENAI_API_KEY", None)
    return subprocess.run([sys.executable, "-m", "contradish.cli", *args], capture_output=True, text=True,
                          env=env, cwd=cwd, timeout=300)


def test_bare_command_is_the_front_door():
    r = run()
    assert r.returncode == 0
    for c in ("what must stay the same", "certify demo", "survive check", "start POLICY", "declare check", "declare rank", "contradish scope",
              "agent-check@", "proof verify", "ci [DIR]", "--all", "lab"):
        assert c in r.stdout
    every = run("--all")
    assert every.returncode == 0
    for c in ("lint POLICY", "check REQUEST.json", "memory-gate demo", "measure run", "verify FILE", "lab"):
        assert c in every.stdout


def test_lint_example_finds_the_written_contradictions_and_verifies(tmp_path):
    r = run("lint", "example", cwd=tmp_path)
    assert r.returncode == 1 and r.stdout.count("CONTRADICTION ") == 4
    assert 'says: "Final sale items cannot be returned."' in r.stdout
    v = run("verify", "lint-example.json", cwd=tmp_path)
    assert v.returncode == 0 and "VERIFIED" in v.stdout


def test_a_written_policy_without_a_model_explains_what_to_do(tmp_path):
    p = tmp_path / "policy.md"
    p.write_text("Refunds within 30 days.")
    r = run("lint", str(p))
    assert r.returncode == 2 and "--model" in r.stdout


def test_check_with_no_request_runs_the_demo():
    r = run("check")
    assert r.returncode == 0 and "independent verifier: VERIFIED" in r.stdout


def test_verify_dispatches_by_kind(tmp_path):
    from contradish.change import certify_change
    from contradish.quick_demo import AS_OF, stored_memory
    c = certify_change({"layer": "memory", "policy": "pharmacy", "before": stored_memory(),
                        "after": stored_memory(), "as_of": AS_OF})
    (tmp_path / "c.json").write_text(json.dumps(c))
    (tmp_path / "junk.json").write_text("{}")
    r = run("verify", str(tmp_path / "c.json"), str(tmp_path / "junk.json"))
    assert r.returncode == 1 and "VERIFIED  change certificate" in r.stdout and "no checker" in r.stdout


def test_lab_still_reaches_every_command():
    assert "standing" in run("lab").stdout
    assert run("lab", "lint", "pharmacy").returncode == 0


def test_encode_policy_feeds_lint_and_quotes_the_text():
    from contradish import lint as L
    from contradish.drafting import encode_policy
    here = os.path.join(ROOT, "contradish", "templates")
    text = open(os.path.join(here, "example_policy.md")).read()
    enc = json.load(open(os.path.join(here, "example_policy.encoded.json")))
    raw = json.loads(json.dumps(enc))
    for cid, quote in raw["provenance"]["clauses"].items():
        raw["clauses"][cid]["source"] = quote
    raw.pop("provenance")
    spec, flags, uncovered = encode_policy(text, lambda msgs: json.dumps(raw))
    assert not [f for f in flags if f[0] == "error"]
    r = L.lint(spec)
    assert len([f for f in r["findings"] if f["kind"] == "exclusive"]) == 4
    assert "says:" in L.render(r)
