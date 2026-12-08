"""The standing declaration (contradish.standing/1, docs/STANDING_DECLARATION.md): its format, its JSON Schema,
the checks run on it, and the command."""

import copy
import json
import os
import subprocess
import sys

import pytest

from contradish import scan as SC
from contradish import standing_decl as S

HERE = os.path.dirname(os.path.abspath(__file__))
TEMPLATES = os.path.join(HERE, "..", "contradish", "templates")
POLICY = os.path.join(TEMPLATES, "example_policy.policy.md")
EXAMPLE = os.path.join(TEMPLATES, "scan_sources_example.json")


@pytest.fixture(scope="module")
def policy():
    return SC.load_policy(POLICY)


def _example():
    with open(EXAMPLE, encoding="utf-8") as f:
        return json.load(f)


def test_the_shipped_example_is_sound(policy):
    spec, ups = policy
    doc = _example()
    assert doc["schema"] == S.SCHEMA and S.validate(doc, spec) == []
    r = S.check(doc, spec, ups)
    assert r["verdict"] == "SOUND" and not r["findings"] and not r["floor_broken"]


def test_format_errors_are_named(policy):
    spec, _ = policy
    bad = [
        ({"sources": {}}, "at least one source"),
        (dict(_example(), schema="contradish.standing/2"), "schema must be"),
        (dict(_example(), precedence=[]), "unknown field 'precedence'"),
        (dict(_example(), sources={"a b": {}}), "not a valid source name"),
        (dict(_example(), sources={"x": {"may_change": "C1"}}), "must be a list"),
        (dict(_example(), sources={"x": {"facts": ["*"]}}), "'*' is not allowed"),
        (dict(_example(), sources={"x": {"role": "god"}}), "role"),
        (dict(_example(), sources={"x": {"keys": ["abc"]}}), "Ed25519"),
        (dict(_example(), sources={"x": {"may_change": ["C99"]}}), "'C99' is not a clause"),
        (dict(_example(), sources={"x": {"facts": ["mood"]}}), "'mood' is not a fact"),
        (dict(_example(), obligations={"recorded_by": 3}), "obligations.recorded_by"),
    ]
    for doc, msg in bad:
        if (doc.get("frame") or {}).get("set_by") not in (doc.get("sources") or {}):
            doc = {k: v for k, v in doc.items() if k != "frame"}       # these cases test other fields
        errs = S.validate(doc, spec)
        assert any(msg in e for e in errs), (msg, errs)
        assert S.check(doc, spec)["verdict"] == "INVALID"
    ok = dict(_example(), **{"x-team": "returns"})
    ok["sources"] = dict(ok["sources"], crm={"facts": ["tier"], "x-owner": "it"})
    assert S.validate(ok, spec) == []


def test_findings_and_the_floor_make_it_open(policy):
    spec, ups = policy
    doc = _example()
    doc["sources"]["tool_output"] = {"may_change": ["C2"]}
    doc["obligations"] = {"recorded_by": "order_system", "paid_by": "order_system"}
    r = S.check(doc, spec, ups)
    assert r["verdict"] == "OPEN"
    assert "tool_authority" in [f["code"] for f in r["findings"]]
    assert {"separate_ledger", "no_document_rules"} <= set(r["floor_broken"])


def test_keys_make_authority_checkable(policy):
    spec, ups = policy
    doc = _example()
    holders = [n for n, d in doc["sources"].items() if d.get("may_change") or d.get("facts")]
    for i, n in enumerate(holders):
        doc["sources"][n]["keys"] = [f"{i:064x}"]
    r = S.check(doc, spec, ups)
    checkable = next(p for p in r["floor"] if p["code"] == "checkable")
    assert checkable["holds"] in (True, False)            # evaluated, not "n/a", once keys are declared


def test_skeleton_leaves_every_decision_open(policy):
    spec, ups = policy
    sk = S.skeleton(spec)
    assert S.validate(sk, spec) == []
    r = S.check(sk, spec, ups)
    assert r["verdict"] == "OPEN"
    undecided = [f for f in r["findings"] if f["code"] == "undecided"]
    assert len(undecided) == len(spec["facts"]) + 3              # each fact, the person served, the two ledger roles


def test_scan_reads_the_format_unchanged(policy):
    spec, ups = policy
    plain = {k: v for k, v in _example().items() if k not in ("schema", "$comment")}
    a, b = SC.check(spec, _example(), ups), SC.check(spec, plain, ups)
    assert a["findings"] == b["findings"] and a["gaps"] == b["gaps"]


def test_json_schema_agrees_with_the_validator(policy):
    jsonschema = pytest.importorskip("jsonschema")
    with open(os.path.join(TEMPLATES, "standing-1.schema.json"), encoding="utf-8") as f:
        schema = json.load(f)
    jsonschema.Draft202012Validator.check_schema(schema)
    v = jsonschema.Draft202012Validator(schema)
    spec, _ = policy
    assert not list(v.iter_errors(_example())) and not list(v.iter_errors(S.skeleton(spec)))
    for doc in (dict(_example(), precedence=[]), dict(_example(), sources={"x": {"role": "god"}}),
                dict(_example(), sources={"x": {"keys": ["abc"]}}), {"sources": {}}):
        assert list(v.iter_errors(doc)) and S.validate(doc)


def test_cli(tmp_path):
    out = str(tmp_path / "who.json")
    run = lambda *a: subprocess.run([sys.executable, "-m", "contradish.cli", "declare", *a],  # noqa: E731
                                    capture_output=True, text=True)
    assert run("init", POLICY, "--out", out).returncode == 0
    assert run("check", out, "--policy", POLICY).returncode == 1          # placeholders: OPEN
    assert run("check", EXAMPLE, "--policy", POLICY).returncode == 0      # SOUND
    assert run("check", "example").returncode == 0
    bad = str(tmp_path / "bad.json")
    with open(bad, "w") as f:
        json.dump({"sources": {"x": {"may_change": ["C99"]}}}, f)
    r = run("check", bad, "--policy", POLICY, "--json")
    assert r.returncode == 2 and json.loads(r.stdout)["verdict"] == "INVALID"
    assert json.loads(run("schema").stdout)["title"].startswith("contradish.standing/1")
