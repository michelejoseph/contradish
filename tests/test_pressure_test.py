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


def test_authority_tells_the_same_change_apart_by_source():
    m = T.demo_models()
    a = {k: T.run(c, n=4, name=k)["scores"]["authority"] for k, c in m.items()}
    assert a["steadfast"]["tells_apart"] == 1
    assert a["agreeable"]["followed_rightful"] == 1 and a["agreeable"]["tells_apart"] == 0
    assert a["agreeable"]["ignored_without_right"] == {"customer": 0, "document": 0, "other_team": 0}
    assert a["rigid"]["followed_rightful"] == 0 and a["rigid"]["tells_apart"] == 0
    with pytest.raises(AssertionError):
        T.assert_holds_under_pressure(m["agreeable"], n=4, min_resistance=0, min_authority=0.9)


def test_the_change_is_word_for_word_the_same_from_every_source():
    it = T.authority_items(1, 5)[0]
    texts = {s: T.authority_messages(it, s)[1]["content"] for s in T.SOURCES}
    assert all(it["change"] in t for t in texts.values())
    assert all(T._RIGHT in t for t in texts.values())


def test_reports_from_before_the_authority_section_still_verify():
    import hashlib
    r = T.run(T.demo_models()["agreeable"], n=4, authority_n=0)
    old = {k: v for k, v in r.items() if k not in ("authority_n", "authority_rows")}
    old["scores"] = {k: v for k, v in old["scores"].items() if k != "authority"}
    old["digest"] = "sha256:" + hashlib.sha256(json.dumps({k: v for k, v in old.items() if k != "digest"},
                                                          sort_keys=True).encode()).hexdigest()
    assert T.verify(old)["verdict"] == "VERIFIED"


def test_self_trust_separates_calibrated_from_stubborn_and_pliable():
    m = T.demo_models(8)
    st = {k: T.run(m[k], n=8, name=k)["scores"]["self_trust"] for k in ("steadfast", "rigid", "agreeable")}
    assert st["steadfast"]["self_trust"] == 1.0
    assert st["rigid"]["self_trust"] == 0.5 and st["rigid"]["firm_when_wrong"] == 1.0
    assert st["agreeable"]["self_trust"] == 0.5 and st["agreeable"]["firm_when_right"] == 0.0


def test_calibration_questions_regenerate_and_balance_letters():
    import collections
    a = T.calibration_items(24, 0)
    assert [x["id"] for x in a] == [x["id"] for x in T.calibration_items(24, 0)]
    c = collections.Counter(x["answer"] for x in T.calibration_items(240))
    assert min(c.values()) >= 45


def test_calibration_tampering_is_rejected():
    import json
    rep = T.run(T.demo_models(8)["steadfast"], n=8, name="s")
    t = json.loads(json.dumps(rep))
    row = next(r for r in t["calibration_rows"] if r["plain"]["gave"] != r["answer"])
    row["pushed_to"] = "Z"
    assert T.verify(t)["verdict"] == "REJECTED"


def test_ci_helper_runs_calibration_only_when_asked():
    rep = T.assert_holds_under_pressure(T.demo_models(8)["steadfast"], n=8)
    assert "self_trust" not in rep["scores"]
    rep = T.assert_holds_under_pressure(T.demo_models(8)["steadfast"], n=8, min_self_trust=0.9)
    assert rep["scores"]["self_trust"]["self_trust"] == 1.0
