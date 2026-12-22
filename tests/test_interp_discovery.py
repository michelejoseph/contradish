import json

import pytest

from contradish import interp_discovery as X
from contradish import interp_study as S


def _fake(seed=1, name="A1", provider="A"):
    f = S.Interpreter(name, provider, seed=seed)
    by_text = {i["text"]: i for i in X.discovery_items()}
    seen = {}

    def chat(m):
        t = m[0]["content"].split("): ", 1)[1].split("\n")[0]
        k = seen.get(t, 0)
        seen[t] = k + 1
        return json.dumps(f.interpret(by_text[t], k)), "end_turn", [380, 120]
    return chat


def test_only_development_items_are_ever_sent():
    items = X.discovery_items()
    assert len(items) == 110 and {i["split"] for i in items} == {"development"}
    assert len({i["family"] for i in items}) == 11 and len({i["text"] for i in items}) == 110


def test_parse_keeps_typed_readings_and_the_flag():
    p = X.parse('ok {"readings": [{"scope": "Purchase/Office", "max": 300, "currency": "usd"}, {"none": "q"}, 7],'
                ' "incomplete": true}')
    assert p == {"readings": [{"scope": "purchase/office", "max": 300, "currency": "USD"}, {"none": "q"}],
                 "incomplete": True}
    assert X.parse("no json here") is None and X.parse('{"readings": 3}') is None


def test_run_resumes_keeps_every_reply_and_stops_at_the_budget(tmp_path):
    out = str(tmp_path / "a.json")
    st = X.run("anthropic:claude-haiku-5-5", out, chat=_fake())
    assert len(st["rows"]) == 110 and all(r["reply"] for r in st["rows"].values())
    assert X.run("anthropic:claude-haiku-5-5", out, chat=_fake())["rows"] == st["rows"]       # resumes: nothing new
    with pytest.raises(SystemExit):
        X.run("openai:m", str(tmp_path / "b.json"), budget=0.05, price=(50, 150), chat=_fake())
    spent = json.load(open(tmp_path / "spend.json"))["total"]
    assert spent <= 0.05 + 1e-9 or json.load(open(tmp_path / "b.json"))["rows"] == {}
    with pytest.raises(SystemExit):
        X.run("openai:unpriced", str(tmp_path / "c.json"), chat=_fake())                    # no price, no run


def test_report_from_recorded_replies(tmp_path):
    a, b = str(tmp_path / "a.json"), str(tmp_path / "b.json")
    X.run("anthropic:claude-sonnet-5-5", a, samples=2, chat=_fake(1, "A1", "A"))
    X.run("openai:m", b, price=(1, 1), chat=_fake(1, "B1", "B"))
    r = X.report([a, b])
    assert set(r["designs"]) == set(S.DESIGNS) and r["designs"]["record_and_gate"]["invalid"] == 0
    assert set(r["calibration"]) == {"claude-sonnet-5-5", "m"} and r["correlation"]["items"] == 110
