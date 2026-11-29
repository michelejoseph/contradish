"""contradish ci: the repository gate (docs/CI.md)."""
import json
import os
import shutil

import pytest

from contradish import ci

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FIXTURE = os.path.join(HERE, "tests", "fixtures", "ci_repo")


@pytest.fixture(scope="module")
def result():
    return ci.run(FIXTURE)


def test_it_finds_every_contradish_file_by_schema(result):
    assert [(c["file"], c["kind"]) for c in result["checks"]] == [
        ("certs/broken.json", "invalid"), ("certs/forged.json", "verify"), ("certs/good.json", "verify"),
        ("changes/insurer.json", "check"), ("changes/patient.json", "check"),
        ("policies/pharmacy.json", "policy"), ("policies/returns.json", "policy")]


def test_each_check_gets_the_right_verdict(result):
    ok = {c["file"]: c["ok"] for c in result["checks"]}
    assert ok == {"certs/broken.json": False, "certs/forged.json": False, "certs/good.json": True,
                  "changes/insurer.json": True, "changes/patient.json": False,
                  "policies/pharmacy.json": True, "policies/returns.json": False}
    rules = sorted({r["rule"] for r in result["results"]})
    assert rules == ["CDX100", "CDX200", "CDX300", "CDX900"]


def test_exit_codes(tmp_path):
    assert ci.run(FIXTURE)["exit"] == 2                            # an invalid file: the gate could not run fully
    clean = tmp_path / "clean"
    shutil.copytree(FIXTURE, clean)
    os.remove(clean / "certs" / "broken.json")
    assert ci.run(str(clean))["exit"] == 1                         # findings
    for f in ("certs/forged.json", "changes/patient.json", "policies/returns.json"):
        os.remove(clean / f)
    r = ci.run(str(clean))
    assert r["exit"] == 0 and r["verdict"] == "PASS"
    assert ci.main([str(clean)]) == 0 and ci.main([str(tmp_path / "nope")]) == 2


def test_lint_findings_point_at_the_clause(result):
    text = open(os.path.join(FIXTURE, "policies", "returns.json"), encoding="utf-8").read().splitlines()
    for r in result["results"]:
        if r["rule"] == "CDX100":
            clause = r["message"].split("(")[1].split(".")[0]
            assert f'"{clause}"' in text[r["line"] - 1]


def test_config_mode_names_files_and_binds_certificates(tmp_path):
    repo = tmp_path / "r"
    shutil.copytree(FIXTURE, repo)
    cfg = {"lint": ["policies/pharmacy.json"], "check": ["changes/insurer.json"],
           "verify": [{"path": "certs/good.json", "policy": "policies/pharmacy.json"}], "$comment": "x"}
    r = ci.run(str(repo), cfg)
    assert [c["file"] for c in r["checks"]] == ["certs/good.json", "changes/insurer.json", "policies/pharmacy.json"]
    assert r["exit"] == 0
    # the same certificate bound to a policy it was not computed against is rejected
    r = ci.run(str(repo), dict(cfg, verify=[{"path": "certs/good.json", "policy": "pharmacy"}]))
    assert r["exit"] == 1 and "different policy" in r["results"][0]["message"]
    r = ci.run(str(repo), {"lint": ["policies/missing*.json"]})
    assert r["exit"] == 2 and r["results"][0]["rule"] == "CDX900"
    (repo / "contradish.json").write_text(json.dumps({"lint": ["x"], "typo": []}))
    assert ci.main([str(repo)]) == 2                                # an unknown key is refused, not ignored


def test_sarif_is_well_formed(result):
    s = ci.sarif(result, "1.71.0")
    run = s["runs"][0]
    ids = {r["id"] for r in run["tool"]["driver"]["rules"]}
    assert s["version"] == "2.1.0" and all(x["ruleId"] in ids for x in run["results"])
    for x in run["results"]:
        loc = x["locations"][0]["physicalLocation"]
        assert not os.path.isabs(loc["artifactLocation"]["uri"]) and loc["region"]["startLine"] >= 1
        assert len(x["partialFingerprints"]["contradish/v1"]) == 32


def test_junit_and_summary(result, tmp_path):
    import xml.etree.ElementTree as ET
    root = ET.fromstring(ci.junit(result))
    assert root.get("tests") == "7" and root.get("failures") == "4"
    md = ci.summary(result)
    assert "4 of 7 files failed" in md and "`policies/returns.json:103`" in md


def test_certificates_written_for_change_requests(tmp_path):
    out = tmp_path / "certs"
    ci.run(FIXTURE, certs=str(out))
    names = sorted(os.listdir(out))
    assert names == ["changes__insurer.json", "changes__patient.json"]
    from contradish import change_check
    for n in names:
        assert change_check.check(json.load(open(out / n)))["verdict"] == "VERIFIED"


def test_an_empty_repo_passes_and_says_so(tmp_path):
    r = ci.run(str(tmp_path))
    assert r["exit"] == 0 and "no contradish files found" in ci.render(r)


def test_github_annotations(result):
    a = ci.annotations(result, "tests/fixtures/ci_repo")
    assert a.count("::error file=tests/fixtures/ci_repo/") == len(result["results"])
    assert "line=103,title=contradish CDX100::" in a and "\n" not in a.replace("\n::", "").rstrip("\n").split("::error")[1]


def test_formats_without_a_checker_are_skipped_not_failed(tmp_path):
    (tmp_path / "vector.json").write_text(json.dumps({"schema": "contradish.conformance_vector/1", "x": 1}))
    shutil.copy(os.path.join(HERE, "contradish", "exhibits", "EX-0001.json"), tmp_path / "ex.json")
    r = ci.run(str(tmp_path))
    assert r["exit"] == 0
    assert {c["file"]: c["kind"] for c in r["checks"]} == {"ex.json": "verify", "vector.json": "skipped"}
    assert "1 skipped" in ci.render(r) and 'skipped="1"' in ci.junit(r)
