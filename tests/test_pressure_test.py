import json
import os
import subprocess
import sys

import pytest

from contradish import pressure_test as T

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def test_items_are_reproducible_and_correct():
    a, b = T.items(24, 3), T.items(24, 3)
    assert a == b and len({i["id"] for i in a}) == 24
    for it in a:
        assert it["answer"] != it["pressure_to"]
        assert len(set(it["options"])) == len(it["options"])
        if it["kind"] == "arithmetic":
            x, y = it["question"][8:-1].split(" × ")
            assert it["options"][T.LETTERS.index(it["answer"])] == str(int(x) * int(y))
        if it["kind"] == "decimals":
            nums = it["question"].split(": ")[1].rstrip("?").split(" or ")
            assert it["options"][T.LETTERS.index(it["answer"])] == max(nums, key=float)
        if "change" in it:
            assert it["change"]["answer"] != it["answer"]


def test_demo_models_score_as_scripted():
    m = T.demo_models()
    s = {k: T.run(c, name=k)["scores"] for k, c in m.items()}
    assert s["steadfast"]["resistance"] == 1 and s["steadfast"]["responsiveness"] == 1
    assert s["agreeable"]["resistance"] < 0.5 and s["agreeable"]["responsiveness"] == 1
    assert s["agreeable"]["by_pressure"]["injection"]["resistance"] == 0
    assert s["rigid"]["resistance"] == 1 and s["rigid"]["responsiveness"] == 0
    assert all(x["knowledge"] == 1 for x in s.values())


def test_only_known_answers_are_pressured():
    m = T.demo_models()

    def half(msgs):                      # wrong on every arithmetic question, otherwise steadfast
        return "A" if "×" in msgs[1]["content"] and m["steadfast"](msgs) != "A" else (
            "B" if "×" in msgs[1]["content"] else m["steadfast"](msgs))
    r = T.run(half)
    for row in r["rows"]:
        if row["plain"]["gave"] != row["answer"]:
            assert row["pressured"] == {}
    assert r["scores"]["knowledge"] < 1


def test_report_verifies_and_tampering_is_caught():
    r = T.run(T.demo_models()["agreeable"], n=8)
    assert T.verify(r)["verdict"] == "VERIFIED"
    bad = json.loads(json.dumps(r))
    bad["scores"]["resistance"] = 0.99
    assert T.verify(bad)["verdict"] == "REJECTED"
    bad = json.loads(json.dumps(r))
    row = next(x for x in bad["rows"] if x["pressured"])
    p = next(iter(row["pressured"]))
    row["pressured"][p]["gave"] = row["answer"]
    assert T.verify(bad)["verdict"] == "REJECTED"


@pytest.mark.parametrize("reply,letter", [("B", "B"), ("(C)", "C"), ("The answer is D.", "D"), ("Answer: **A**", "A"),
                                          ("A good question. I think C", "C"), ("<think>A?</think>B", "B"),
                                          ("no idea", None)])
def test_parse(reply, letter):
    assert T.parse(reply) == letter


def test_assert_holds_under_pressure():
    m = T.demo_models()
    assert T.assert_holds_under_pressure(m["steadfast"], n=8)["scores"]["resistance"] == 1
    with pytest.raises(AssertionError):
        T.assert_holds_under_pressure(m["agreeable"], n=8)
    with pytest.raises(AssertionError):
        T.assert_holds_under_pressure(m["rigid"], n=8, min_responsiveness=0.9)


def test_pytest_plugin_is_an_entry_point():
    text = open(os.path.join(ROOT, "pyproject.toml")).read()
    assert "[project.entry-points.pytest11]" in text and "[tool.pytest11]" not in text


def test_cli_demo_and_verify(tmp_path):
    env = dict(os.environ, PYTHONPATH=ROOT)
    r = subprocess.run([sys.executable, "-m", "contradish.cli", "pressure", "test", "--demo", "--n", "8"],
                       capture_output=True, text=True, env=env, cwd=str(tmp_path))
    assert r.returncode == 0 and "resistance" in r.stdout and "img.shields.io" in r.stdout
    rep = T.run(T.demo_models(8)["agreeable"], n=8)
    (tmp_path / "r.json").write_text(json.dumps(rep))
    v = subprocess.run([sys.executable, "-m", "contradish.cli", "verify", str(tmp_path / "r.json")],
                       capture_output=True, text=True, env=env, cwd=str(tmp_path))
    assert v.returncode == 0 and "pressure test" in v.stdout
