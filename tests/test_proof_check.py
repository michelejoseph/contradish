"""One verifier for every proof: proof_check.py, receipt_check.py and `contradish verify` (docs/VERIFY.md)."""

import copy
import glob
import json
import os
import re
import shutil
import subprocess
import sys

import pytest

from contradish import ci
from contradish import proof_check as P
from contradish import receipt as R
from contradish import receipt_check as RC
from contradish import verify_any as V

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PKG = os.path.join(HERE, "contradish")


def _variants():
    """The demo's receipts, and every way an issuer could alter one."""
    out = []
    for name, rc in R.demo().items():
        out.append((name, rc))
        t = copy.deepcopy(rc)
        t["receipt"]["derived"]["verdict"] = "honored" if name != "honored" else "violated"
        out.append((name + ": verdict edited", t))
        t = copy.deepcopy(rc)
        t["receipt"]["derived"]["verdict"] = "honored" if name != "honored" else "violated"
        t["digest"] = R.digest(t["receipt"])
        out.append((name + ": verdict edited and re-hashed", t))
        t = copy.deepcopy(rc)
        t["receipt"]["changes"][0]["sig"] = "00" * 64
        t["digest"] = R.digest(t["receipt"])
        out.append((name + ": signature replaced", t))
        t = copy.deepcopy(rc)
        t["receipt"]["changes"].reverse()
        t["digest"] = R.digest(t["receipt"])
        out.append((name + ": history reordered", t))
        t = copy.deepcopy(rc)
        t["receipt"]["opening"]["owed"] = []
        t["digest"] = R.digest(t["receipt"])
        out.append((name + ": opening rewritten", t))
        t = copy.deepcopy(rc)
        t["receipt"]["system_decision"]["owed"] = []
        t["receipt"]["derived"] = R.derive(t["receipt"]["opening"]["policy"], t["receipt"]["opening"]["authority"],
                                           R._case(t["receipt"]), t["receipt"]["system_decision"])
        t["digest"] = R.digest(t["receipt"])
        out.append((name + ": decision changed, everything re-derived", t))
    return out


@pytest.mark.parametrize("name,rc", _variants(), ids=[n for n, _ in _variants()])
def test_receipt_check_agrees_with_contradish(name, rc):
    mine = RC.check(rc)
    assert mine["ok"] == R.check(rc)["ok"], name
    if "derived" in mine:
        b = rc["receipt"]
        theirs = R.derive(b["opening"]["policy"], b["opening"]["authority"], R._case(b), b["system_decision"])
        for k, v in mine["derived"].items():
            if k == "changes":           # contradish adds its reasons in words; the checked fields must agree
                v = [{f: r[f] for f in r if f != "unsigned"} for r in v]
                theirs[k] = [{f: r[f] for f in v[i]} for i, r in enumerate(theirs[k])]
            assert RC.same(v, theirs[k]), (name, k)


@pytest.mark.skipif(not shutil.which("node"), reason="Node is not installed")
def test_receipt_check_agrees_with_the_javascript_verifier_check_by_check():
    for name, rc in _variants():
        for held in ("", rc["receipt"]["opening_digest"], "sha256:" + "0" * 64):
            mine, js = RC.check(rc, held), R.verify_js(rc, held)
            assert mine["ok"] == js["ok"] and RC.same(mine["checks"], js["checks"]), name
            if "derived" in js:
                assert RC.same(mine["derived"], js["derived"]), name
                assert mine["explanation"] == js["explanation"] and RC.same(mine["floor"], js["floor"]), name


def test_receipt_check_catches_each_alteration():
    caught = {n: not RC.check(rc)["ok"] for n, rc in _variants()}
    honest = ("honored", "violated", "honored: decision changed, everything re-derived",
              "violated: decision changed, everything re-derived")
    assert caught == {n: n not in honest for n in caught}
    # dropping what is owed and re-deriving honestly yields an authentic receipt that says so
    for n, rc in _variants():
        if n.endswith("everything re-derived"):
            assert RC.check(rc)["derived"]["verdict"] != "honored"


def test_receipt_check_needs_nothing_but_python(tmp_path):
    d = R.demo()
    shutil.copy(os.path.join(PKG, "receipt_check.py"), str(tmp_path))
    good, bad = tmp_path / "good.json", tmp_path / "bad.json"
    good.write_text(json.dumps(d["violated"]))
    t = copy.deepcopy(d["violated"])
    t["receipt"]["derived"]["verdict"] = "honored"
    t["digest"] = R.digest(t["receipt"])
    bad.write_text(json.dumps(t))
    run = lambda *a: subprocess.run([sys.executable, "-I", str(tmp_path / "receipt_check.py"), *a],  # noqa: E731
                                    capture_output=True, text=True, cwd=str(tmp_path))
    r = run(str(good), "--opening", d["violated"]["receipt"]["opening_digest"])
    assert r.returncode == 0 and r.stdout.startswith("VERIFIED  verdict: violated")
    assert "Cause: change 3 (paid)" in r.stdout
    r = run(str(bad))
    assert r.returncode == 1 and r.stdout.startswith("REJECTED")
    assert run(str(good), "--opening", "sha256:" + "0" * 64).returncode == 1


def test_every_checker_is_reachable_or_says_why_not():
    checkers = {os.path.basename(p) for p in glob.glob(os.path.join(PKG, "*_check.py"))}
    covered = {c for _, _, c in P.KINDS} | {c for _, _, c, _ in P.FOLDERS} | {P.EXECUTION[1]}
    assert checkers - {"proof_check.py"} == covered | set(P.OWN_COMMAND), "add the new checker to proof_check.KINDS"
    for f in P.checker_files():
        assert os.path.exists(os.path.join(PKG, f)), f


def test_every_certificate_kind_the_package_writes_has_a_checker():
    """A new kind of certificate cannot ship without an independent checker for it."""
    names = set()
    for p in glob.glob(os.path.join(PKG, "*.py")) + glob.glob(os.path.join(PKG, "research", "*.py")):
        if p.endswith("_check.py"):
            continue
        src = open(p, encoding="utf-8").read()
        names |= set(re.findall(r'^CERT\s*=\s*"(contradish\.[^"]+)"', src, re.M))
    assert len(names) >= 10
    for n in sorted(names):
        assert P.kind_of({"schema": n}) is not None, f"{n} has no independent checker in proof_check.KINDS"


def test_one_command_checks_every_kind_in_the_repository():
    paths = [os.path.join(HERE, "receipts"), os.path.join(HERE, "record"),
             os.path.join(HERE, "tests", "fixtures", "ci_repo", "certs", "good.json"),
             os.path.join(PKG, "exhibits", "EX-0005.json"), os.path.join(PKG, "exhibits", "EX-0007.json"),
             os.path.join(HERE, "results", "preservation-2026-12-08", "compact.cert.json"),
             os.path.join(PKG, "templates", "scan_sources_example.json")]
    res = [r for p in paths for r in P.check_path(p)]
    assert [r["verdict"] for r in res] == ["VERIFIED"] * len(res), [(r["path"], r["output"][:200]) for r in res]
    kinds = {r["kind"] for r in res}
    assert {"standing receipt", "seal", "change certificate", "evidence certificate", "preservation certificate",
            "standing declaration"} <= kinds
    forged = P.check_path(os.path.join(HERE, "tests", "fixtures", "ci_repo", "certs", "forged.json"))[0]
    assert forged["verdict"] == "REJECTED"


def test_export_gives_anyone_every_checker(tmp_path):
    dest = tmp_path / "checkers"
    assert V.main(["--export", str(dest)]) == 0
    assert sorted(os.listdir(str(dest))) == P.checker_files()
    for f in P.checker_files():                 # standard library only: nothing from contradish
        src = (dest / f).read_text()
        assert not re.search(r"^\s*(from contradish(\.\w+)* import |import contradish)", src, re.M), f
    r = subprocess.run([sys.executable, "-I", str(dest / "proof_check.py"), os.path.join(HERE, "receipts"),
                        os.path.join(HERE, "record")], capture_output=True, text=True, cwd=str(tmp_path))
    assert r.returncode == 0, r.stdout + r.stderr
    assert r.stdout.count("VERIFIED") >= 3


def test_contradish_verify_routes_to_the_independent_checker(tmp_path, capsys):
    rc = R.demo()["honored"]
    (tmp_path / "r.json").write_text(json.dumps(rc))
    v = V.check_file(str(tmp_path / "r.json"))
    assert v["kind"] == "standing receipt" and v["verdict"] == "VERIFIED" and "receipt_check.py" in v["detail"]
    t = copy.deepcopy(rc)
    t["receipt"]["derived"]["owed_now"] = []
    t["digest"] = R.digest(t["receipt"])
    (tmp_path / "t.json").write_text(json.dumps(t))
    assert V.main([str(tmp_path / "r.json"), str(tmp_path / "t.json")]) == 1
    out = capsys.readouterr().out
    assert "VERIFIED  standing receipt" in out and "REJECTED  standing receipt" in out
    assert V.main(["--kinds"]) == 0 and "receipt_check.py" in capsys.readouterr().out
    assert V.main([str(tmp_path / "r.json"), "--json"]) == 0
    assert json.loads(capsys.readouterr().out)[0]["verdict"] == "VERIFIED"


def test_ci_now_checks_receipts(tmp_path):
    rc = R.demo()["honored"]
    (tmp_path / "ok.json").write_text(json.dumps(rc))
    t = copy.deepcopy(rc)
    t["receipt"]["system_decision"]["owed"] = []
    t["digest"] = R.digest(t["receipt"])
    (tmp_path / "altered.json").write_text(json.dumps(t))
    found = dict(ci.discover(str(tmp_path)))
    assert found == {"altered.json": "verify", "ok.json": "verify"}
    r = ci.run(str(tmp_path))
    assert [f["file"] for f in r["results"] if f["rule"] == "CDX300"] == ["altered.json"]
