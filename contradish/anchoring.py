"""
contradish/anchoring.py -- invariants whose meaning cannot be changed by
redefining what they mention.

THE PROBLEM. An invariant in a charter is written in the specification's own
vocabulary. "Defective items returned within the window are refunded in
full" reads the defined name `eligible`. A later version can redefine
`eligible` to exclude defective items. The invariant then applies to no
situation at all, the per-change check proves it over every region of the
new version (there are zero such regions), and the change is certified
legitimate. Entrenching the invariant's TEXT did not entrench its MEANING.
We call this definitional erosion. A second route is lapse by omission: a
lower bound or equality on an action's argument ("the refund equals the
price") is vacuously satisfied wherever the action is no longer taken.

THE METHOD. An invariant is ANCHORED when it is entrenched: every policy
name it reads (definitions and parameters, transitively) is replaced by the
definition in force at that moment, until only situation facts remain, plus
any names the charter author explicitly declares LIVE (deliberately left to
the policy, e.g. a return window that the policy owner may legitimately
move). The anchored invariant, together with a snapshot of the facts it
reads, is the invariant's meaning from then on. Every later version is
checked against the anchor, exactly, over its entire situation space:

  vocabulary   every fact the anchor reads still exists, with the same type,
               no enum value removed, and no numeric range narrowed (a
               narrowed vocabulary is erosion by another route);
  holds        the anchored invariant holds in every region (symbolic, exact);
  no lapse     for guarantees (bounds with == or >=), the action is still
               taken wherever the anchored scope applies, unless it was not
               taken there in the anchored version either.

Live names are reported with the invariant, so whoever can change them is
visibly part of who can change the invariant (amendment_closure.py counts
them). The independent re-check (check_anchored_independent) evaluates every
finite fact combination at the boundary points of every numeric fact with
its own evaluator, without the symbolic engine.

Behavioral Update Fidelity was introduced by Michele Joseph in 2026.
"""

from __future__ import annotations

import copy
import hashlib
import itertools
from fractions import Fraction
from typing import Any, Iterable, Optional

from contradish.policy_program import FORBIDDEN, OBLIGATORY, PolicyProgram, ProgramError, canonical_json

__all__ = ["ANCHOR_SCHEMA", "anchor_invariants", "check_anchored", "check_anchored_independent",
           "mutable_reads", "inline"]

ANCHOR_SCHEMA = "contradish.invariant_anchor/1.0"
GUARANTEE_OPS = ("==", ">=")
ATTRIBUTION = "Behavioral Update Fidelity was introduced by Michele Joseph in 2026."


def _program(x) -> PolicyProgram:
    return x.program if hasattr(x, "program") else x


def _digest(obj: Any) -> str:
    return "sha256:" + hashlib.sha256(canonical_json(obj).encode("utf-8")).hexdigest()


# ─────────────────────────────────────────────────────────────────────────────
# Inlining
# ─────────────────────────────────────────────────────────────────────────────

def mutable_reads(p: PolicyProgram, e: Any, _seen: Optional[set] = None) -> set:
    """Every definition or parameter an expression reads, transitively (facts excluded)."""
    seen = set() if _seen is None else _seen
    if isinstance(e, str):
        if e in p.facts or e in seen:
            return seen
        if e in p.params:
            seen.add(e)
        elif e in p.defs:
            seen.add(e)
            mutable_reads(p, p.defs[e], seen)
        return seen
    if isinstance(e, list) and e and e[0] != "q":
        for x in e[1:]:
            mutable_reads(p, x, seen)
    return seen


def inline(p: PolicyProgram, e: Any, live: Iterable[str] = ()) -> Any:
    """`e` with every definition and parameter replaced by its current meaning, except live names."""
    live = set(live)
    if isinstance(e, str):
        if e in p.facts or e in live:
            return e
        if e in p.params:
            v = p.params[e]
            return v if isinstance(v, (bool, int, float)) else ["q", v]
        if e in p.defs:
            return inline(p, p.defs[e], live)
        raise ProgramError(f"unknown name {e!r}")
    if isinstance(e, list):
        if not e or e[0] == "q":
            return copy.deepcopy(e)
        return [e[0]] + [inline(p, x, live) for x in e[1:]]
    return e


def _facts_read(e: Any, facts: dict) -> set:
    if isinstance(e, str):
        return {e} if e in facts else set()
    if isinstance(e, list) and e and e[0] != "q":
        out = set()
        for x in e[1:]:
            out |= _facts_read(x, facts)
        return out
    return set()


# ─────────────────────────────────────────────────────────────────────────────
# Anchoring
# ─────────────────────────────────────────────────────────────────────────────

def anchor_invariants(version, ids: Optional[list] = None, live: Optional[dict] = None) -> dict:
    """
    Fix the meaning of invariants as of `version` (a PolicyProgram or pinned
    version). `ids` defaults to the charter's entrenched invariants. `live`
    maps an invariant id to names deliberately left live; an invariant may
    also declare them itself under "live".
    """
    p = _program(version)
    charter = copy.deepcopy(p.spec.get("charter") or {})
    invs = {i["id"]: i for i in charter.get("invariants") or []}
    ids = list(ids) if ids is not None else list(charter.get("entrenched") or [])
    live = live or {}
    out = []
    for iid in ids:
        if iid not in invs:
            raise ProgramError(f"no invariant {iid!r} in the charter")
        inv = invs[iid]
        keep = sorted(set(live.get(iid, [])) | set(inv.get("live") or []))
        for n in keep:
            if n not in p.params and n not in p.defs:
                raise ProgramError(f"invariant {iid}: live name {n!r} is not a definition or parameter")
        when = inv.get("when", True)
        a_when = inline(p, when, keep)
        a_rhs = inline(p, inv["rhs"], keep) if inv.get("kind") == "bound" else None
        reads = sorted(mutable_reads(p, when) | (mutable_reads(p, inv["rhs"]) if a_rhs is not None else set()))
        facts = _facts_read(a_when, p.facts) | (_facts_read(a_rhs, p.facts) if a_rhs is not None else set())
        # live names read facts too: their facts are part of the vocabulary only through v2's definition
        out.append({
            "id": iid, "text": inv.get("text", ""), "kind": inv.get("kind", "modality"),
            "step": inv["step"], "modality_in": inv.get("modality_in"), "arg": inv.get("arg"),
            "op": inv.get("op"), "rhs_text": inv.get("rhs_text"),
            "when_as_written": when, "rhs_as_written": inv.get("rhs"),
            "when": a_when, "rhs": a_rhs, "live": keep,
            "names_frozen": [n for n in reads if n not in keep],
            "fact_schema": {f: copy.deepcopy(p.facts[f]) for f in sorted(facts)},
            "guarantee": inv.get("kind") == "bound" and inv.get("op") in GUARANTEE_OPS,
        })
    doc = {"schema": ANCHOR_SCHEMA, "program_id": p.id, "anchored_in": p.digest(),
           "invariants": out, "attribution": ATTRIBUTION}
    doc["digest"] = _digest({k: v for k, v in doc.items() if k != "digest"})
    return doc


def _vocabulary(p2: PolicyProgram, inv: dict) -> list:
    probs = []
    for f, old in inv["fact_schema"].items():
        new = p2.facts.get(f)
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
            if Fraction(str(new.get("min"))) > Fraction(str(old.get("min"))) or \
                    Fraction(str(new.get("max"))) < Fraction(str(old.get("max"))):
                probs.append(f"fact {f!r} range narrowed [{old.get('min')}, {old.get('max')}] -> "
                             f"[{new.get('min')}, {new.get('max')}]")
    for n in inv["live"]:
        if n not in p2.params and n not in p2.defs:
            probs.append(f"live name {n!r} no longer exists")
    if inv["step"] not in p2.step_ids():
        probs.append(f"action {inv['step']!r} no longer exists")
    return probs


def _anchored_charter(anchor: dict) -> dict:
    invs = []
    for a in anchor["invariants"]:
        i = {"id": a["id"], "text": a["text"], "kind": a["kind"], "step": a["step"], "when": a["when"]}
        if a["kind"] == "bound":
            i.update({"arg": a["arg"], "op": a["op"], "rhs": a["rhs"], "rhs_text": a.get("rhs_text")})
        else:
            i["modality_in"] = a["modality_in"]
        invs.append(i)
    return {"invariants": invs}


def check_anchored(version, anchor: dict, baseline=None) -> dict:
    """
    Do the anchored invariants hold over the entire situation space of
    `version`? `baseline` (normally the anchored version, or the previous
    version) decides which lapses are new. Exact: uses the symbolic engine.
    """
    from contradish.charter import _augment, check_invariants
    from contradish.symbolic import OutsideFragment, decompose, fact_signature
    p2 = _program(version)
    if anchor.get("schema") != ANCHOR_SCHEMA:
        raise ProgramError("not an invariant anchor")
    vocab = {a["id"]: _vocabulary(p2, a) for a in anchor["invariants"]}
    ok_ids = [a for a in anchor["invariants"] if not vocab[a["id"]]]
    results = []
    for a in anchor["invariants"]:
        if vocab[a["id"]]:
            results.append({"id": a["id"], "text": a["text"], "holds": False, "vocabulary": vocab[a["id"]],
                            "violations": [], "lapses": [], "regions_in_scope": None})
    if ok_ids:
        sub = dict(anchor, invariants=ok_ids)
        ch = _anchored_charter(sub)
        a2 = _augment(p2, ch)
        progs = [a2]
        p1 = _program(baseline) if baseline is not None else None
        if p1 is not None:
            try:
                same = fact_signature(p1) == fact_signature(p2)
            except OutsideFragment:
                same = False
            if same and all(a["step"] in p1.step_ids() for a in ok_ids):
                progs.append(_augment(p1, ch))
        steps = sorted({a["step"] for a in ok_ids}) + [f"__i_{a['id']}" for a in ok_ids] + \
            [f"__r_{a['id']}" for a in ok_ids if a["kind"] == "bound"]
        cells = decompose(progs, steps)
        checked = {r["id"]: r for r in check_invariants(p2, ch, cells, index=0)}
        for a in ok_ids:
            r = checked[a["id"]]
            lapses = []
            if a["guarantee"]:
                for cell, norms in cells:
                    if norms[0][f"__i_{a['id']}"].modality != OBLIGATORY:
                        continue
                    if norms[0][a["step"]].modality != FORBIDDEN:
                        continue
                    if len(norms) > 1 and norms[1][a["step"]].modality == FORBIDDEN:
                        continue          # not taken in the baseline either: not a new lapse
                    lapses.append({"situation": cell.rep(), "condition": cell.describe(),
                                   "found": f"{a['step']} is no longer taken"})
            results.append({"id": a["id"], "text": a["text"], "holds": r["holds"] and not lapses,
                            "vocabulary": [], "violations": r["violations"],
                            "violation_count": r["violation_count"], "lapses": lapses[:5],
                            "lapse_count": len(lapses), "regions_in_scope": r["regions_checked"],
                            "live": a["live"], "names_frozen": a["names_frozen"]})
    order = {a["id"]: k for k, a in enumerate(anchor["invariants"])}
    results.sort(key=lambda r: order[r["id"]])
    return {"anchor": anchor["digest"], "version": p2.digest(), "holds": all(r["holds"] for r in results),
            "invariants": _plain(results),
            "method": "exact symbolic decomposition of the version's entire situation space"}


# ─────────────────────────────────────────────────────────────────────────────
# Independent re-check: own evaluator, enumeration, no symbolic engine
# ─────────────────────────────────────────────────────────────────────────────

def _plain(o: Any) -> Any:
    """JSON-safe copy: exact rationals become int or float."""
    if isinstance(o, Fraction):
        return int(o) if o.denominator == 1 else float(o)
    if isinstance(o, dict):
        return {k: _plain(v) for k, v in o.items()}
    if isinstance(o, (list, tuple)):
        return [_plain(v) for v in o]
    return o


def _q(x) -> Fraction:
    return x if isinstance(x, Fraction) else (Fraction(x) if isinstance(x, int) else Fraction(str(x)))


def _ev(spec: dict, e: Any, s: dict, memo: dict) -> Any:
    """A separate evaluator for the policy expression language (canonical form)."""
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


def _step_of(spec: dict, sid: str) -> dict:
    for c in spec["clauses"].values():
        if sid in (c.get("steps") or {}):
            return c["steps"][sid]
    raise KeyError(sid)


def _grid(facts: dict, extra: Optional[dict] = None) -> Iterable[dict]:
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
            pts |= {p for p in (extra or {}).get(f, set()) if lo <= p <= hi}
            axes.append((f, sorted(pts)))
    for combo in itertools.product(*[a[1] for a in axes]):
        yield dict(zip([a[0] for a in axes], combo))


def _thresholds(e: Any) -> list:
    """Numeric literals in an expression: candidate boundary points for the grid."""
    out = []
    if isinstance(e, (int, float)) and not isinstance(e, bool):
        out.append(_q(e))
    elif isinstance(e, list) and e and e[0] != "q":
        for x in e[1:]:
            out += _thresholds(x)
    return out


def check_anchored_independent(version, anchor: dict, baseline=None) -> dict:
    """
    Re-derive the anchored verdict by enumeration with a separate evaluator:
    every finite fact combination, at the boundary points of each numeric fact
    (its min, max, neighbours of both, declared sample values, and every
    numeric literal in the program and anchor, with its neighbours). Sound for
    violations it finds; agreement with the symbolic proof is the cross-check.
    """
    p2 = _program(version)
    spec2 = p2.to_dict()
    spec1 = _program(baseline).to_dict() if baseline is not None else None
    lits = set()
    for c in spec2["clauses"].values():
        for v in (c.get("params") or {}).values():
            if isinstance(v, (int, float)) and not isinstance(v, bool):
                lits.add(_q(v))
        for d in (c.get("define") or {}).values():
            lits |= set(_thresholds(d))
    for a in anchor["invariants"]:
        lits |= set(_thresholds(a["when"])) | set(_thresholds(a["rhs"]))
    extra = {f: {x + d for x in lits for d in (Fraction(-1), Fraction(0), Fraction(1))}
             for f, t in p2.facts.items() if t.get("type") == "int"}
    for f, t in p2.facts.items():
        if t.get("type") == "number":
            r = _q(t.get("resolution", "0.01"))
            extra[f] = {x + d for x in lits for d in (-r, Fraction(0), r)}
    out = []
    for a in anchor["invariants"]:
        vocab = _vocabulary(p2, a)
        if vocab:
            out.append({"id": a["id"], "holds": False, "vocabulary": vocab, "counterexample": None, "points": 0})
            continue
        st = _step_of(spec2, a["step"])
        bad, n = None, 0
        for s in _grid(p2.facts, extra):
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
                    if spec1 is not None and a["step"] in {k for c in spec1["clauses"].values()
                                                           for k in (c.get("steps") or {})}:
                        s1 = _step_of(spec1, a["step"])
                        m1 = {}
                        was = bool(_ev(spec1, s1.get("when", True), s, m1)) or (
                            "allowed_when" in s1 and bool(_ev(spec1, s1["allowed_when"], s, m1)))
                    if was is None or was:
                        bad = {"situation": s, "found": f"{a['step']} is no longer taken"}
                        break
                continue
            arg = _ev(spec2, (st.get("args") or {})[a["arg"]], s, m2)
            sc = Fraction(100)
            arg = Fraction((abs(arg * sc) + Fraction(1, 2)).__floor__() * (1 if arg >= 0 else -1)) / sc
            rhs = _ev(spec2, a["rhs"], s, m2)
            d = arg - rhs
            tol = Fraction(1, 200)
            if (a["op"] == "<=" and d > tol) or (a["op"] == ">=" and d < -tol) or (a["op"] == "==" and abs(d) > tol):
                bad = {"situation": s, "found": f"{a['arg']} - rhs = {float(d):.4g}"}
                break
        out.append({"id": a["id"], "holds": bad is None, "vocabulary": [], "counterexample": bad, "points": n})
    return {"holds": all(r["holds"] for r in out), "invariants": _plain(out),
            "method": "enumeration over all finite facts x numeric boundary points, separate evaluator"}
