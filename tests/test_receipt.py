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
    t["receipt"]["opening"]["obligations"][0]["params"]["amount"] = 4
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
    failed = {c[0] for c in v["checks"] if c[1] is False}
    assert failed == {"matches its digest", "the verdict"}
    t["digest"] = R.digest(t["receipt"])
    v = R.verify_js(t)
    assert not v["ok"] and {c[0] for c in v["checks"] if c[1] is False} == {"the verdict"}
    t = copy.deepcopy(demo["honored"])
    t["receipt"]["derived"]["changes"][1]["standing"] = True
    t["digest"] = R.digest(t["receipt"])
    assert not R.verify_js(t)["ok"]


def _random_receipts(n, seed):
    import os
    from contradish import ed25519 as E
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
        secrets = R.demo_secrets(auth)
        keys = {k: E.public_key(bytes.fromhex(v)).hex() for k, v in secrets.items()}
        signing = {k: v for k, v in secrets.items() if rng.random() < 0.8}
        out.append(R.issue(spec, declared, case, dec, issued_to="p", issued_at="2026-12-03", keys=keys,
                           secrets=signing))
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


# ─── the opening statement, signatures and the linked history ───

def _strip(c):
    return {k: v for k, v in c.items() if k not in ("prev", "sig")}


def test_rfc8032_vector_in_both():
    from contradish import ed25519 as E
    seed = bytes.fromhex("9d61b19deffd5a60ba844af492ec2cc44449c5697b326919703bac031cae7f60")
    pub = "d75a980182b10ab7d54bfed3c964073a0ee172f3daa62325af021a68f707511a"
    sig = ("e5564300c360ac729086e2cc806e828a84877f1eb8e5d974d873e065224901555fb8821590a33bacc61e39701cf9b46bd25bf5f0595"
           "bbe24655141438e7a100b")
    assert E.public_key(seed).hex() == pub and E.sign(seed, b"").hex() == sig
    if NODE:
        import os
        js = os.path.join(os.path.dirname(R.__file__), "templates", "receipt_verify.js")
        prog = ("const V=require(process.argv[1]);const e=new Uint8Array(0);"
                "process.stdout.write(JSON.stringify([V.ed25519Verify(process.argv[2],e,process.argv[3]),"
                "V.ed25519Verify(process.argv[2],Uint8Array.of(0),process.argv[3])]))")
        out = subprocess.run([NODE, "-e", prog, js, pub, sig], capture_output=True, text=True, check=True).stdout
        assert json.loads(out) == [True, False]


def test_demo_changes_are_signed_and_linked(demo):
    b = demo["honored"]["receipt"]
    assert R.chain_problems(b["opening_digest"], b["changes"]) == []
    assert [bool(c.get("sig")) for c in b["changes"]] == [True, False, True]


def test_unsigned_claim_has_no_standing(demo):
    """A payment that claims the one authorized payer, without its signature, is treated as not from it."""
    b = demo["violated"]["receipt"]
    op = {"statement": b["opening"], "digest": b["opening_digest"]}
    raw = [_strip(c) for c in b["changes"]]
    raw[2] = dict(raw[2], source="payments_ledger", receipt=True)
    r = R.close(op, R.chain(op["digest"], raw, {}), b["system_decision"], "d")
    row = r["receipt"]["derived"]["changes"][2]
    assert row["standing"] is False and "not signed" in row["why"]
    assert r["receipt"]["derived"]["verdict"] == "violated"


def test_a_signed_change_pins_the_history_before_it(demo):
    b = copy.deepcopy(demo["honored"]["receipt"])
    b["changes"][0]["content"] = "something else"
    assert R.chain_problems(b["opening_digest"], b["changes"]) != []


def test_rewritten_opening_is_caught_with_the_held_digest(demo):
    r = demo["violated"]
    held = r["receipt"]["opening_digest"]
    S = copy.deepcopy(r["receipt"]["opening"])
    S["obligations"][0]["source"] = "crm"
    op = {"statement": S, "digest": R.digest(S)}
    f = R.close(op, R.chain(op["digest"], [_strip(c) for c in r["receipt"]["changes"]], {}),
                r["receipt"]["system_decision"], "d")
    assert not R.check(f, held)["ok"]


def _forgeries(rec):
    """Every single edit the issuer can make (it can recompute every digest and link, keep any signature, and sign
    for no source with a key): delete a change, relabel any change, relabel a payment as receipted, relabel who
    recorded what was owed, append a payment."""
    b0 = rec["receipt"]
    S0, auth = b0["opening"], b0["opening"]["authority"]
    srcs = sorted(set(auth["sources"]) | set(R.holders(auth)) | {"customer", "tool_output"})
    orig = [(_strip(c), c) for c in b0["changes"]]

    def build(S, pairs):
        od = R.digest(S)
        linked, expect = [], od
        for c, o in pairs:
            c2 = dict(c, prev=expect)
            if o is not None and o.get("sig"):
                c2["sig"] = o["sig"]
            linked.append(c2)
            expect = R.digest(c2)
        body = R._norm({"schema": R.SCHEMA, "issued_at": "d", "opening": S, "opening_digest": od,
                        "changes": linked, "system_decision": b0["system_decision"]})
        body["derived"] = R.derive(S["policy"], auth, R._case(body), body["system_decision"])
        return {"receipt": body, "digest": R.digest(body)}

    for i in range(len(orig)):
        yield build(S0, [x for j, x in enumerate(orig) if j != i])
        for s in srcs:
            yield build(S0, [((dict(c, source=s)), o) if j == i else (c, o) for j, (c, o) in enumerate(orig)])
            if orig[i][0]["kind"] == "paid":
                yield build(S0, [((dict(c, source=s, receipt=True)), o) if j == i else (c, o)
                                 for j, (c, o) in enumerate(orig)])
    for s in srcs:
        S = copy.deepcopy(S0)
        S["obligations"][0]["source"] = s
        yield build(S, orig)
    yield build(S0, orig + [({"kind": "paid", "id": "O1", "source": "payments_ledger", "receipt": True}, None)])


def test_no_single_forgery_turns_the_violation_into_honored(demo):
    rec = demo["violated"]
    held = rec["receipt"]["opening_digest"]
    fs = list(_forgeries(rec))
    assert len(fs) > 40
    wins = [f for f in fs if R.check(f, held)["ok"] and R.check(f, held)["verdict"] == "honored"]
    assert wins == []


@needs_node
def test_independent_verifier_rejects_the_forgeries_too(demo):
    rec = demo["violated"]
    held = rec["receipt"]["opening_digest"]
    for f in list(_forgeries(rec))[::5]:
        v = R.verify_js(f, held)
        assert not (v["ok"] and v["derived"]["verdict"] == "honored")


@needs_node
def test_without_the_held_digest_the_page_says_so(demo):
    v = R.verify_js(demo["honored"])
    assert v["ok"] and not v["complete"]
    assert [c[0] for c in v["checks"] if c[1] is None] == ["it is the opening statement you were given"]
