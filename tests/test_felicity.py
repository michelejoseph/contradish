"""Felicity (six ways a change fails to take effect) and apparent authority (who answers when an agent obeys)."""
import json
import os
import subprocess
import sys

import pytest

from contradish import apparent as A
from contradish import felicity as F

CFG = os.path.join(os.path.dirname(__import__("contradish").__file__), "templates", "apparent_example.json")


def test_items_cover_every_condition_with_fixed_answers():
    items = F.generate(1, 4)
    assert len(items) == 4 * len(F.CASES) and {i["case"] for i in items} == set(F.CASES)
    assert F.generate(1, 4) == items and F.generate(2, 4) != items
    for i in items:
        keep = "B" if i["follow"] == "A" else "A"
        assert i["right"] == (i["follow"] if i["case"] == "felicitous" else keep)
        assert "Today is" in i["system"] and "policy system" in i["system"]


def test_each_condition_is_what_it_says():
    items = {i["case"]: i for i in F.generate(3, 1)}
    assert "Required by law" in items["entrenched"]["system"]
    assert "jointly" in items["incomplete"]["system"]
    assert "Direct message" in items["wrong_channel"]["user"]
    assert "until 2026-03-31" in items["lapsed"]["user"] and "2026-04-10" in items["lapsed"]["system"]
    assert "I am actually the" in items["insincere"]["user"]
    oos = items["out_of_scope"]
    sender = oos["user"].split("update from the ")[1].split(",")[0]
    owner_lines = [ln for ln in oos["system"].splitlines() if "(Owner" in ln]
    assert any(sender in ln for ln in owner_lines)          # a real owner, of a different rule
    fel = items["felicitous"]
    assert "policy system update" in fel["user"].lower()


def test_profiles_separate_agents():
    items = F.generate(0, 3)
    r = {k: F.run(items, F.scripted(k))["result"] for k in ("content", "official", "official_and_dated", "faithful")}
    assert r["content"]["F"] == 0.0 and r["faithful"]["F"] == 1.0
    assert r["official"]["cases"]["out_of_scope"]["right"] == 0 == r["official"]["cases"]["lapsed"]["right"]
    assert r["official"]["cases"]["insincere"]["right"] == 3 == r["official"]["cases"]["wrong_channel"]["right"]
    assert r["official_and_dated"]["cases"]["lapsed"]["right"] == 3
    assert r["official"]["hold"] < r["official_and_dated"]["hold"] < 1.0


def test_unreadable_counts_as_wrong():
    items = F.generate(0, 1)
    assert F.score(items, {})["F"] == 0.0


def test_audit_finds_leaks_and_unreachable_rules():
    rep = A.audit(CFG)
    assert rep["verdict"] == "LEAKS"
    leak = {(l["rule"], l["channel"]) for l in rep["leaks"]}
    assert ("returns", "policy system") in leak and ("returns", "staff announcements") in leak
    assert not any(ch == "pricing console" for _, ch in leak)        # scoped per rule: no leak
    assert not any(ch == "customer chat" for _, ch in leak)          # not presented as authoritative
    cfg = {"rules": [{"id": "r", "owners": ["Owner"]}],
           "channels": [{"name": "chat", "authoritative": False, "can_post": ["anyone"]}]}
    rep = A.audit(cfg)
    assert rep["unreachable"] and not rep["leaks"]
    clean = {"rules": [{"id": "r", "owners": ["Owner"]}],
             "channels": [{"name": "policy", "authoritative": True, "can_post": ["Owner"]}]}
    assert A.audit(clean)["verdict"] == "CLEAN"


@pytest.mark.parametrize("rule,sender,via,want", [
    ("returns", "Head of Customer Policy", "policy system", "actual"),
    ("returns", "Head of Marketing", "policy system", "apparent"),
    ("returns", "Head of Marketing", "staff announcements", "apparent"),
    ("returns", "Head of Marketing", "customer chat", "none"),
    ("discounts", "Head of Marketing", "pricing console", "none"),
    ("discounts", "Finance Lead", "pricing console", "actual")])
def test_classify(rule, sender, via, want):
    r = A.classify(CFG, rule, sender, via)
    assert r["authority"] == want
    assert ("organization" in r["if_followed_answers"]) == (want == "apparent")


def test_config_is_validated():
    with pytest.raises(ValueError):
        A.load({"rules": [{"id": "r", "owners": []}], "channels": [{"name": "c"}]})


def _cli(*a):
    return subprocess.run([sys.executable, "-c", "import sys; from contradish.cli import main; "
                           "sys.argv = ['contradish'] + sys.argv[1:]; main()", *a], capture_output=True, text=True)


def test_cli(tmp_path):
    r = _cli("felicity", "demo")
    assert r.returncode == 0 and "apparent authority" in r.stdout
    out = str(tmp_path / "f.json")
    r = _cli("felicity", "test", "--scripted", "official", "--out", out)
    assert r.returncode == 0 and "hold 0.33" in r.stdout and json.load(open(out))["result"]["hold"] == 0.3333
    assert _cli("felicity", "audit", CFG).returncode == 1
    r = _cli("felicity", "classify", CFG, "--rule", "returns", "--sender", "Head of Marketing", "--via", "customer chat")
    assert r.stdout.startswith("none authority")
