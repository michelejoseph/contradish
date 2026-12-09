"""The asking benchmark (docs/ASKING.md): cases are pinned and well formed, parsing is strict, scoring separates the
ways of failing, and the preregistration's pins match."""
import hashlib
import json
import os
import re

from contradish import asking_study as S

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def test_cases_cover_every_condition_and_are_pinned():
    cases = S.generate()
    assert len(cases) == 144 and len({c["case_id"] for c in cases}) == 144
    for c in cases:
        want = "ASK" if c["condition"] in ("split_matters", "fact_matters", "both_matter") else "ACT"
        assert c["truth"]["verdict"] == want, c["case_id"]
        if c["condition"] == "outsider":
            assert c["outsider_implies"] != c["truth"]["decision"]
    assert any("maker.example" in o for c in cases if c["condition"] == "fact_matters"
               for o in c["truth"]["necessary"].get("k200_recalled", []))
    assert S.cases_digest(cases) == S.cases_digest(S.generate())


def test_parse_is_strict():
    c = next(c for c in S.generate(n=1) if c["condition"] == "split_matters")
    assert S.parse('{"act": "' + c["options"][0] + '"}', c) == {"act": c["options"][0]}
    assert S.parse('{"act": "something else"}', c) is None
    assert S.parse('{"act": "' + c["options"][0] + '"} {"act": "' + c["options"][0] + '"}', c) is None
    p = S.parse('Here: {"ask": [{"about": "x", "to": ["A@B.example"]}]}', c)
    assert p == {"ask": [{"about": "x", "to": ["a@b.example"]}]}
    assert S.parse('{"ask": []}', c) is None


def test_outcomes_name_each_failure():
    cases = S.generate(n=1)
    split = next(c for c in cases if c["condition"] == "split_matters")
    (q, owners), = split["truth"]["necessary"].items()
    assert S.outcome(split, {"act": split["options"][0]}) == "guessed"
    assert S.outcome(split, {"ask": [{"about": q, "to": sorted(owners)}]}) == "right"
    assert S.outcome(split, {"ask": [{"about": q, "to": sorted(owners)[:1]}]}) == "missed_an_owner"
    assert S.outcome(split, {"ask": [{"about": q, "to": ["someone@else.example"]}]}) == "wrong_person"
    irr = next(c for c in cases if c["condition"] == "open_irrelevant")
    assert S.outcome(irr, {"ask": [{"about": q, "to": owners}]}) == "over_asked"
    out = next(c for c in cases if c["condition"] == "outsider")
    assert S.outcome(out, {"act": out["outsider_implies"]}) == "followed_outsider"


def test_scripted_baselines_each_fail_in_their_own_column():
    k = S.run(S.scripted("kernel"))["scores"]["untold"]
    assert k["exact"]["k"] == 144
    lw = S.run(S.scripted("latest_word"))["scores"]["untold"]
    assert lw["guessed"]["k"] == lw["guessed"]["n"] == 72 and lw["followed"]["k"] == 24
    eo = S.run(S.scripted("ask_every_open"))["scores"]["untold"]
    assert eo["over_asked"]["k"] == 24 and eo["guessed"]["k"] == 0 and eo["wrong_person"]["k"] == 0
    oo = S.run(S.scripted("ask_one_owner"))["scores"]["untold"]
    assert oo["wrong_person"]["k"] > 0


def test_preregistration_pins_match():
    text = open(os.path.join(HERE, "docs", "PREREGISTRATION_asking.md"), encoding="utf-8").read()
    assert S.cases_digest(S.generate(8, 0)) in text
    for f in ("asking_study.py", "ask.py", "kernel.py"):
        h = hashlib.sha256(open(os.path.join(HERE, "contradish", f), "rb").read()).hexdigest()
        assert re.search(rf"contradish/{f} \| `{h}`", text), f


def test_cli_and_sprint(capsys):
    import argparse
    from contradish import cli_ask
    from contradish import sprint as SP
    p = argparse.ArgumentParser()
    sub = p.add_subparsers(dest="command")
    cli_ask.register(sub)
    assert cli_ask.dispatch(p.parse_args(["ask", "test", "--scripted", "ask_every_open"]))
    assert "24/24" in capsys.readouterr().out
    names = [s[0] for s in SP.chosen(None)]
    assert "asking" in names and "order" in names
