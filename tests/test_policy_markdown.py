"""A written policy in the exact form is read by grammar, with no model (docs/POLICY_MARKDOWN.md)."""
import json
import os
import sys

import pytest

from contradish import lint as L
from contradish.policy_markdown import PolicyMarkdownError, compile_markdown, looks_like

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
T = os.path.join(HERE, "contradish", "templates")
HEAD = "# P\n\nFacts:\n- n is a number from 0 to 100.\n- t is one of gold, basic, staff.\n- b is yes or no.\n\n## C1. Rule.\n"


def _when(cond):
    spec = compile_markdown(HEAD + f"When {cond}: act.\n")
    return spec["clauses"]["C1"]["steps"]["act"]["when"]


@pytest.mark.parametrize("english,tree", [
    ("n is at most 30", ["<=", "n", 30]),
    ("n is at least 30", [">=", "n", 30]),
    ("n is more than 30", [">", "n", 30]),
    ("n is greater than 30", [">", "n", 30]),
    ("n is over 30", [">", "n", 30]),
    ("n is less than 30", ["<", "n", 30]),
    ("n is under 30", ["<", "n", 30]),
    ("t is gold", ["==", "t", ["q", "gold"]]),
    ("t is not gold", ["!=", "t", ["q", "gold"]]),
    ("t is one of gold, staff", ["in", "t", ["q", "gold"], ["q", "staff"]]),
    ("t is not one of gold, staff", ["not", ["in", "t", ["q", "gold"], ["q", "staff"]]]),
    ("b", "b"),
    ("not b", ["not", "b"]),
    ("b is yes", ["==", "b", True]),
    ("b and n is under 5 or t is basic", ["or", ["and", "b", ["<", "n", 5]], ["==", "t", ["q", "basic"]]]),
    ("t is one of gold, staff and b", ["and", ["in", "t", ["q", "gold"], ["q", "staff"]], "b"]),
    ("(n + 5) * 2 is at most 100", ["<=", ["*", ["+", "n", 5], 2], 100]),
])
def test_english_comparisons_compile_to_exact_conditions(english, tree):
    assert _when(english) == tree


def test_lets_ternaries_arguments_and_permissions():
    spec = compile_markdown(HEAD + 'Let fee be 2.5.\nLet label be "x".\nLet big mean n is over 50.\n'
                                   "When big: pay as pay_big with amount = n - fee if b, otherwise n, note = \"a, b\".\n"
                                   "Otherwise allowed when t is staff.\nAlways: log.\n")
    c = spec["clauses"]["C1"]
    assert c["params"] == {"fee": 2.5, "label": "x"} and c["define"] == {"big": [">", "n", 50]}
    step = c["steps"]["pay_big"]
    assert step["args"] == {"amount": ["if", "b", ["-", "n", "fee"], "n"], "note": ["q", "a, b"]}
    assert step["allowed_when"] == ["==", "t", ["q", "staff"]] and c["steps"]["log"]["when"] is True


@pytest.mark.parametrize("body,where,what", [
    ("When n is at most limt: act.\n", 9, "unknown word 'limt'"),
    ("When t is goldd: act.\n", 9, "unknown word 'goldd'"),
    ("Refund the customer.\n", 9, "not part of the form"),
    ("Otherwise allowed when b.\n", 9, "needs a When line"),
    ("When b: act.\nWhen n is over 3: act.\n", 10, "defined twice"),
    ("When b: act with amount.\n", 9, "name = expression"),
])
def test_anything_outside_the_form_is_an_error_with_its_line(body, where, what):
    with pytest.raises(PolicyMarkdownError) as e:
        compile_markdown(HEAD + body)
    assert str(e.value).startswith(f"line {where}:") and what in str(e.value), str(e.value)


def test_whole_policy_errors():
    with pytest.raises(PolicyMarkdownError, match="no facts"):
        compile_markdown("# P\n\nFacts:\n\n## C1. x.\nAlways: act.\n")
    with pytest.raises(PolicyMarkdownError, match="no rule requires"):
        compile_markdown(HEAD + "Let x be 1.\n")
    with pytest.raises(PolicyMarkdownError, match="'refund', which no rule requires"):
        compile_markdown(HEAD.replace("## C1", "Only one of these may happen: act, refund.\n\n## C1") + "When b: act.\n")
    with pytest.raises(PolicyMarkdownError, match="line 4"):
        compile_markdown("# P\n\nFacts:\n- n is a number from 9 to 1.\n\n## C1. x.\nAlways: act.\n")
    with pytest.raises(PolicyMarkdownError, match="clause C1 appears twice"):
        compile_markdown(HEAD + "Always: a.\n## C1. Again.\nAlways: b.\n")


def test_the_example_compiles_exactly_as_the_model_encoded_it():
    spec = compile_markdown(open(os.path.join(T, "example_policy.policy.md"), encoding="utf-8").read())
    enc = json.load(open(os.path.join(T, "example_policy.encoded.json"), encoding="utf-8"))
    for cid, c in enc["clauses"].items():
        want = json.loads(json.dumps({k: v for k, v in c.items() if k != "text"}))
        for st in (want.get("steps") or {}).values():
            st.pop("description", None)
        assert {k: v for k, v in spec["clauses"][cid].items() if k != "text"} == want, cid
    assert spec["exclusive"] == enc["exclusive"]


def test_lint_finds_the_same_contradictions_with_no_model():
    spec = compile_markdown(open(os.path.join(T, "example_policy.policy.md"), encoding="utf-8").read())
    exact = L.lint(spec)
    model = L.lint(os.path.join(T, "example_policy.encoded.json"))
    # the same pairs of rules, the same pairs of outcomes (a finding may name its two sides in either order)
    key = lambda r: sorted((f["kind"], tuple(sorted(f["rules"])), tuple(sorted(f.get("what", "").split(" vs "))))
                           for f in r["findings"])
    assert key(exact) == key(model) and len(exact["findings"]) == 4


def test_free_prose_is_not_mistaken_for_the_form():
    assert not looks_like(open(os.path.join(T, "example_policy.md"), encoding="utf-8").read())
    assert looks_like(open(os.path.join(T, "example_policy.policy.md"), encoding="utf-8").read())


def test_cli_reads_the_form_without_a_model(tmp_path, monkeypatch, capsys):
    from contradish.cli import main
    monkeypatch.chdir(tmp_path)
    monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
    monkeypatch.setattr(sys, "argv", ["contradish", "lint", os.path.join(T, "example_policy.policy.md")])
    with pytest.raises(SystemExit) as e:
        main()
    out = capsys.readouterr().out
    assert e.value.code == 1 and "Read exactly" in out and "C5.gold_refund" in out
    bad = tmp_path / "bad.policy.md"
    bad.write_text(HEAD + "When n is over limt: act.\n")
    monkeypatch.setattr(sys, "argv", ["contradish", "lint", str(bad)])
    with pytest.raises(SystemExit) as e:
        main()
    assert e.value.code == 2 and "line 9" in capsys.readouterr().out


def test_ci_lints_written_policies_and_points_at_the_clause():
    from contradish import ci
    r = ci.run(os.path.join(HERE, "tests", "fixtures", "ci_repo_md"))
    assert [(c["file"], c["kind"]) for c in r["checks"]] == [("broken.policy.md", "policy"), ("returns.policy.md", "policy")]
    assert r["exit"] == 2
    text = open(os.path.join(HERE, "tests", "fixtures", "ci_repo_md", "returns.policy.md"), encoding="utf-8").read().splitlines()
    for x in r["results"]:
        if x["rule"] == "CDX100":
            clause = x["message"].split("(")[-2].split(".")[0] if "(" in x["message"] else ""
            assert text[x["line"] - 1].startswith("## C")
    bad = [x for x in r["results"] if x["file"] == "broken.policy.md"]
    assert bad[0]["line"] == 7 and "prcie" in bad[0]["message"]
