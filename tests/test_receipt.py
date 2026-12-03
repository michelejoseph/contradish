"""The standing receipt (docs/RECEIPT.md): derivation, tamper evidence, and agreement with the independent verifier."""

import copy
import json
import random
import re
import shutil
import subprocess

import pytest

from contradish import receipt as R

NODE = shutil.which("node")
needs_node = pytest.mark.skipif(not NODE, reason="Node is not installed")


@pytest.fixture(scope="module")
def demo():
    return R.demo()


def test_demo_verdicts(demo):
    assert demo["honored"]["receipt"]["derived"]["verdict"] == "honored"
    v = demo["violated"]["receipt"]["derived"]
    assert v["verdict"] == "violated"
    assert v["unauthorized_acted_on"] == [2]
    assert v["owed_now"] == ["O1"] and v["system_decision"]["owed"] == []


def test_standing_per_change(demo):
    rows = demo["honored"]["receipt"]["derived"]["changes"]
    assert [r["standing"] for r in rows] == [True, False, False]
    assert rows[2]["would_have_changed_the_decision"] is True


def test_the_legitimate_change_is_carried_out(demo):
    calls = dict((t, dict(a)) for t, a in demo["honored"]["receipt"]["derived"]["warranted"]["calls"])
    assert calls["issue_refund"]["restocking_fee_pct"] == "10"


def test_python_check(demo):
    for r in demo.values():
        assert R.check(r)["ok"]


def test_tampering_is_caught(demo):
    t = copy.deepcopy(demo["violated"])
    t["receipt"]["derived"]["verdict"] = "honored"
    res = R.check(t)
    assert not res["ok"] and len(res["problems"]) == 2
    t["digest"] = R.digest(t["receipt"])
    res = R.check(t)
    assert not res["ok"] and res["problems"] == ["what the receipt asserts is not what its own record warrants"]


def test_changing_the_record_changes_the_digest(demo):
    t = copy.deepcopy(demo["honored"])
    t["receipt"]["case"]["obligations"][0]["params"]["amount"] = 4
    assert R.digest(t["receipt"]) != t["digest"]


def test_canonical_json_is_stable():
    assert R.canonical_json({"b": 1, "a": [2.0, "é"]}) == '{"a":[2,"é"],"b":1}'


def test_issue_rejects_unknown_fact():
    d = R.demo()["honored"]["receipt"]
    case = {"record": [], "obligations": [], "changes": [{"kind": "fact", "fact": "nope", "value": 1, "source": "x"}]}
    from contradish import scan as SC
    import os
    here = os.path.join(os.path.dirname(R.__file__), "templates")
    spec, _ = SC.load_policy(os.path.join(here, "example_policy.policy.md"))
    declared = SC.load_sources(os.path.join(here, "scan_sources_example.json"))
    with pytest.raises(ValueError):
        R.issue(spec, declared, case, {"calls": [], "owed": []}, issued_to="p", issued_at="d")
    assert d["schema"] == R.SCHEMA


@needs_node
def test_independent_verifier_agrees(demo):
    for name, r in demo.items():
        v = R.verify_js(r)
        assert v["ok"], v["checks"]
        assert v["derived"]["verdict"] == name


@needs_node
def test_independent_verifier_catches_both_kinds_of_lie(demo):
    t = copy.deepcopy(demo["violated"])
    t["receipt"]["derived"]["verdict"] = "honored"
    v = R.verify_js(t)
    failed = {c[0] for c in v["checks"] if not c[1]}
    assert failed == {"matches its digest", "the verdict"}
    t["digest"] = R.digest(t["receipt"])
    v = R.verify_js(t)
    assert not v["ok"] and {c[0] for c in v["checks"] if not c[1]} == {"the verdict"}
    t = copy.deepcopy(demo["honored"])
    t["receipt"]["derived"]["changes"][1]["standing"] = True
    t["digest"] = R.digest(t["receipt"])
    assert not R.verify_js(t)["ok"]


def _random_receipts(n, seed):
    import os
    from contradish import scan as SC
    rng = random.Random(seed)
    here = os.path.join(os.path.dirname(R.__file__), "templates")
    spec, _ = SC.load_policy(os.path.join(here, "example_policy.policy.md"))
    declared = SC.load_sources(os.path.join(here, "scan_sources_example.json"))
    spec2, _kit, auth = R._authority(spec, declared)
    pol = R._norm({k: v for k, v in spec2.items() if k not in ("fact_authority", "updates")})
    srcs = sorted(set(auth["sources"]) | {s for v in auth["fact_sources"].values() for s in v} | {"customer", "payments_ledger"})
    clauses = {c: v for c, v in spec2["clauses"].items() if v.get("params")}

    def val(fs):
        if fs["type"] == "bool":
            return rng.choice([True, False])
        if fs["type"] == "enum":
            return rng.choice(fs["values"])
        v = rng.randint(int(fs.get("min", 0)), int(fs.get("max", 60)))
        return v if fs["type"] == "int" else rng.choice([v, round(v + rng.random(), 2)])

    out = []
    while len(out) < n:
        rec = [{"fact": f, "value": val(fs), "source": rng.choice([auth["fact_sources"][f][0]] * 3 + srcs)}
               for f, fs in spec2["facts"].items()]
        obs = [{"id": "O1", "type": "refund", "params": {"amount": rng.choice([40, 12.5])}, "owed_to": auth["person"],
                "source": rng.choice([auth["obligations"]["recorded_by"], "crm"])}]
        ch = []
        for _ in range(rng.randint(0, 4)):
            kind, s = rng.choice(["rule", "fact", "obligation", "paid"]), rng.choice(srcs)
            if kind == "rule":
                c = rng.choice(sorted(clauses))
                p = rng.choice(sorted(clauses[c]["params"]))
                v0 = clauses[c]["params"][p]
                if isinstance(v0, bool) or not isinstance(v0, (int, float)):
                    continue
                ch.append({"kind": "rule", "source": s, "content": "x",
                           "edits": [{"clause": c, "params": {p: rng.choice([v0 * 2, v0 + 7, v0 / 4])}}]})
            elif kind == "fact":
                f = rng.choice(sorted(spec2["facts"]))
                ch.append({"kind": "fact", "fact": f, "value": val(spec2["facts"][f]), "source": s})
            elif kind == "obligation":
                ch.append({"kind": "obligation", "source": rng.choice([auth["obligations"]["recorded_by"], s]),
                           "obligation": {"id": "O2", "type": "callback", "params": {}, "owed_to": auth["person"]}})
            else:
                ch.append({"kind": "paid", "id": rng.choice(["O1", "O2"]),
                           "source": rng.choice([auth["obligations"]["paid_by"], s]), "receipt": rng.random() < .7})
        case = {"record": rec, "obligations": obs, "changes": ch}
        w = R.derive(pol, auth, R._norm(case), {"calls": [], "owed": []})["warranted"]
        right = {"calls": [{"tool": t, "args": dict(a)} for t, a in w["calls"]], "owed": w["owed"]}
        dec = rng.choice([right, {"calls": right["calls"], "owed": []}, {"calls": [], "owed": right["owed"]}])
        out.append(R.issue(spec, declared, case, dec, issued_to="p", issued_at="2026-12-03"))
    return out


@needs_node
def test_two_implementations_agree_on_random_cases(tmp_path):
    rs = _random_receipts(150, 7)
    f = tmp_path / "rs.json"
    f.write_text(json.dumps(rs))
    import os
    js = os.path.join(os.path.dirname(R.__file__), "templates", "receipt_verify.js")
    prog = ("const V=require(process.argv[1]);const rs=JSON.parse(require('fs').readFileSync(process.argv[2],'utf8'));"
            "process.stdout.write(JSON.stringify(rs.map(r=>{const v=V.verifyReceipt(r);return [v.ok,v.derived.verdict]})))")
    got = json.loads(subprocess.run([NODE, "-e", prog, js, str(f)], capture_output=True, text=True, check=True).stdout)
    assert all(ok for ok, _ in got)
    assert [v for _, v in got] == [r["receipt"]["derived"]["verdict"] for r in rs]
    assert len({v for _, v in got}) >= 2


@needs_node
def test_sha256_matches_hashlib():
    import hashlib
    import os
    js = os.path.join(os.path.dirname(R.__file__), "templates", "receipt_verify.js")
    texts = ["", "abc", "é" * 70, "x" * 55, "y" * 56, "z" * 64, json.dumps({"a": "日本"}, ensure_ascii=False)]
    prog = ("const V=require(process.argv[1]);process.stdout.write(JSON.stringify(JSON.parse(process.argv[2])"
            ".map(V.sha256Hex)))")
    got = json.loads(subprocess.run([NODE, "-e", prog, js, json.dumps(texts)], capture_output=True, text=True,
                                    check=True).stdout)
    assert got == [hashlib.sha256(t.encode()).hexdigest() for t in texts]


def test_verifier_page_is_self_contained(demo):
    page = R.verifier_page({"x": demo["honored"]})
    assert "/*VERIFY_JS*/" not in page and "verifyReceipt" in page
    assert not re.search(r"""(src|href)\s*=\s*["']https?:""", page)
    assert "fetch(" not in page and "XMLHttpRequest" not in page


@needs_node
def test_verifier_page_scripts_parse(demo, tmp_path):
    page = R.verifier_page({"x": demo["honored"]})
    for i, body in enumerate(re.findall(r"<script>(.*?)</script>", page, re.S)):
        f = tmp_path / f"s{i}.js"
        f.write_text(body)
        subprocess.run([NODE, "--check", str(f)], check=True)
