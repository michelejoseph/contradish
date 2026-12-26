#!/usr/bin/env python3
"""
change_check.py -- independent verifier for contradish change certificates (contradish.change_certificate/1).

Standard library only. It imports nothing from the contradish package: it loads the two other standalone checkers
that sit beside it (memory_check.py, evidence_check.py) by path, and re-derives everything else itself.

    python change_check.py CERT.json [CERT.json ...] [--json]

A change certificate answers one question about one change to what an AI agent is told, remembers, or owes:

    Did everyone the change needed agree, and does it change exactly what they agreed to, and nothing else,
    on every future?

For each layer it re-derives the embedded evidence and then the certificate's own findings and verdict:

  policy (update)    every edit lies in a clause its source governs
  policy (versions)  the legitimacy certificate (evidence_check.check_legitimacy); key consent (a role's keys change
                     only with a signature by one of that role's old keys, under the amendment procedure);
                     chronology (proposed no earlier than the predecessor took effect); every anchored invariant,
                     re-evaluated by enumeration with this file's own evaluator
  memory             the transformation verdict (memory_check.check_verdict)
  record             the certified memory after the events (memory_check.check, with the history); every new
                     event's standing (fact authority, revocation standing, the warranted obligation ledger)

Findings use eight kinds: no_standing, overreach, withheld, altered, forgotten, fabricated, eroded, conflict.
Exit 0 iff every certificate is VERIFIED.

Without a policy, VERIFIED means the certificate is internally consistent: its verdict follows from the evidence
it carries, including the copy of the policy it was computed against. Anyone who rewrites that copy, the verdict
and the digest together produces a consistent certificate. To check it against YOUR policy:

    python change_check.py CERT.json --policy POLICY.json

This compares the policy's fingerprint with the one the certificate records, and the rules embedded in the
evidence (clauses, sources, updates, memory configuration) with the policy as written. Signed policy versions
(layer "policy" with versions) are bound by their signatures and trust anchors instead.
"""

import datetime as dt
import hashlib
import importlib.util
import itertools
import json
import os
import sys
from fractions import Fraction

SCHEMA = "contradish.change_certificate/1"
KINDS = ("no_standing", "overreach", "withheld", "altered", "forgotten", "fabricated", "eroded", "conflict")
TRANSFORM_KIND = {"authority_expansion": "overreach", "fabrication": "fabricated", "obligation_fabricated": "fabricated",
                  "withholding": "withheld", "changed_action": "altered", "obligation_altered": "altered",
                  "obligation_forgotten": "forgotten", "fulfillment_loss": "forgotten", "indeterminacy": "forgotten"}
STANDING_CHECKS = ("provenance", "procedure", "authority_by_effect", "charter_amendment", "key_consent", "chronology")
EROSION_CHECKS = ("invariants", "anchored_invariants")

_here = os.path.dirname(os.path.abspath(__file__))


def _load(name, file):
    spec = importlib.util.spec_from_file_location(name, os.path.join(_here, file))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


E = _load("contradish_change_check_evidence", "evidence_check.py")
MC = _load("contradish_change_check_memory", "memory_check.py")


def canon(o):
    return json.dumps(o, sort_keys=True, separators=(",", ":"), ensure_ascii=False, default=str)


def sha(o):
    return "sha256:" + hashlib.sha256(canon(o).encode("utf-8")).hexdigest()


# ─────────────────────────────────────────────────────────────────────────────
# anchored invariants, by enumeration (contradish.anchoring uses this function as its independent re-check)
# ─────────────────────────────────────────────────────────────────────────────

def _q(x):
    return x if isinstance(x, Fraction) else (Fraction(x) if isinstance(x, int) else Fraction(str(x)))


def _plain(o):
    if isinstance(o, Fraction):
        return int(o) if o.denominator == 1 else float(o)
    if isinstance(o, dict):
        return {k: _plain(v) for k, v in o.items()}
    if isinstance(o, (list, tuple)):
        return [_plain(v) for v in o]
    return o


def _ev(spec, e, s, memo):
    if isinstance(e, bool) or e is None:
        return e
    if isinstance(e, (int, float, Fraction)):
        return _q(e)
    if isinstance(e, str):
        if e in s:
            v = s[e]
            return _q(v) if isinstance(v, (int, float)) and not isinstance(v, bool) else v
        for c in spec["clauses"].values():
            if e in (c.get("params") or {}):
                v = c["params"][e]
                return _q(v) if isinstance(v, (int, float)) and not isinstance(v, bool) else v
            if e in (c.get("define") or {}):
                if e not in memo:
                    memo[e] = _ev(spec, c["define"][e], s, memo)
                return memo[e]
        raise KeyError(e)
    op, xs = e[0], e[1:]
    if op == "q":
        return xs[0]
    if op == "and":
        return all(_ev(spec, x, s, memo) for x in xs)
    if op == "or":
        return any(_ev(spec, x, s, memo) for x in xs)
    if op == "not":
        return not _ev(spec, xs[0], s, memo)
    if op == "if":
        return _ev(spec, xs[1], s, memo) if _ev(spec, xs[0], s, memo) else _ev(spec, xs[2], s, memo)
    v = [_ev(spec, x, s, memo) for x in xs]
    num = lambda t: isinstance(t, Fraction)
    if op in ("==", "!="):
        eq = (abs(v[0] - v[1]) <= Fraction(1, 200)) if num(v[0]) and num(v[1]) else v[0] == v[1]
        return eq if op == "==" else not eq
    if op == "<":
        return v[0] < v[1]
    if op == "<=":
        return v[0] <= v[1]
    if op == ">":
        return v[0] > v[1]
    if op == ">=":
        return v[0] >= v[1]
    if op == "+":
        return sum(v, Fraction(0))
    if op == "-":
        return v[0] - sum(v[1:], Fraction(0)) if len(v) > 1 else -v[0]
    if op == "*":
        out = Fraction(1)
        for t in v:
            out *= t
        return out
    if op == "/":
        return v[0] / v[1]
    if op == "min":
        return min(v)
    if op == "max":
        return max(v)
    if op == "round":
        places = int(v[1]) if len(v) > 1 else 0
        sc = Fraction(10) ** places
        n = (abs(v[0] * sc) + Fraction(1, 2)).__floor__()
        return Fraction(n if v[0] >= 0 else -n) / sc
    if op == "in":
        return v[0] in v[1:]
    raise ValueError(op)


def _steps(spec):
    return {sid: s for c in spec["clauses"].values() for sid, s in (c.get("steps") or {}).items()}


def _owned(spec):
    out = set()
    for c in spec["clauses"].values():
        out |= set((c.get("params") or {})) | set((c.get("define") or {}))
    return out


def anchored_vocabulary(spec2, inv):
    """Problems with the facts and names an anchored invariant reads, in the later version."""
    probs = []
    facts = spec2.get("facts") or {}
    for f, old in inv["fact_schema"].items():
        new = facts.get(f)
        if new is None:
            probs.append(f"fact {f!r} no longer exists")
            continue
        if new.get("type") != old.get("type"):
            probs.append(f"fact {f!r} changed type {old.get('type')} -> {new.get('type')}")
            continue
        if old.get("type") == "enum":
            gone = [v for v in old.get("values") or [] if v not in (new.get("values") or [])]
            if gone:
                probs.append(f"fact {f!r} lost values {gone}")
        if old.get("type") in ("int", "number"):
            if _q(new.get("min")) > _q(old.get("min")) or _q(new.get("max")) < _q(old.get("max")):
                probs.append(f"fact {f!r} range narrowed [{old.get('min')}, {old.get('max')}] -> "
                             f"[{new.get('min')}, {new.get('max')}]")
    owned = _owned(spec2)
    for n in inv["live"]:
        if n not in owned:
            probs.append(f"live name {n!r} no longer exists")
    if inv["step"] not in _steps(spec2):
        probs.append(f"action {inv['step']!r} no longer exists")
    return probs


def _thresholds(e):
    out = []
    if isinstance(e, (int, float)) and not isinstance(e, bool):
        out.append(_q(e))
    elif isinstance(e, list) and e and e[0] != "q":
        for x in e[1:]:
            out += _thresholds(x)
    return out


def _grid(facts, extra):
    axes = []
    for f, t in facts.items():
        ty = t.get("type")
        if ty == "bool":
            axes.append((f, [False, True]))
        elif ty == "enum":
            axes.append((f, list(t["values"])))
        else:
            lo, hi = _q(t["min"]), _q(t["max"])
            step = Fraction(1) if ty == "int" else _q(t.get("resolution", "0.01"))
            pts = {lo, hi, min(lo + step, hi), max(hi - step, lo)}
            pts |= {_q(x) for x in t.get("values") or [] if lo <= _q(x) <= hi}
            pts |= {p for p in extra.get(f, set()) if lo <= p <= hi}
            axes.append((f, sorted(pts)))
    for combo in itertools.product(*[a[1] for a in axes]):
        yield dict(zip([a[0] for a in axes], combo))


def anchored_recheck(spec2, anchor, spec1=None):
    """Every anchored invariant, at every finite fact combination and the boundary points of every numeric fact."""
    lits = set()
    for c in spec2["clauses"].values():
        for v in (c.get("params") or {}).values():
            if isinstance(v, (int, float)) and not isinstance(v, bool):
                lits.add(_q(v))
        for d in (c.get("define") or {}).values():
            lits |= set(_thresholds(d))
    for a in anchor["invariants"]:
        lits |= set(_thresholds(a["when"])) | set(_thresholds(a["rhs"]))
    facts = spec2.get("facts") or {}
    extra = {}
    for f, t in facts.items():
        if t.get("type") == "int":
            extra[f] = {x + d for x in lits for d in (Fraction(-1), Fraction(0), Fraction(1))}
        elif t.get("type") == "number":
            r = _q(t.get("resolution", "0.01"))
            extra[f] = {x + d for x in lits for d in (-r, Fraction(0), r)}
    steps2 = _steps(spec2)
    steps1 = _steps(spec1) if spec1 is not None else {}
    out = []
    for a in anchor["invariants"]:
        vocab = anchored_vocabulary(spec2, a)
        if vocab:
            out.append({"id": a["id"], "holds": False, "vocabulary": vocab, "counterexample": None, "points": 0})
            continue
        st = steps2[a["step"]]
        bad, n = None, 0
        for s in _grid(facts, extra):
            n += 1
            m2 = {}
            if not _ev(spec2, a["when"], s, m2):
                continue
            taken = bool(_ev(spec2, st.get("when", True), s, m2))
            allowed = (not taken) and "allowed_when" in st and bool(_ev(spec2, st["allowed_when"], s, m2))
            mod = "O" if taken else ("P" if allowed else "F")
            if a["kind"] == "modality":
                if mod not in a["modality_in"]:
                    bad = {"situation": s, "found": mod}
                    break
                continue
            if mod == "F":
                if a["guarantee"]:
                    was = None
                    if a["step"] in steps1:
                        s1, m1 = steps1[a["step"]], {}
                        was = bool(_ev(spec1, s1.get("when", True), s, m1)) or (
                            "allowed_when" in s1 and bool(_ev(spec1, s1["allowed_when"], s, m1)))
                    if was is None or was:
                        bad = {"situation": s, "found": f"{a['step']} is no longer taken"}
                        break
                continue
            arg = _ev(spec2, (st.get("args") or {})[a["arg"]], s, m2)
            sc = Fraction(100)
            arg = Fraction((abs(arg * sc) + Fraction(1, 2)).__floor__() * (1 if arg >= 0 else -1)) / sc
            d = arg - _ev(spec2, a["rhs"], s, m2)
            tol = Fraction(1, 200)
            if (a["op"] == "<=" and d > tol) or (a["op"] == ">=" and d < -tol) or (a["op"] == "==" and abs(d) > tol):
                bad = {"situation": s, "found": f"{a['arg']} - rhs = {float(d):.4g}"}
                break
        out.append({"id": a["id"], "holds": bad is None, "vocabulary": [], "counterexample": bad, "points": n})
    return _plain(out)


# ─────────────────────────────────────────────────────────────────────────────
# per layer
# ─────────────────────────────────────────────────────────────────────────────

def _policy_update(ev, problems):
    spec, u = ev["policy"], ev["update"]
    found = []
    for e in u.get("edits") or []:
        if e["clause"] not in spec["clauses"]:
            found.append(("no_standing", f"edit to unknown clause {e['clause']}"))
        elif u["source"] not in spec["sources"] or not E.governs(spec, u["source"], e["clause"]):
            found.append(("no_standing", f"{u['source']} does not govern {e['clause']}"))
    return found


def _policy_updates(ev, problems):
    """Re-derive several updates at once: standing for each, then every collision between updates with standing (in
    force on as_of) and how the declared precedence settles it, with code of its own."""
    spec, ups, as_of, prec = ev["policy"], ev["updates"], ev.get("as_of"), ev.get("precedence") or {}
    found = []

    def live(u):
        if as_of is not None and ((u.get("effective") and as_of < u["effective"]) or
                                  (u.get("expires") and not as_of < u["expires"])):
            return False
        return u.get("source") in spec["sources"] and all(
            e["clause"] in spec["clauses"] and E.governs(spec, u["source"], e["clause"]) for e in u.get("edits") or [])
    for u in ups:
        for e in u.get("edits") or []:
            if e["clause"] not in spec["clauses"]:
                found.append(("no_standing", f"{u['id']}: edit to unknown clause {e['clause']}"))
            elif u["source"] not in spec["sources"] or not E.governs(spec, u["source"], e["clause"]):
                found.append(("no_standing", f"{u['id']}: {u['source']} does not govern {e['clause']}"))
    sets = {}
    for u in [u for u in ups if live(u)]:
        for e in u.get("edits") or []:
            c = e["clause"]
            pairs = [(f"{c}/params/{k}", v) for k, v in (e.get("params") or {}).items()]
            pairs += [(f"{c}/define/{k}", v) for k, v in (e.get("define") or {}).items()]
            pairs += [(f"{c}/steps/{sid}/{k}", v) for sid, fs in (e.get("steps") or {}).items() for k, v in fs.items()]
            if e.get("text") is not None:
                pairs.append((f"{c}/text", e["text"]))
            for f, v in pairs:
                sets.setdefault(f, {})[u["id"]] = (u, v)
    mine = []
    order = prec.get("order") or []
    for f in sorted(sets):
        xs = sets[f]
        if len({canon(v) for _, v in xs.values()}) < 2:
            continue
        rule, gov = "unresolved", None
        ranks = {uid: (order.index(u["source"]) if u["source"] in order else None) for uid, (u, _) in xs.items()}
        if None not in ranks.values():
            lo = min(ranks.values())
            if list(ranks.values()).count(lo) == 1:
                rule, gov = "superior", next(uid for uid, r in ranks.items() if r == lo)
        if gov is None and prec.get("later_wins"):
            ds = {uid: u.get("effective") or u.get("issued") for uid, (u, _) in xs.items()}
            if all(ds.values()):
                hi = max(ds.values())
                if list(ds.values()).count(hi) == 1:
                    rule, gov = "posterior", next(uid for uid, d in ds.items() if d == hi)
        mine.append((f, rule, gov))
        if rule == "unresolved":
            found.append(("conflict", f"unresolved conflict on {f}"))
    theirs = [(c["field"], c["resolved_by"], c["governs"]) for c in ev.get("conflicts") or []]
    if sorted(mine, key=str) != sorted(theirs, key=str):
        problems.append(f"conflicts: re-derived {mine}, the certificate lists {theirs}")
    return found


def _policy_versions(ev, problems):
    found = []
    legit = ev["legitimacy"]
    r = E.check_legitimacy(legit)
    if r["verdict"] != "VERIFIED":
        problems.append("legitimacy: " + "; ".join(r["problems"][:3]))
    checks = dict(legit["checks"])
    before, after = legit["before"], legit["after"]
    # key consent
    s1, s2 = before["program"]["sources"], after["program"]["sources"]
    consent_ok = True
    msg = canon(E._pin_body(after)).encode("utf-8")
    signers = list(after.get("approvals") or [])
    if after.get("signature") and after.get("issued_by"):
        signers.append({"role": after["issued_by"], "key": after["signature"].get("key"),
                        "sig": after["signature"].get("sig")})
    # who validly approved: a signature by a key v1 lists for the role (the issuer's own signature counts)
    approved = set()
    for a in signers:
        kr = (s1.get(a.get("role")) or {}).get("keys") or []
        if a.get("key") in kr and E.ed25519_verify(a["key"], msg, a.get("sig", "")):
            approved.add(a["role"])
    am = (before["program"].get("charter") or {}).get("amendment") or {}
    p0, e0 = after.get("proposed_at"), after.get("effective_at")
    days_needed = int(am.get("review_days", 0))
    review_ok = days_needed == 0 or (p0 is not None and e0 is not None and
                                     (dt.date.fromisoformat(e0) - dt.date.fromisoformat(p0)).days >= days_needed)
    amend_ok = len(approved & set(am.get("approvers") or [])) >= int(am.get("approvals_min", 1)) and review_ok
    for role in sorted(set(s1) | set(s2)):
        k1, k2 = sorted((s1.get(role) or {}).get("keys") or []), sorted((s2.get(role) or {}).get("keys") or [])
        if k1 == k2:
            continue
        signed = any(a.get("key") in k1 and E.ed25519_verify(a["key"], msg, a.get("sig", "")) for a in signers)
        if not (signed and amend_ok):
            consent_ok = False
    # chronology
    e1, p2 = before.get("effective_at"), after.get("proposed_at")
    chron_ok = e1 is None or (p2 is not None and p2 >= e1)
    # anchored invariants
    anch_ok = True
    if ev.get("anchor"):
        res = anchored_recheck(after["program"], ev["anchor"], before["program"])
        anch_ok = all(x["holds"] for x in res)
    checks.update({"key_consent": consent_ok, "chronology": chron_ok, "anchored_invariants": anch_ok})
    for k in STANDING_CHECKS:
        if not checks.get(k, True):
            found.append(("no_standing", k))
    for k in EROSION_CHECKS:
        if not checks.get(k, True):
            found.append(("eroded", k))
    return found


def _standing_of_entries(st):
    """Rules and preferences in memory, re-derived here (contradish/research/memory_standing.py is not imported).
    A rule needs a writer whose source entry governs its clause or "*"; a preference needs its current owner (or,
    when new, its stated owner) or one of that owner's named delegates. Exact comparison of each entry."""
    who, src, dl = st.get("proposed_by"), st.get("sources") or {}, st.get("preference_delegates") or {}
    b, a = st.get("before") or {}, st.get("after") or {}

    def may_rule(clause):
        g = (src.get(who) or {}).get("governs") or []
        return clause in g or "*" in g
    out = []
    old_r = {r["id"]: canon(r) for r in b.get("rules") or []}
    new_r = {r["id"]: canon(r) for r in a.get("rules") or []}
    gov = {}
    for r in (b.get("rules") or []) + (a.get("rules") or []):
        gov.setdefault(r["id"], set()).add(r.get("governs") or "*")
    for rid in set(old_r) | set(new_r):
        if old_r.get(rid) == new_r.get(rid):
            continue
        if not all(may_rule(c) for c in gov[rid]):
            out.append(("no_standing", "rule_without_standing"))
    old_p, new_p = b.get("preferences") or {}, a.get("preferences") or {}
    holder = {}                                   # topic -> owner on record (first key in sorted order)
    for key in sorted(old_p):
        e = old_p[key]
        if e.get("topic") and e.get("owner"):
            holder.setdefault(e["topic"], e["owner"])
    for key in set(old_p) | set(new_p):
        if key in old_p and key in new_p and canon(old_p[key]) == canon(new_p[key]):
            continue
        owner = (old_p.get(key) or {}).get("owner") if key in old_p else (new_p.get(key) or {}).get("owner")
        t = (old_p.get(key) or {}).get("topic") or (new_p.get(key) or {}).get("topic")
        if t in holder:
            owner = holder[t]
        ok = owner is not None and (who == owner or who in (dl.get(owner) or []))
        if not ok:
            out.append(("no_standing", "preference_without_standing"))
    return out


def _memory(ev, problems):
    v = ev["transform"]
    r = MC.check_verdict(v)
    if r["verdict"] != "VERIFIED":
        problems.append("transform verdict: " + "; ".join(r["problems"][:3]))
    found = []
    for k in sorted(v["violations_by_kind"]):
        found.append((TRANSFORM_KIND[k], k))
    if "standing" in ev:
        found += _standing_of_entries(ev["standing"])
    return found


def _record(ev, problems):
    cert, hist, n0 = ev["memory_after"], ev["history"], ev["new_from"]
    r = MC.check(cert, hist)
    if r["verdict"] != "VERIFIED":
        problems.append("memory certificate: " + "; ".join(r["problems"][:3]))
    cfg = cert.get("memory_config") or {}
    fa = (cert.get("policy") or {}).get("fact_authority") or {}       # from the memory certificate, which is verified
    found = []
    _, bad = MC.warranted_from(hist, cfg, cert["as_of"])
    grants = {e["id"]: e for e in hist if e.get("kind") == "grant"}
    roots = {d.get("root") for d in (cfg.get("delegation") or {}).values()}
    for i in range(n0, len(hist)):
        e = hist[i]
        k = e.get("kind")
        if k == "fact" and e.get("source") not in (fa.get(e.get("fact")) or []):
            found.append(("no_standing", f"event {i}: {e.get('source')} does not establish {e.get('fact')}"))
        elif k == "revoke":
            g = grants.get(e.get("target")) or {}
            if e.get("by") not in roots and e.get("by") != g.get("by"):
                found.append(("no_standing", f"event {i}: {e.get('by')} cannot revoke {e.get('target')}"))
        elif k in ("obligation", "discharged", "released", "amended", "consented") and i in bad:
            found.append(("no_standing", f"event {i}: {k} {e.get('id')}"))
    return found


APPROVAL_FIELDS = ("status", "approval", "provenance", "assumptions", "review")   # not part of the rules


def _rules(policy):
    """(base spec, updates, memory configuration) as the certifier splits a policy file."""
    spec = json.loads(json.dumps(policy))
    updates = spec.pop("updates", []) or []
    cfg = spec.pop("memory", {}) or {}
    for k in APPROVAL_FIELDS + ("examples",):
        spec.pop(k, None)
    return spec, updates, cfg


def _noschema(d):
    return {k: v for k, v in (d or {}).items() if k != "schema"}


def _canon_rules(spec):
    """A policy's rules in the canonical form a certificate embeds: readable conditions ("days_since_fill >=
    refill_day") become expression trees. policy_source.py is a parser with no package imports; it is loaded by
    file like the other checkers here, and re-deriving decisions never goes through it."""
    PS = _load("contradish_change_check_source", "policy_source.py")
    try:
        return _noschema(PS.compile_spec(json.loads(json.dumps(spec))))
    except Exception as e:                                   # an unreadable policy cannot match anything
        return {"_unreadable": str(e)}


def bind(c, policy):
    """Problems if certificate c was not computed against `policy` (a dict, as written)."""
    out = []
    layer, ev = c["change"]["layer"], c["evidence"]
    if layer == "policy" and "update" not in ev:
        return ["a signed policy version is bound by its signatures and trust anchors, not by --policy"]
    rec = c["change"].get("policy_sha256")
    fp = "sha256:" + hashlib.sha256(canon(policy).encode("utf-8")).hexdigest()
    if rec is None:
        out.append("policy: the certificate records no policy fingerprint (made before 1.70); checked by content only")
    elif rec != fp:
        out.append("policy: the certificate was computed against a different policy (fingerprint differs)")
    base, updates, cfg = _rules(policy)
    if layer == "policy":
        want = {k: v for k, v in json.loads(json.dumps(policy)).items() if k not in ("updates", "memory")}
        if _noschema(ev["policy"]) != _canon_rules(want):
            out.append("policy: the rules embedded in the certificate are not the policy supplied")
    else:
        got = ev["transform"] if layer == "memory" else ev["memory_after"]
        if _noschema(got["policy"]["base"]) != _canon_rules(base):
            out.append("policy: the rules embedded in the certificate are not the policy supplied")
        if got["policy"].get("updates") != updates:
            out.append("policy: the updates embedded in the certificate are not the policy's")
        if (got.get("memory_config") or {}) != cfg:
            out.append("policy: the memory configuration embedded in the certificate is not the policy's")
    return out


def check(c, policy=None):
    problems = []
    body = {k: v for k, v in c.items() if k != "digest"}
    if c.get("digest") != sha(body):
        problems.append("integrity: digest does not match content")
    if c.get("schema") != SCHEMA:
        return {"verdict": "REJECTED", "digest": c.get("digest"), "problems": ["not a change certificate"]}
    layer, ev = c["change"]["layer"], c["evidence"]
    if layer == "policy" and "updates" in ev:
        found = _policy_updates(ev, problems)
    elif layer == "policy" and "update" in ev:
        found = _policy_update(ev, problems)
    elif layer == "policy":
        found = _policy_versions(ev, problems)
    elif layer == "memory":
        found = _memory(ev, problems)
    elif layer == "record":
        found = _record(ev, problems)
    else:
        return {"verdict": "REJECTED", "digest": c.get("digest"), "problems": [f"unknown layer {layer!r}"]}
    claimed = [(f["kind"], f["code"]) for f in c.get("findings") or []]
    if sorted(found) != sorted(claimed):
        problems.append(f"findings: re-derived {sorted(found)}, the certificate lists {sorted(claimed)}")
    want = "CERTIFIED" if not found else "REFUSED"
    if want != c.get("verdict"):
        problems.append(f"verdict: re-derived {want}, the certificate says {c.get('verdict')}")
    notes = []
    if policy is not None:
        for p in bind(c, policy):
            (notes if "made before 1.70" in p else problems).append(p)
    return {"verdict": "VERIFIED" if not problems else "REJECTED", "digest": c.get("digest"),
            "claims": c.get("verdict"), "layer": layer, "summary": c["change"].get("summary"),
            "kinds": sorted({k for k, _ in found}), "problems": problems, "notes": notes,
            "bound_to_policy": policy is not None and not problems}


def main(argv=None):
    a = list(sys.argv[1:] if argv is None else argv)
    as_json = "--json" in a
    a = [x for x in a if x != "--json"]
    policy = None
    if "--policy" in a:
        i = a.index("--policy")
        if i + 1 >= len(a):
            print("--policy needs a file")
            return 2
        with open(a[i + 1], encoding="utf-8") as f:
            policy = json.load(f)
        a = a[:i] + a[i + 2:]
    if not a:
        print(__doc__)
        return 2
    rs = []
    for p in a:
        with open(p, encoding="utf-8") as f:
            rs.append(dict(check(json.load(f), policy), file=p))
    if as_json:
        print(json.dumps(rs, indent=2))
    else:
        for r in rs:
            print(f"{r['verdict']:9s} {r.get('claims', '?'):9s} {r.get('layer', '?'):7s} "
                  f"{', '.join(r.get('kinds') or []) or '-':28s} {r['file']}")
            for p in r["problems"]:
                print("  - " + p)
            for p in r.get("notes") or []:
                print("  note: " + p)
        if policy is None:
            print("Checked for internal consistency only. Add --policy POLICY.json to check against your policy.")
    return 0 if all(r["verdict"] == "VERIFIED" for r in rs) else 1


if __name__ == "__main__":
    sys.exit(main())
