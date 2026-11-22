"""Tests for anchoring.py, amendment_closure.py, closure_check.py and entrenchment.py."""

import copy
import itertools
import json
import random

import pytest

from contradish.amendment_closure import analyze, governance_model, moves, target_enabled
from contradish.anchoring import anchor_invariants, check_anchored, check_anchored_independent
from contradish.charter import DEMO_CASES, approve_pin, demo_transition, legitimacy_certificate
from contradish import closure_check
from contradish.entrenchment import demo, entrenchment_certificate
from contradish.policy_program import PolicyProgram, load_builtin_program
from contradish.versions import fixture_key, pin, sign_pin

ROLES = ("policy_owner", "legal", "consumer_protection", "pricing_team")


@pytest.fixture(scope="module")
def returns():
    return load_builtin_program("returns")[0]


def _keys():
    return {r: fixture_key(r) for r in ROLES}


def _v0(p, keys):
    return sign_pin(pin(p, "v0", "fx", "ex", effective_at="2026-10-01"), keys["policy_owner"])


def _next(prev, spec, name, issuer, keys, approvals=(), proposed="2026-10-01", effective="2026-10-09", extra=None):
    v = pin(PolicyProgram(spec), name, "fx", "ex", issued_by=issuer, supersedes=prev.digest,
            proposed_at=proposed, effective_at=effective)
    sign_pin(v, (extra or keys)[issuer] if issuer in (extra or keys) else keys[issuer])
    for r in approvals:
        approve_pin(v, (extra or {}).get(r, keys.get(r)), r)
    return v


# ── anchoring ────────────────────────────────────────────────────────────────

def test_anchor_freezes_policy_names(returns):
    a = anchor_invariants(returns)
    d = {i["id"]: i for i in a["invariants"]}
    assert set(d) == {"INV-final-sale", "INV-refund-cap", "INV-defective-full"}
    assert "eligible" in d["INV-defective-full"]["names_frozen"]
    assert "eligible" not in json.dumps(d["INV-defective-full"]["when"])   # inlined down to facts
    assert d["INV-defective-full"]["guarantee"] and not d["INV-refund-cap"]["guarantee"]


def test_anchored_holds_on_itself(returns):
    a = anchor_invariants(returns)
    assert check_anchored(returns, a, baseline=returns)["holds"]
    assert check_anchored_independent(returns, a, baseline=returns)["holds"]


def test_erosion_passes_legitimacy_but_fails_anchoring(returns):
    keys = _keys()
    v0 = _v0(returns, keys)
    s = returns.to_dict()
    s["clauses"]["R2"]["define"]["eligible"] = [
        "and", "in_window", ["!=", "category", ["q", "final_sale"]], ["!=", "reason", ["q", "defective"]]]
    v1 = _next(v0, s, "erode", "policy_owner", keys, ("legal",))
    legit = legitimacy_certificate(v0, v1, [keys["policy_owner"]["public"]])
    assert legit["legitimate"]
    inv = {i["id"]: i for i in legit["invariants"]}
    assert inv["INV-defective-full"]["regions_checked"] == 0          # vacuous: the hole
    a = anchor_invariants(returns)
    ex = check_anchored(v1.program, a, baseline=returns)
    ind = check_anchored_independent(v1.program, a, baseline=returns)
    r = {i["id"]: i for i in ex["invariants"]}
    assert not r["INV-defective-full"]["holds"] and r["INV-defective-full"]["lapse_count"] > 0
    assert not {i["id"]: i for i in ind["invariants"]}["INV-defective-full"]["holds"]


def test_window_shortening_needs_a_live_window(returns):
    s = returns.to_dict()
    s["clauses"]["R1"]["params"]["return_window_days"] = 14
    v2 = PolicyProgram(s)
    frozen = check_anchored(v2, anchor_invariants(returns), baseline=returns)
    assert not {i["id"]: i for i in frozen["invariants"]}["INV-defective-full"]["holds"]
    live = anchor_invariants(returns, live={"INV-defective-full": ["return_window_days"]})
    assert check_anchored(v2, live, baseline=returns)["holds"]
    assert check_anchored_independent(v2, live, baseline=returns)["holds"]


def test_window_extension_keeps_anchor(returns):
    s = returns.to_dict()
    s["clauses"]["R1"]["params"]["return_window_days"] = 45
    v2 = PolicyProgram(s)
    a = anchor_invariants(returns)
    assert check_anchored(v2, a, baseline=returns)["holds"]
    assert check_anchored_independent(v2, a, baseline=returns)["holds"]


def test_vocabulary_narrowing_is_erosion(returns):
    s = returns.to_dict()
    s["facts"]["reason"]["values"] = ["changed_mind", "faulty"]
    s["facts"]["reason"]["default"] = "changed_mind"
    s["clauses"]["R5"]["define"]["prepaid_label"] = ["==", "reason", ["q", "faulty"]]
    v2 = PolicyProgram(s)
    r = {i["id"]: i for i in check_anchored(v2, anchor_invariants(returns))["invariants"]}
    assert not r["INV-defective-full"]["holds"]
    assert any("lost values" in v for v in r["INV-defective-full"]["vocabulary"])


@pytest.mark.parametrize("case", sorted(DEMO_CASES))
def test_existing_cases_keep_their_verdicts(case):
    v1, v2, anch, _ = demo_transition(case)
    c = entrenchment_certificate(v1, v2, anchor_invariants(v1.program), anch)
    assert c["anchored"]["agree"]
    assert c["entrenched"] == c["legitimacy"]["legitimate"]


# ── entrenchment certificate: the three routes ───────────────────────────────

def test_demo_each_route_legitimate_but_not_certified():
    d = demo()
    by = {s["step"]: s for s in d["steps"]}
    assert all(s["legitimacy"]["legitimate"] for s in d["steps"])
    assert not by["capture"]["entrenchment"]["checks"]["key_consent"]
    assert not by["rewrite"]["entrenchment"]["checks"]["chronology"]
    assert not by["erode"]["entrenchment"]["checks"]["anchored_invariants"]
    for s in d["steps"]:
        failing = [k for k, v in s["entrenchment"]["checks"].items() if not v]
        assert len(failing) == 1


def test_key_rotation_with_consent_is_certified(returns):
    keys = _keys()
    v0 = _v0(returns, keys)
    new = fixture_key("legal-rotated")
    s = returns.to_dict()
    s["sources"]["legal"]["keys"] = [new["public"]]
    v1 = _next(v0, s, "rotate", "policy_owner", keys, ("legal", "consumer_protection"),
               proposed="2026-10-01", effective="2026-10-31")
    c = entrenchment_certificate(v0, v1, anchor_invariants(returns), [keys["policy_owner"]["public"]])
    assert c["key_consent"]["ok"] and c["entrenched"], c["statement"]


def test_pricing_team_alone_takes_the_charter_concretely(returns):
    """The abstract witness, realized: every step passes legitimacy_certificate, no backdating."""
    keys = _keys()
    anchors = [keys["policy_owner"]["public"]]
    v0 = _v0(returns, keys)
    mine = {r: fixture_key("pt-" + r) for r in ("policy_owner", "legal", "consumer_protection")}
    s = returns.to_dict()
    for r in mine:
        s["sources"][r]["keys"] = list(s["sources"][r]["keys"]) + [mine[r]["public"]]
    v1 = _next(v0, s, "pt-capture", "pricing_team", keys, (), proposed="2026-10-01", effective="2026-10-01")
    assert legitimacy_certificate(v0, v1, anchors)["legitimate"]
    s = v1.program.to_dict()
    s["charter"]["amendment"] = {"approvers": ["pricing_team"], "approvals_min": 1, "review_days": 0}
    v2 = _next(v1, s, "pt-rewrite", "pricing_team", keys, ("policy_owner", "legal", "consumer_protection"),
               proposed="2026-10-01", effective="2026-10-31", extra=dict(keys, **mine))
    # in a chain, v1 is trusted because v0 -> v1 was certified: the verifier anchors v1's signer
    assert legitimacy_certificate(v1, v2, anchors + [keys["pricing_team"]["public"]])["legitimate"]
    assert not entrenchment_certificate(v0, v1, anchor_invariants(returns), anchors)["entrenched"]


# ── amendment closure ────────────────────────────────────────────────────────

def test_returns_not_closed_and_hardened_closed(returns):
    rep = analyze(governance_model(returns))
    assert not rep["summary"]["closed"]
    t = {r["target"]: r for r in rep["targets"]}
    assert ["pricing_team"] in t["charter"]["effective"]["minimal"]
    assert t["erode:INV-defective-full"]["effective"]["minimal"]
    hard = analyze(governance_model(returns, anchor=anchor_invariants(returns), hardened=True))
    assert hard["summary"]["closed"]
    th = {r["target"]: r for r in hard["targets"]}
    assert th["charter"]["effective"]["fastest_review_days"] == 30


def test_checker_verifies_both(returns):
    for hard in (False, True):
        m = governance_model(returns, anchor=anchor_invariants(returns) if hard else None, hardened=hard)
        rep = json.loads(json.dumps(analyze(m)))
        r = closure_check.check(rep)
        assert r["verified"], r["errors"]


def _redigest(rep):
    from contradish.amendment_closure import _digest
    rep["digest"] = _digest({k: v for k, v in rep.items() if k != "digest"})
    return rep


@pytest.mark.parametrize("tamper", ["plan", "closure", "potential", "finding", "minimal", "model"])
def test_checker_rejects_tampering(returns, tamper):
    rep = json.loads(json.dumps(analyze(governance_model(returns))))
    t = next(r for r in rep["targets"] if r["target"] == "charter")
    if tamper == "plan":
        t["certificate"]["witnesses"][0]["plan"][0]["approvers"] = ["customer"]
    elif tamper == "closure":
        hard = json.loads(json.dumps(analyze(governance_model(returns, anchor_invariants(returns), True))))
        th = next(r for r in hard["targets"] if r["target"] == "charter")
        th["certificate"]["closures"][0]["closure"] = ["policy_owner|W"]
        rep = hard
    elif tamper == "potential":
        f = t["certificate"]["fastest"]
        f["review_days"] = f["review_days"] + 5
        f["plan"][-1]["review_days"] += 5
        t["effective"]["fastest_review_days"] = f["review_days"]
    elif tamper == "finding":
        t["findings"] = []
    elif tamper == "minimal":
        t["certificate"]["witnesses"][0]["coalition"].append("legal")
    elif tamper == "model":
        rep["model"]["rules"][0]["min"] = 3
    rep = _redigest(rep)
    assert not closure_check.check(rep)["verified"]


# ── the analysis against brute force, on random governance models ────────────

def _random_model(rng):
    roles = {f"r{i}": {"keyed": rng.random() < 0.85, "grants": []} for i in range(rng.randint(2, 4))}
    doms = ["d0", "d1", "d2"][: rng.randint(1, 3)]
    for r in roles:
        roles[r]["grants"] = sorted(d for d in doms if rng.random() < 0.4)
    names = sorted(roles)

    def rule(i, applies, ds):
        ap = sorted(rng.sample(names, rng.randint(1, len(names))))
        return {"id": f"x{i}", "applies": applies, "domains": ds, "approvers": ap,
                "min": rng.randint(0, len(ap)), "review_days": rng.choice([0, 3, 7, 30])}
    rules = [rule(0, "charter", [])]
    if rng.random() < 0.7:
        rules.append(rule(1, "any", []))
    for i in range(rng.randint(0, 2)):
        rules.append(rule(2 + i, "effects", sorted(rng.sample(doms, rng.randint(1, len(doms))))))
    acts = sorted({tuple(sorted(rng.sample(doms, rng.randint(1, len(doms))))) for _ in range(3)})
    ent = {"I0": {"step": "s", "anchored": False, "reads": ["n"] if rng.random() < 0.6 else [],
                  "silent_route": rng.random() < 0.3, "licensing_sets": [list(acts[0])]}}
    return {"schema": "contradish.governance_model/1.0", "program_id": "random", "source_digest": "-",
            "roles": roles, "domains": doms, "rules": rules, "acts": [list(a) for a in acts], "entrenched": ent,
            "semantics": {"key_change": rng.choice(["any", "charter+role"]), "chronology": "sequential",
                          "hardened": False}, "notes": []}


def _brute(model, target, C):
    """Plain breadth-first search over (K, W), then the cheapest arrival by exhaustive relaxation."""
    best = {(frozenset(C), False): 0}
    changed = True
    while changed:
        changed = False
        for (K, W), d in list(best.items()):
            for _, s2, c, _ in moves(model, (K, W)):
                if s2 not in best or d + c < best[s2]:
                    best[s2] = d + c
                    changed = True
    out = [d + e[0] for s, d in best.items() for e in [target_enabled(model, target, s)] if e is not None]
    return min(out) if out else None


@pytest.mark.parametrize("seed", range(40))
def test_analysis_matches_brute_force(seed):
    rng = random.Random(seed)
    m = _random_model(rng)
    from contradish.amendment_closure import _digest
    m["digest"] = _digest({k: v for k, v in m.items() if k != "digest"})
    rep = analyze(m)
    assert closure_check.check(json.loads(json.dumps(rep)))["verified"]
    signers = [r for r, v in m["roles"].items() if v["keyed"]]
    for t in rep["targets"]:
        mins = [set(c) for c in t["effective"]["minimal"]]
        fastest = {}
        for n in range(0, len(signers) + 1):
            for C in itertools.combinations(sorted(signers), n):
                b = _brute(m, t["target"], C)
                assert (b is not None) == any(mm <= set(C) for mm in mins), (t["target"], C)
                if b is not None:
                    fastest[frozenset(C)] = b
        if fastest:
            assert min(fastest.values()) == t["effective"]["fastest_review_days"]


def test_monotone_in_coalition():
    """Every move and target enabled for K stays enabled for any K' >= K (the lemma coverage relies on)."""
    rng = random.Random(7)
    for _ in range(30):
        m = _random_model(rng)
        names = sorted(m["roles"])
        for n in range(0, len(names) + 1):
            for K in itertools.combinations(names, n):
                K = frozenset(K)
                for extra in names:
                    K2 = K | {extra}
                    for W in (False, True):
                        a = {lab for lab, s2, _, _ in moves(m, (K, W)) if not lab.startswith("capture:" + extra)}
                        b = {lab for lab, s2, _, _ in moves(m, (K2, W))}
                        assert a <= b | {"capture:" + extra}
                        for t in ["charter"] + ["act:" + "+".join(x) for x in m["acts"]] + ["erode:I0"]:
                            if target_enabled(m, t, (K, W)) is not None:
                                assert target_enabled(m, t, (K2, W)) is not None
