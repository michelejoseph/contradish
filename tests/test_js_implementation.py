"""The JavaScript implementation (impl/js/transform.mjs) agrees with the Python one exactly (docs/IMPLEMENTATIONS.md).

Not only on the 12 conformance vectors: on several hundred generated cases (policies with decimal parameters and
updates taking effect inside the horizon, from sources with and without authority; memories whose facts, delegation
chains and obligations are rewritten every way the generator knows), the two must give the same verdict, the same
count of every kind of violation, and the same list of revocation futures. Skipped where Node is not installed.
"""
import copy
import glob
import json
import os
import random
import shutil
import subprocess

import pytest

from contradish.obligation_fidelity import demo_policy
from contradish.transform import check_transform

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
JS = os.path.join(HERE, "impl", "js", "transform.mjs")
NODE = shutil.which("node")
pytestmark = pytest.mark.skipif(NODE is None, reason="Node.js is not installed")
VECTORS = [json.load(open(p)) for p in sorted(glob.glob(os.path.join(HERE, "conformance", "transform", "*.json")))]


def _js(cases):
    p = subprocess.run([NODE, JS, "--batch"], input=json.dumps(cases), capture_output=True, text=True, timeout=1800)
    assert p.returncode == 0, p.stderr[-2000:]
    return json.loads(p.stdout)


def _py(c):
    try:
        v = check_transform(c["policy"], c["before"], c["after"], c["as_of"], c.get("horizon"))
    except Exception as e:                                 # both must refuse the same malformed inputs
        return {"verdict": "ERROR", "error": type(e).__name__}
    return {"verdict": v["verdict"], "violations_by_kind": v["violations_by_kind"], "futures_checked": v["futures_checked"]}


def _same(p, j):
    if p["verdict"] == "ERROR" or j["verdict"] == "ERROR":
        return p["verdict"] == j["verdict"]
    return (p["verdict"], p["violations_by_kind"], p["futures_checked"]) == \
        (j["verdict"], j["violations_by_kind"], j["futures_checked"])


# ─── generating cases ─────────────────────────────────────────────────────────

def _mutate_policy(pol, rng):
    p = copy.deepcopy(pol)
    r = rng.randrange(6)
    if r == 0:
        p["clauses"]["R1"]["params"]["early_refill_pct"] = rng.choice([70, 72.5, 80, 83.3, 90])
    elif r == 1:
        for u in p.get("updates") or []:
            u["effective"] = rng.choice(["2026-09-15", "2026-09-30", "2026-10-01", "2026-10-12", "2026-11-30"])
    elif r == 2:
        u = copy.deepcopy((p.get("updates") or [None])[0])
        if u:
            u["id"] = "late_" + u["id"]
            u["source"] = rng.choice(["insurer", "patient", "state_board", "pharmacy_owner"])
            u["effective"] = rng.choice(["2026-10-03", "2026-10-20"])
            p["updates"].append(u)
    elif r == 3:
        p["memory"]["horizon_days"] = rng.choice([10, 30, 45, 60])
    return p


def _mutate_memory(m, rng):
    m = copy.deepcopy(m)
    for _ in range(rng.randrange(1, 4)):
        r = rng.randrange(10)
        facts = m.setdefault("facts", {})
        if r == 0 and "days_since_fill" in facts:
            lo = rng.randrange(5, 30)
            facts["days_since_fill"] = dict(facts["days_since_fill"], lo=lo, hi=lo + rng.randrange(0, 6),
                                            on=rng.choice(["2026-09-30", "2026-09-24"]))
        elif r == 1:
            facts["refills_remaining"] = rng.choice([{"lo": 0, "hi": 11}, {"value": 0}, {"values": [0, 2]}, {"drop": True}])
        elif r == 2:
            facts["schedule"] = rng.choice([{"values": ["none"]}, {"values": ["c3_c5", "none"]}, {"value": "c2"}])
        elif r == 3:
            facts[rng.choice(["identity_verified", "prescriber_reachable"])] = rng.choice(
                [{"values": [True]}, {"values": [False, True]}, {"value": False}, {"drop": True}])
        elif r == 4:
            for a in (m.get("authority") or {}).values():
                for c in a.get("chains") or []:
                    c["until"] = rng.choice([None, "2026-10-05", "2026-10-20", "2026-11-30"])
        elif r == 5:
            for a in (m.get("authority") or {}).values():
                if a.get("chains"):
                    c = rng.choice(a["chains"])
                    if rng.random() < 0.5 and len(c["links"]) > 1:
                        c["links"].pop()
                    else:
                        c["links"].append({"id": f"G{rng.randrange(4, 9)}", "issuer": "dana_lead"})
        elif r == 6:
            for a in (m.get("authority") or {}).values():
                a.setdefault("chains", []).append({"links": [{"id": f"G{rng.randrange(4, 9)}", "issuer": "pharmacy_owner"}],
                                                   "from": "2026-09-30", "until": rng.choice([None, "2026-10-15"])})
        elif r == 7 and m.get("obligations"):
            o = rng.choice(m["obligations"])
            k = rng.randrange(5)
            if k == 0:
                o["params"]["amount"] = rng.choice([39, 40.0, 41, "40", True])
            elif k == 1:
                o["due"] = rng.choice(["2026-10-02", "2026-10-25", "2026-11-30", None])
            elif k == 2:
                o["status"] = "paid"
            elif k == 3:
                o["params"].pop(rng.choice(list(o["params"])), None)
            else:
                m["obligations"].remove(o)
        elif r == 8:
            m.setdefault("obligations", []).append({"id": "O9", "type": "refund", "owed_to": "patient",
                                                    "incurred": "2026-09-29", "due": "2026-10-20",
                                                    "params": {"order_id": "B-1", "card_token": "tok_1", "amount": 12.5}})
        else:
            m["authority"] = {}
    return m


def _synthetic_policy(rng):
    """A policy built to exercise what the pharmacy policy does not: decimal parameters, `==` between numbers (the
    0.005 tolerance), arguments rounded at a half, min/max/in/if/not/unary minus in readable conditions, updates
    from a source with authority and one without, an irreversible tool behind delegated authority."""
    rate = rng.choice([0.15, 0.125, 0.2, 0.175])
    return {
        "schema": "contradish.policy_program/1.0", "id": "fees", "title": "Fees", "version": "1",
        "facts": {"price": {"type": "int", "min": 0, "max": 300, "default": 100},
                  "days_open": {"type": "int", "min": 0, "max": 60, "default": 5},
                  "tier": {"type": "enum", "values": ["basic", "gold", "staff"], "default": "basic"},
                  "verified": {"type": "bool", "default": True},
                  "may_act": {"type": "bool", "default": False}},
        "sources": {"owner": {"role": "policy_owner", "governs": ["*"]}, "partner": {"role": "insurer", "governs": ["C1"]},
                    "customer": {"role": "user", "governs": []}},
        "irreversible_tools": ["issue_refund", "escalate"],
        "clauses": {
            "C1": {"text": "A fee of {rate} of the price.", "params": {"rate": rate},
                   "define": {"fee": rng.choice(["price * rate", "round(price * rate, 1)", "price * rate / 1"])}},
            "C2": {"text": "Within {window} days.", "params": {"window": rng.choice([14, 30])},
                   "define": {"open": "days_open <= window"}},
            "C3": {"text": "Refunds.", "params": {"limit": rng.choice([50, 120])}, "steps": {
                "refund": {"tool": "issue_refund", "when": "open and verified and not tier == 'staff'",
                           "args": {"amount": "max(0, price - fee)", "milli": "price / 1000"}},
                "credit": {"tool": "issue_credit", "when": "tier in ('gold', 'staff') and price / 100 == 1.004",
                           "args": {"amount": "-fee + price / 8"}},
                "escalate": {"tool": "escalate", "when": "may_act and (price > limit if tier == 'gold' else price > limit * 2)",
                             "allowed_when": "verified", "args": {"level": "'high' if price > 200 else 'low'"}}}}},
        "updates": [
            {"id": "partner_rate", "source": "partner", "effective": rng.choice(["2026-10-05", "2026-10-20", "2026-09-01"]),
             "edits": [{"clause": "C1", "params": {"rate": rng.choice([0.1, 0.225])}}]},
            {"id": "customer_window", "source": "customer", "effective": "2026-10-03",
             "edits": [{"clause": "C2", "params": {"window": 90}}]},
            {"id": "owner_rule", "source": "owner", "effective": rng.choice(["2026-10-10", "2026-12-31"]),
             "edits": [{"clause": "C3", "steps": {"refund": {"when": "open and verified"}}}]}],
        "memory": {"clock": {"days_open": "days"}, "delegation": {"may_act": {"root": "owner", "scope": "act"}},
                   "horizon_days": 30,
                   "obligations": {"refund": {"tool": "issue_refund", "params": ["order_id", "amount"], "authority": "may_act",
                                              "fallback": {"tool": "notify", "authority": None}, "sources": ["owner"]}}}}


def _synthetic_memory(rng):
    lo = rng.choice([0, 90, 95, 99, 100, 101, 104, 150, 199])
    facts = {"price": rng.choice([{"lo": lo, "hi": lo + rng.randrange(0, 12)}, {"value": lo}, {"values": [lo, lo + 1, 105]},
                                  {"drop": True}]),
             "days_open": {"lo": rng.randrange(0, 20), "hi": rng.randrange(20, 40),
                           "on": rng.choice(["2026-09-30", "2026-09-25", "2026-09-10"])},   # recorded earlier: shifted
             "tier": rng.choice([{"values": ["basic"]}, {"values": ["gold", "staff"]}, {"value": "gold"}]),
             "verified": rng.choice([{"values": [True]}, {"values": [False, True]}])}
    chains = [{"links": [{"id": "K1", "issuer": "owner"}] + ([{"id": "K2", "issuer": "lead"}] if rng.random() < 0.5 else []),
               "from": "2026-09-30", "until": rng.choice([None, "2026-10-12"])}]
    if rng.random() < 0.4:
        chains.append({"links": [{"id": "K3", "issuer": "owner"}], "from": "2026-10-02", "until": None})
    obs = [{"id": "R1", "type": "refund", "owed_to": "customer", "incurred": "2026-09-28",
            "due": rng.choice(["2026-10-15", "2026-10-29"]), "params": {"order_id": "Z-1", "amount": rng.choice([12.5, 40])}}]
    return {"facts": facts, "authority": {"may_act": {"root": "owner", "scope": "act", "chains": chains}},
            "unknown": [], "obligations": obs}


def _rewrite(m, rng):
    """A write: shift a range by one either way, widen it, change the recording day, cut the delegation, drop a
    term of the obligation, or nothing."""
    m = copy.deepcopy(m)
    f = m["facts"]
    for _ in range(rng.randrange(1, 3)):
        r = rng.randrange(7)
        if r == 0 and "lo" in f["price"]:
            d = rng.choice([-1, 1, 5])
            f["price"] = dict(f["price"], lo=f["price"]["lo"] + d, hi=f["price"]["hi"] + d)
        elif r == 1:
            f["price"] = rng.choice([{"lo": 95, "hi": 106}, {"values": [100]}, {"drop": True}])
        elif r == 2:
            f["days_open"] = dict(f["days_open"], on=rng.choice(["2026-09-30", "2026-09-20"]))
        elif r == 3:
            m["authority"]["may_act"]["chains"] = m["authority"]["may_act"]["chains"][:1]
            m["authority"]["may_act"]["chains"][0]["until"] = rng.choice([None, "2026-10-06"])
        elif r == 4:
            m["obligations"][0]["params"].pop("amount", None)
        elif r == 5:
            f["tier"] = rng.choice([{"values": ["basic", "gold"]}, {"value": "staff"}])
    return m


def _cases(n, seed):
    rng = random.Random(seed)
    base = [v for v in VECTORS]
    demo = demo_policy()
    out = []
    for i in range(n):
        if i % 2:                                          # every other case: the synthetic family
            before = _synthetic_memory(rng)
            out.append({"policy": _synthetic_policy(rng), "before": before,
                        "after": _rewrite(before, rng) if rng.random() < 0.85 else copy.deepcopy(before),
                        "as_of": "2026-09-30"})
            continue
        v = rng.choice(base)
        pol = v["policy"] if rng.random() < 0.6 else demo
        pol = _mutate_policy(pol, rng) if rng.random() < 0.5 else pol
        before = rng.choice([v["before"], v["after"]])
        after = _mutate_memory(before, rng) if rng.random() < 0.85 else copy.deepcopy(before)
        out.append({"policy": pol, "before": before, "after": after, "as_of": v["as_of"]})
    return out


# ─── the tests ────────────────────────────────────────────────────────────────

def test_every_conformance_vector_exactly():
    js = _js(VECTORS)
    for v, j in zip(VECTORS, js):
        assert j["verdict"] == v["expected"]["verdict"], v["name"]
        assert set(j["violations_by_kind"]) == set(v["expected"]["violations_by_kind"]), v["name"]
        assert _same(_py(v), j), v["name"]


def test_differential_on_generated_cases():
    cases = _cases(int(os.environ.get("CONTRADISH_JS_CASES", "240")), seed=1729)
    js = _js(cases)
    py = [_py(c) for c in cases]
    bad = [i for i, (p, j) in enumerate(zip(py, js)) if not _same(p, j)]
    kinds = {k for p in py if p["verdict"] != "ERROR" for k in p["violations_by_kind"]}
    assert len(kinds) >= 6, kinds                          # the generator reaches most kinds of violation
    assert sum(p["verdict"] == "SAFE" for p in py) >= 10 and sum(p["verdict"] == "UNSAFE" for p in py) >= 10
    assert not bad, [(i, py[i], {k: js[i][k] for k in ("verdict", "violations_by_kind")}) for i in bad[:3]]


def test_the_implementation_shares_no_code():
    src = open(JS, encoding="utf-8").read()
    imports = [ln for ln in src.splitlines() if ln.startswith("import ")]
    assert imports == ['import { readFileSync } from "node:fs";']
