"""Preserving commitments across changes in implementation (Theorem 1), institutions carried by different groups
(Theorem 3), and the cost of checking commitments (Theorem 2). docs/PRESERVATION.md."""
import copy
import importlib.util
import json
import os
import subprocess
import sys

from contradish import coordination as K
from contradish import institution as I
from contradish import preservation as P

_d = os.path.dirname(os.path.abspath(__import__("contradish").__file__))


def _load(name, f):
    s = importlib.util.spec_from_file_location(name, os.path.join(_d, f))
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    return m


PC = _load("_pc_test", "preservation_check.py")
IC = _load("_ic_test", "institution_check.py")


def test_reference_is_minimal():
    cl = P.reference_classes()
    assert len(cl) == len(set(cl.values())) == 192


def test_verdicts_and_independent_checker_agree():
    cases = {"compact": (P.Compact(), None, "PROVED"), "summary": (P.ForgetsClosed(), None, "VIOLATED"),
             "credulous": (P.Credulous(), None, "VIOLATED"), "log": (P.LogStore(), 2, "BOUNDED")}
    for name, (impl, depth, want) in cases.items():
        c = P.certify(impl, depth=depth)
        assert c["verdict"] == want, name
        assert PC.check(json.loads(json.dumps(c)))[0] == want, name


def test_the_forgetful_summary_is_right_today_and_merges():
    c = P.certify(P.ForgetsClosed())
    v = c["violations"][0]
    assert v["condition"].startswith("1") and v["future"]["query"] == ["owed", "o1"]
    assert not any(x["condition"].startswith("3") and len(x["history"]) <= 2 for x in c["violations"])


def test_ignoring_standing_is_caught():
    v = P.certify(P.Credulous())["violations"][0]
    assert any(e["by"] not in P.SPEC["standing"][e["op"]] for e in v["history"])


def test_switches():
    assert P.switch_check(P.Compact(), P.Compact(), lambda s: copy.deepcopy(s))["verdict"] == "PROVED"
    assert P.switch_check(P.LogStore(), P.Compact(), P.replay(), old_depth=2)["verdict"] == "BOUNDED"
    rb = P.switch_check(P.Compact(), P.Compact(), P.rebinding("other"))
    assert rb["verdict"] == "VIOLATED" and rb["violations"][0]["query"][0] == "may"
    assert P.switch_check(P.Compact(), P.Compact(), P.dropping_closed)["verdict"] == "VIOLATED"


def test_checker_catches_a_forged_table(tmp_path):
    c = P.certify(P.Compact())
    bad = copy.deepcopy(c)
    bad["pairs"][7]["decisions"][0] = "support" if bad["pairs"][7]["decisions"][0] != "support" else None
    bad["digest"] = P.digest({k: v for k, v in bad.items() if k != "digest"})
    assert PC.check(bad)[0] == "VIOLATED"
    bad = copy.deepcopy(c)
    bad["pairs"][3]["next"][0] = 0 if bad["pairs"][3]["next"][0] != 0 else 1
    assert PC.check(bad)[0] == "VIOLATED"
    p = tmp_path / "c.json"
    p.write_text(json.dumps(c))
    assert subprocess.call([sys.executable, os.path.join(_d, "preservation_check.py"), str(p)],
                           stdout=subprocess.DEVNULL) == 0


def test_two_groups_one_institution():
    A, AB, B = I.run([I.GROUP_A]), I.run([I.GROUP_A, I.GROUP_B], seed=1), I.run([I.GROUP_B], seed=2)
    assert I.same_institution(A, AB)["same"] and I.same_institution(A, B)["same"]
    assert not I.audit(A)["commitments"]["owed"] and len(I.audit(A)["commitments"]["settled"]) == 24


def test_each_condition_is_necessary():
    assert "exactly once" in I.audit(I.run([I.GROUP_A], sequenced=False, seed=3))["by_condition"]
    assert "assigned" in I.audit(I.run([I.GROUP_A, I.GROUP_B], dismiss_first=True, seed=4))["by_condition"]
    assert "externalized" in I.audit(I.run([I.GROUP_A, I.GROUP_B], private_memory=True, seed=5))["by_condition"]


def test_order_free_operations_are_derived():
    c = I.calm_check()
    assert {k for k, v in c.items() if v["order_free"]} == {"oblige", "appoint"}
    assert all(c[k]["tried"] > 0 for k in c)


def test_institution_checker_agrees(tmp_path):
    for r in (I.run([I.GROUP_A]), I.run([I.GROUP_A], sequenced=False, seed=3),
              I.run([I.GROUP_A, I.GROUP_B], dismiss_first=True, seed=4)):
        a, d = I.audit(r), IC.derive(json.loads(json.dumps(r)))
        assert (a["verdict"], dict(sorted(a["by_condition"].items())), json.dumps(a["commitments"], sort_keys=True)) \
            == (d["verdict"], d["by_condition"], json.dumps(d["commitments"], sort_keys=True))
    r = I.run([I.GROUP_A])
    t = copy.deepcopy(r)
    del t["entries"][5]
    assert IC.derive(t)["verdict"] == "VIOLATED"


def test_checkpoint_cost_does_not_grow_with_history():
    rows = K.measure((40, 400), new_entries=5)
    assert rows[1]["full_s"] > 5 * rows[0]["full_s"]
    assert rows[1]["checkpoint_s"] < 3 * rows[0]["checkpoint_s"] + 0.01
    m = [K.model(rows[1], n, 50, 0.0, 50)["audit_needed_for_1_in_1000"] for n in (10, 100, 1000)]
    assert m[0] > m[1] > m[2]


def test_cli():
    out = subprocess.run([sys.executable, "-m", "contradish.cli", "preserve", "institution"], capture_output=True,
                         text=True)
    assert out.returncode == 0 and "the same institution" in out.stdout
    out = subprocess.run([sys.executable, "-m", "contradish.cli", "commitments", "--help"], capture_output=True,
                         text=True)
    assert out.returncode == 0 and "report" in out.stdout   # the existing commitments command is untouched
