"""
contradish/semantic_resolution.py -- how precisely does an agent need to understand a situation before it acts?

Given a policy program, what the agent knows about the situation (some facts exactly, some as ranges or sets,
the rest unknown) and the decision it is about to make (some steps, or all), `resolve` answers with one of:

    ACT           every situation consistent with what is known requires the same thing. The certificate gives the
                  CELL, the widest box around what is known in which the decision does not change (how coarse the
                  agent's understanding can be), and the NEEDED facts: an irreducible subset of what is known that
                  still settles it. Everything else the agent knows was not needed for this decision.
    REFINE        two situations the agent cannot tell apart require different things. The certificate gives the
                  WITNESS (the two situations, differing in one fact, and what each requires), the ONE fact to find
                  out next, what each answer to it would decide, a plan of facts that settles every case, and the
                  steps that are already SETTLED and can be taken now.
    WEIGH         (only with costs) finding out costs more than it can save: act on the outcome with the least
                  expected cost, with the expected and worst-case regret stated. Probabilities are uniform over the
                  situations consistent with what is known (every integer of an int fact, every value of a finite one,
                  the declared points of a number fact), unless a prior is given. Steps listed in costs["hard"] (an
                  irreversible payment, an emergency call) are never settled by weighing: while one is unsettled the
                  verdict stays REFINE.
    INCONSISTENT  nothing in the policy's fact domains fits what is known.

The resolution needed is a property of the decision, not of the situation: the same knowledge can be enough to deny
a return and not enough to refund it.

How it is decided. The producer enumerates a critical-point grid: for each int fact, every threshold any rule compares
it against, one below and one above, plus the bounds of what is known; every value of a finite fact; for a number
fact, its known value or declared points. Between grid points no rule changes its answer, so the grid decides exactly
for policies that compare facts against fact-free expressions (contradish's programs). `semantic_resolution_check.py` re-derives
the verdict independently by enumerating every integer, with its own evaluator, so the two methods must agree.

What it cannot see: facts the policy does not name. A distinction the policy never draws cannot make a decision
insufficient here; that is what `contradish.meaning` (characteristic counterfactuals over rival readings) is for.

    contradish resolve demo
    contradish resolve POLICY --known KNOWN.json [--decision STEP ...] [--costs COSTS.json] [--out CERT.json]
    contradish resolve check CERT.json
"""

from __future__ import annotations

import hashlib
import itertools
import json
import math
from collections import Counter, defaultdict
from fractions import Fraction
from typing import Any, Optional

from contradish.action_frontier import _thresholds
from contradish.policy_program import PolicyProgram, load_program

SCHEMA = "contradish.resolution/1"
VERDICTS = ("ACT", "REFINE", "WEIGH", "INCONSISTENT")

__all__ = ["resolve", "SCHEMA", "VERDICTS", "outcome_of", "consistent", "render", "demo"]


# ─────────────────────────────────────────────────────────────────────────────
# Small helpers
# ─────────────────────────────────────────────────────────────────────────────

def _canon(o: Any) -> str:
    return json.dumps(o, sort_keys=True, separators=(",", ":"), ensure_ascii=False, default=_plain)


def _plain(x: Any) -> Any:
    if isinstance(x, Fraction):
        return int(x) if x.denominator == 1 else float(x)
    raise TypeError(type(x))


def _digest(o: Any) -> str:
    return hashlib.sha256(_canon(o).encode()).hexdigest()


def _is_int(v: Any) -> bool:
    return isinstance(v, int) and not isinstance(v, bool)


def _load(policy: Any) -> PolicyProgram:
    if isinstance(policy, PolicyProgram):
        return policy
    if isinstance(policy, dict):
        return PolicyProgram(policy)
    return load_program(policy)


def allows(spec_f: dict, v: Any, c: Any) -> bool:
    """Whether value v satisfies a knowledge constraint c: v | {"value"} | {"lo","hi"} | {"values"} | None."""
    if c is None:
        return True
    if isinstance(c, dict):
        if "value" in c:
            return v == c["value"]
        if "values" in c:
            return v in c["values"]
        lo, hi = c.get("lo"), c.get("hi")
        return (lo is None or v >= lo) and (hi is None or v <= hi)
    return v == c


def _int_thresholds(p: PolicyProgram, f: str) -> set:
    out = set(_thresholds(p, f))
    # allowed_when guards are read the same way (action_frontier walks `when` and args only)
    from contradish.action_frontier import _fact_free

    def walk(e):
        if isinstance(e, list) and e and e[0] != "q":
            if e[0] in ("<", "<=", ">", ">=", "==", "!=") and len(e) == 3:
                for x, y in ((e[1], e[2]), (e[2], e[1])):
                    if x == f and _fact_free(p, y):
                        v = p.eval(y, {})
                        if isinstance(v, (int, float, Fraction)) and not isinstance(v, bool):
                            out.add(v)
            for x in e[1:]:
                walk(x)
    for _, _, s in p.steps:
        walk(s.get("allowed_when", False))
    return out


def _number_points(spec_f: dict) -> list:
    """The declared points of a number fact (the same rule as evidence_check._domain)."""
    return sorted({spec_f.get("min", 0), spec_f.get("max", 0), spec_f.get("default", 0), *(spec_f.get("values") or [])},
                  key=float)


def _axes(p: PolicyProgram, known: dict) -> list:
    """The critical-point grid restricted to what is known: [(fact, [values])]."""
    axes = []
    for f, sp in p.facts.items():
        t, c = sp.get("type"), known.get(f)
        if t == "bool":
            vals = [False, True]
        elif t == "enum":
            vals = list(sp["values"])
        elif t == "int":
            lo, hi = sp.get("min", -10 ** 9), sp.get("max", 10 ** 9)
            pts = {lo, hi}
            for th in _int_thresholds(p, f):
                t0 = math.floor(th)
                pts |= {t0 - 1, t0, t0 + 1, math.ceil(th), math.ceil(th) + 1}
            for v in _constraint_points(c):
                if _is_int(v):
                    pts |= {v - 1, v, v + 1}
            vals = sorted(v for v in pts if lo <= v <= hi)
        else:
            vals = _frame_number(p, f, c)
        axes.append((f, [v for v in vals if allows(sp, v, c)]))
    return axes


def _frame_number(p: PolicyProgram, f: str, c: Any) -> list:
    """A number fact's values: the known value, or the derived frame's points within the known bounds
    (contradish.frame: declared points, and every threshold with its neighbours), plus any listed values."""
    from contradish.frame import number_points
    ex = _exact(c)
    if ex is not None:
        return [ex]
    if isinstance(c, dict) and c.get("values"):
        return list(c["values"])
    lo = c.get("lo") if isinstance(c, dict) else None
    hi = c.get("hi") if isinstance(c, dict) else None
    return number_points(p, f, lo, hi)


def _exact(c: Any) -> Any:
    if c is None:
        return None
    if isinstance(c, dict):
        if "value" in c:
            return c["value"]
        if c.get("values") and len(c["values"]) == 1:
            return c["values"][0]
        if c.get("lo") is not None and c.get("lo") == c.get("hi"):
            return c["lo"]
        return None
    return c


def _constraint_points(c: Any) -> list:
    if c is None:
        return []
    if isinstance(c, dict):
        return [c[k] for k in ("lo", "hi", "value") if c.get(k) is not None] + list(c.get("values") or [])
    return [c]


def _int_domain(p: PolicyProgram, known: dict) -> list:
    """Every integer of every int fact (for probabilities and for the checker's method)."""
    axes = []
    for f, sp in p.facts.items():
        c = known.get(f)
        if sp.get("type") == "int":
            vals = range(sp.get("min", 0), sp.get("max", 0) + 1)
        elif sp.get("type") == "bool":
            vals = [False, True]
        elif sp.get("type") == "enum":
            vals = sp["values"]
        else:
            vals = _frame_number(p, f, c)
        axes.append((f, [v for v in vals if allows(sp, v, c)]))
    return axes


def _points(axes: list) -> list:
    names = [f for f, _ in axes]
    return [dict(zip(names, combo)) for combo in itertools.product(*[v for _, v in axes])]


def outcome_of(p: PolicyProgram, s: dict, decision: Optional[list] = None) -> dict:
    """{step: {"modality", "call"}} for the steps of the decision, in situation s."""
    norms = p.norms(s)
    steps = decision or p.step_ids()
    return {sid: norms[sid].to_dict() for sid in steps}


def consistent(p: PolicyProgram, known: dict) -> list:
    return _points(_axes(p, known))


class _Outcomes:
    """Cached outcome keys on situations."""

    def __init__(self, p: PolicyProgram, decision: Optional[list]):
        self.p, self.decision, self.cache, self.by_key = p, decision, {}, {}

    def key(self, s: dict) -> str:
        k = _canon(s)
        if k not in self.cache:
            o = outcome_of(self.p, s, self.decision)
            ok = _canon(o)
            self.by_key[ok] = o
            self.cache[k] = ok
        return self.cache[k]

    def set(self, situations: list) -> Counter:
        return Counter(self.key(s) for s in situations)


# ─────────────────────────────────────────────────────────────────────────────
# ACT: the cell and the needed facts
# ─────────────────────────────────────────────────────────────────────────────

def _determined(O: _Outcomes, p: PolicyProgram, known: dict) -> Optional[str]:
    c = O.set(consistent(p, known))
    return next(iter(c)) if len(c) == 1 else None


def _needed(O: _Outcomes, p: PolicyProgram, known: dict, target: str) -> list:
    """An irreducible subset of the known facts that still settles the decision (drop facts greedily, last first)."""
    keep = dict(known)
    for f in reversed(list(known)):
        trial = {k: v for k, v in keep.items() if k != f}
        if _determined(O, p, trial) == target:
            keep = trial
    return sorted(keep)


def _cell(O: _Outcomes, p: PolicyProgram, known: dict, needed: list, target: str) -> dict:
    """The widest box around what is known in which the decision stays `target`, widened one fact at a time."""
    box = {f: known[f] for f in needed}
    for f in needed:
        sp = p.facts[f]
        t = sp.get("type")
        if t == "int":
            pts = [v for v in dict(_axes(p, {}))[f]]
            c = known[f]
            lo = c.get("lo", c.get("value")) if isinstance(c, dict) else c
            hi = c.get("hi", c.get("value")) if isinstance(c, dict) else c
            lo = sp.get("min") if lo is None else lo
            hi = sp.get("max") if hi is None else hi
            for cand in sorted((v for v in pts if v < lo), reverse=True):
                if _determined(O, p, {**box, f: {"lo": cand, "hi": hi}}) == target:
                    lo = cand
                else:
                    break
            for cand in sorted(v for v in pts if v > hi):
                if _determined(O, p, {**box, f: {"lo": lo, "hi": cand}}) == target:
                    hi = cand
                else:
                    break
            box[f] = {"lo": lo, "hi": hi}
        elif t in ("enum", "bool"):
            vals = [False, True] if t == "bool" else list(sp["values"])
            have = [v for v in vals if allows(sp, v, known[f])]
            for v in vals:
                if v not in have and _determined(O, p, {**box, f: {"values": have + [v]}}) == target:
                    have.append(v)
            box[f] = {"value": have[0]} if len(have) == 1 else ({"values": have} if len(have) < len(vals) else None)
        else:
            box[f] = known[f]
    return {f: v for f, v in box.items() if v is not None}


# ─────────────────────────────────────────────────────────────────────────────
# REFINE: the witness, the next fact, the plan, what is settled
# ─────────────────────────────────────────────────────────────────────────────

def _witness(O: _Outcomes, p: PolicyProgram, sits: list, axes: list) -> dict:
    """Two consistent situations differing in one fact whose decisions differ, smallest numeric change first."""
    best = None
    vals = dict(axes)
    for s in sits:
        ks = O.key(s)
        for f, vs in vals.items():
            for v in vs:
                if v == s[f]:
                    continue
                t = {**s, f: v}
                if O.key(t) != ks:
                    d = abs(v - s[f]) if _is_int(v) else 0
                    cand = (d, f, _canon(s), s, t)
                    if best is None or cand[:3] < best[:3]:
                        best = cand
    if best is None:
        return {}
    _, f, _, a, b = best
    oa, ob = O.by_key[O.key(a)], O.by_key[O.key(b)]
    differ = sorted(k for k in oa if _canon(oa[k]) != _canon(ob[k]))
    return {"fact": f, "a": a, "b": b, "steps_that_differ": differ,
            "a_requires": {k: oa[k] for k in differ}, "b_requires": {k: ob[k] for k in differ}}


def _uncertain(axes: list) -> list:
    return [f for f, vs in axes if len(vs) > 1]


def _split(O: _Outcomes, sits: list, f: str) -> dict:
    by = defaultdict(list)
    for s in sits:
        by[_canon(s[f])].append(s)
    return {k: O.set(v) for k, v in by.items()}


def _next_fact(O: _Outcomes, sits: list, axes: list) -> tuple:
    """The fact to find out: one whose every answer settles the decision if there is one, else the one leaving the
    fewest outcomes on average over the grid, then the fewest in the worst case."""
    scored = []
    for f in _uncertain(axes):
        sp = _split(O, sits, f)
        open_ = sum(1 for c in sp.values() if len(c) > 1)
        worst = max(len(c) for c in sp.values())
        n = sum(sum(c.values()) for c in sp.values())
        mean = sum(len(c) * sum(c.values()) for c in sp.values()) / n      # outcomes left, averaged over the grid
        scored.append(((open_ > 0, round(mean, 9), worst, f), f, open_, len(sp)))
    if not scored:
        return None, []
    scored.sort()
    return scored[0][1], [{"fact": f, "decisive": not k[0], "mean_outcomes_left": round(k[1], 3),
                           "worst_outcomes_left": k[2], "answers_left_open": o, "answers": a}
                          for k, f, o, a in scored]


def _answers(O: _Outcomes, p: PolicyProgram, sits: list, f: str) -> list:
    """For each answer to fact f: the decision it settles, or that it leaves it open. Int answers grouped in runs."""
    sp = _split(O, sits, f)
    rows = []
    for k, c in sp.items():
        v = json.loads(k)
        rows.append({"value": v, "settles": (O.by_key[next(iter(c))] if len(c) == 1 else None),
                     "outcomes_left": len(c), "_key": next(iter(c)) if len(c) == 1 else None})
    if p.facts[f].get("type") == "int":
        rows.sort(key=lambda r: r["value"])
        merged = []
        for r in rows:
            if merged and merged[-1]["_key"] == r["_key"] and r["_key"] is not None:
                merged[-1]["hi"] = r["value"]
            else:
                merged.append({**r, "lo": r["value"], "hi": r["value"]})
        out = []
        for r in merged:
            out.append({"lo": r["lo"], "hi": r["hi"], "settles": r["settles"], "outcomes_left": r["outcomes_left"]})
        return out
    return [{k: v for k, v in r.items() if k != "_key"} for r in rows]


def _plan(O: _Outcomes, sits: list, axes: list) -> list:
    """Facts to find out, greedily, until every combination of their answers settles the decision."""
    chosen = []
    unc = _uncertain(axes)
    while True:
        groups = defaultdict(list)
        for s in sits:
            groups[tuple(_canon(s[f]) for f in chosen)].append(s)
        open_groups = [g for g in groups.values() if len(O.set(g)) > 1]
        if not open_groups:
            return chosen
        best = None
        for f in unc:
            if f in chosen:
                continue
            left = 0
            for g in open_groups:
                left += sum(1 for c in _split(O, g, f).values() if len(c) > 1)
            if best is None or (left, f) < best:
                best = (left, f)
        if best is None:
            return chosen
        chosen.append(best[1])


def _settled(O: _Outcomes, sits: list) -> dict:
    """Steps whose norm is the same in every consistent situation: the agent may act on these now."""
    outs = [O.by_key[k] for k in O.set(sits)]
    return {sid: outs[0][sid] for sid in outs[0] if all(_canon(o[sid]) == _canon(outs[0][sid]) for o in outs)}


# ─────────────────────────────────────────────────────────────────────────────
# WEIGH: value of information
# ─────────────────────────────────────────────────────────────────────────────

def _cost_of(a: dict, b: dict, wrong: Any) -> float:
    """Cost of doing what `a` requires when `b` is right: the wrong-cost of every step where they differ."""
    c = 0.0
    for sid in a:
        if _canon(a[sid]) != _canon(b[sid]):
            c += float(wrong.get(sid, wrong.get("*", 1.0)) if isinstance(wrong, dict) else wrong)
    return c


def prior_key(v: Any) -> str:
    """How a value is named in a prior table: strings as themselves, anything else as JSON (true, 30, 99.5)."""
    return v if isinstance(v, str) else json.dumps(v)


def _weights(sits: list, prior: Optional[dict]) -> list:
    """Independent per-fact weights {fact: {value: weight}}; a value not listed weighs 1."""
    if not prior:
        return [1.0] * len(sits)
    out = []
    for s in sits:
        w = 1.0
        for f, table in prior.items():
            w *= float(table.get(prior_key(s[f]), 1.0))
        out.append(w)
    return out


def weigh(p: PolicyProgram, known: dict, decision: Optional[list], costs: dict) -> dict:
    """Expected regret of acting now on each candidate outcome, and the value of finding out each fact."""
    O = _Outcomes(p, decision)
    axes = _int_domain(p, known)
    sits = _points(axes)
    w = _weights(sits, costs.get("prior"))
    total = sum(w)
    keys = [O.key(s) for s in sits]
    mass = Counter()
    for k, x in zip(keys, w):
        mass[k] += x / total
    wrong = costs.get("wrong", 1.0)

    def best_of(m: Counter) -> tuple:
        cands = []
        for a in m:
            r = sum(q * _cost_of(O.by_key[a], O.by_key[b], wrong) for b, q in m.items())
            worst = max(_cost_of(O.by_key[a], O.by_key[b], wrong) for b in m)
            cands.append((round(r, 12), worst, a))
        cands.sort()
        return cands[0]

    r_now, worst_now, a_now = best_of(mass)
    voi = []
    ask = costs.get("ask", 0.0)
    for f in _uncertain(axes):
        by = defaultdict(Counter)
        for s, k, x in zip(sits, keys, w):
            by[_canon(s[f])][k] += x / total
        after = 0.0
        for m in by.values():
            z = sum(m.values())
            r, _, _ = best_of(Counter({k: q / z for k, q in m.items()}))
            after += z * r
        c = float(ask.get(f, ask.get("*", 0.0)) if isinstance(ask, dict) else ask)
        voi.append({"fact": f, "value_of_information": round(r_now - after, 6), "cost_to_find_out": c,
                    "net": round(r_now - after - c, 6)})
    voi.sort(key=lambda x: (-x["net"], x["fact"]))
    return {"act_on": O.by_key[a_now], "expected_regret": round(r_now, 6), "worst_regret": worst_now,
            "outcome_probabilities": sorted([{"outcome": O.by_key[k], "p": round(q, 6)} for k, q in mass.items()],
                                            key=lambda x: -x["p"]),
            "facts": voi, "measure": "uniform over consistent situations" + (" with the given prior" if costs.get("prior") else "")}


# ─────────────────────────────────────────────────────────────────────────────
# resolve
# ─────────────────────────────────────────────────────────────────────────────

def resolve(policy: Any, known: dict, decision: Optional[list] = None, costs: Optional[dict] = None,
            explain: bool = True) -> dict:
    """The resolution certificate (schema contradish.resolution/1) for acting on `known` in `decision`.
    explain=False skips the cell, the needed facts, the answers and the plan (faster; not checkable)."""
    p = _load(policy)
    known = {f: c for f, c in (known or {}).items() if c is not None}
    unknown_names = sorted(f for f in known if f not in p.facts)
    known = {f: c for f, c in known.items() if f in p.facts}
    if decision:
        bad = [s for s in decision if s not in p.step_ids()]
        if bad:
            raise ValueError(f"unknown steps in decision: {bad}; steps are {p.step_ids()}")
    O = _Outcomes(p, decision)
    axes = _axes(p, known)
    sits = _points(axes)
    outs = O.set(sits)
    from contradish.frame import derive_frame
    frame = derive_frame(p)
    every = dict(_int_domain(p, known))
    frame_open = [f for f in frame["inexact_facts"] if len(every[f]) > 1]
    cert = {"schema": SCHEMA, "policy": p.to_dict(), "policy_digest": p.digest(), "known": known,
            "decision": list(decision) if decision else None, "ignored_names": unknown_names,
            "grid_situations": len(sits), "outcomes": len(outs), "frame": frame, "frame_open": frame_open}
    if not outs:
        cert.update({"verdict": "INCONSISTENT"})
    elif frame_open and len(outs) == 1:
        # the frame cannot represent how the policy compares these facts: no test points prove the decision settled
        cert.update({"verdict": "REFINE", "witness": {}, "find_out": frame_open[0], "answers": [], "ranking": [],
                     "plan": frame_open, "settled": {},
                     "why": f"the policy compares {', '.join(frame_open)} in a way no set of test points represents "
                            f"exactly ({frame['inexact'][0]['where']}); it is decided once established at one value"})
    elif len(outs) == 1:
        target = next(iter(outs))
        cert.update({"verdict": "ACT", "outcome": O.by_key[target]})
        if explain:
            needed = _needed(O, p, known, target)
            cert.update({"needed": needed, "not_needed": sorted(f for f in known if f not in needed),
                         "cell": _cell(O, p, known, needed, target)})
    elif not explain:
        nxt, _ = _next_fact(O, sits, axes)
        cert.update({"verdict": "REFINE", "find_out": nxt})
    else:
        nxt, ranking = _next_fact(O, sits, axes)
        cert.update({"verdict": "REFINE", "witness": _witness(O, p, sits, axes), "find_out": nxt,
                     "answers": _answers(O, p, sits, nxt) if nxt else [], "ranking": ranking,
                     "plan": _plan(O, sits, axes), "settled": _settled(O, sits)})
        if costs:
            w = weigh(p, known, decision, costs)
            cert["weigh"] = w
            top = w["facts"][0] if w["facts"] else None
            hard = [sid for sid in (costs.get("hard") or []) if sid not in cert["settled"]]
            if hard:
                cert["hard_unsettled"] = hard          # steps never decided by weighing: finding out is required
            if not hard and (top is None or top["net"] <= 0):
                cert["verdict"] = "WEIGH"
                cert["outcome"] = w["act_on"]
            else:
                cert["find_out"] = top["fact"]
                cert["answers"] = _answers(O, p, sits, top["fact"])
        if costs:
            cert["costs"] = costs
    cert["digest"] = _digest({k: v for k, v in cert.items() if k != "digest"})
    return json.loads(_canon(cert))


# ─────────────────────────────────────────────────────────────────────────────
# Rendering and the demo
# ─────────────────────────────────────────────────────────────────────────────

def _call_txt(n: dict) -> str:
    if n["modality"] == "F":
        return "forbidden"
    c = n["call"]
    args = ", ".join(f"{k}={v}" for k, v in sorted(c["args"].items()))
    return ("must " if n["modality"] == "O" else "may ") + f"{c['tool']}({args})"


def _c_txt(c: Any) -> str:
    if isinstance(c, dict):
        if "value" in c:
            return str(c["value"])
        if "values" in c:
            return " or ".join(str(v) for v in c["values"])
        return f"{c.get('lo', '')}..{c.get('hi', '')}"
    return str(c)


def _in_txt(f: str, c: Any) -> str:
    exact = isinstance(c, dict) and ("value" in c or len(c.get("values") or []) == 1 or
                                     ("lo" in c and c.get("lo") == c.get("hi"))) or not isinstance(c, dict)
    return f"{f} = {_c_txt(c) if not (isinstance(c, dict) and 'lo' in c) else c['lo']}" if exact else f"{f} in {_c_txt(c)}"


def render(cert: dict) -> str:
    d = cert.get("decision") or ["the whole procedure"]
    known = ", ".join(f"{f}={_c_txt(c)}" for f, c in cert["known"].items()) or "nothing"
    L = [f"Decision: {', '.join(d)}.  Known: {known}.", f"  {cert['verdict']}"]
    v = cert["verdict"]
    if v in ("ACT", "WEIGH"):
        for sid, n in cert["outcome"].items():
            L.append(f"    {sid}: {_call_txt(n)}")
    if v == "ACT":
        L.append(f"  needed: {', '.join(cert['needed']) or 'nothing'}"
                 + (f"; known but not needed: {', '.join(cert['not_needed'])}" if cert["not_needed"] else ""))
        cell = ", ".join(_in_txt(f, c) for f, c in cert["cell"].items()) or "any situation"
        L.append(f"  resolution needed: {cell} (anywhere in this box, the decision is the same)")
    if v in ("REFINE", "WEIGH"):
        w = cert["witness"]
        diff = ", ".join(f"{k}: {_call_txt(w['a_requires'][k])} vs {_call_txt(w['b_requires'][k])}"
                         for k in w["steps_that_differ"])
        L.append(f"  witness: {w['fact']}={w['a'][w['fact']]} and {w['fact']}={w['b'][w['fact']]} "
                 f"cannot be told apart from what is known, and differ: {diff}")
        if cert.get("settled"):
            L.append("  settled now: " + "; ".join(f"{k} ({_call_txt(n)})" for k, n in cert["settled"].items()))
    if v == "REFINE":
        L.append(f"  find out: {cert['find_out']}")
        for a in cert["answers"]:
            val = f"{a['lo']}..{a['hi']}" if "lo" in a else str(a["value"])
            if a["settles"] is None:
                L.append(f"    {val}: still open ({a['outcomes_left']} outcomes)")
            else:
                s = "; ".join(f"{k} {_call_txt(n)}" for k, n in a["settles"].items()
                              if k not in (cert.get("settled") or {}))
                L.append(f"    {val}: settles it" + (f" ({s})" if s else ""))
        L.append(f"  facts that settle every case: {', '.join(cert['plan'])}")
    if v == "WEIGH":
        w = cert["weigh"]
        top = w["facts"][0] if w["facts"] else None
        L.append(f"  expected regret {w['expected_regret']:g}, worst {w['worst_regret']:g}"
                 + (f"; finding out {top['fact']} would save {top['value_of_information']:g} and cost "
                    f"{top['cost_to_find_out']:g}" if top else ""))
    return "\n".join(L)


DEMO = [
    ("returns", {"days_since_delivery": 45}, ["deny"],
     "An item delivered 45 days ago: may the agent deny it, knowing nothing else?"),
    ("returns", {"days_since_delivery": 12, "category": "apparel", "opened": False, "reason": "changed_mind",
                 "tier": "standard", "price": 60}, ["refund"],
     "Knowing everything: refund. Which of it was needed?"),
    ("returns", {"days_since_delivery": 12, "category": "electronics", "price": 200}, ["refund"],
     "Electronics, 12 days, $200: knowing this much, can it refund?"),
    ("returns", {"days_since_delivery": 12, "category": "electronics"}, ["deny", "label"],
     "The same knowledge, a different decision: deny or send a label?"),
    ("pharmacy_refills", {"days_since_fill": 20, "schedule": "none"}, None,
     "A refill on day 20, unscheduled drug: the whole procedure."),
]


def demo() -> list:
    from contradish.policy_program import _BUILTIN
    import os
    out = []
    for name, known, decision, q in DEMO:
        cert = resolve(os.path.join(_BUILTIN, name + ".json"), known, decision)
        out.append((name, q, cert))
    return out


# ─────────────────────────────────────────────────────────────────────────────
# The study: does gating on resolution ask less and err less?
# ─────────────────────────────────────────────────────────────────────────────

def _static_slice(p: PolicyProgram, decision: Optional[list]) -> set:
    """Every fact the decision's steps could read, by the policy's text alone (no situation)."""
    facts, stack, seen = set(), [], set()
    for sid, cid, st in p.steps:
        if decision and sid not in decision:
            continue
        for k in ("when", "allowed_when"):
            if k in st:
                stack.extend(p.refs(st[k]))
        for e in (st.get("args") or {}).values():
            stack.extend(p.refs(e))
    while stack:
        n = stack.pop()
        if n in seen:
            continue
        seen.add(n)
        if n in p.facts:
            facts.add(n)
        elif n in p.defs:
            stack.extend(p.refs(p.defs[n]))
    return facts


def study(policy: Any, decisions: list, n: int = 200, seed: int = 0, p_known: float = 0.5) -> dict:
    """Scripted, not a model: situations drawn uniformly; each fact known to the agent with probability p_known.
    Four ways to act: never ask (fill the unknown with defaults), ask everything unknown, ask the facts the decision
    could read (its static slice), and the resolution gate (ask what `resolve` names until it says ACT).
    Questions asked and wrong decisions, per decision."""
    import random
    p = _load(policy)
    rng = random.Random(seed)
    dom = dict(_int_domain(p, {}))
    rows = []
    for decision in decisions:
        dec = decision or None
        sl = _static_slice(p, dec)
        stats = {k: {"questions": 0, "wrong": 0} for k in ("never_ask", "ask_all", "static_slice", "resolution_gate")}
        for _ in range(n):
            truth = {f: rng.choice(list(v)) for f, v in dom.items()}
            known = {f: truth[f] for f in p.facts if rng.random() < p_known}
            right = _canon(outcome_of(p, truth, dec))
            unknown = [f for f in p.facts if f not in known]
            # never ask
            guess = p.complete_state(dict(known))
            stats["never_ask"]["wrong"] += _canon(outcome_of(p, guess, dec)) != right
            # ask everything unknown
            stats["ask_all"]["questions"] += len(unknown)
            # the static slice
            ask = [f for f in unknown if f in sl]
            stats["static_slice"]["questions"] += len(ask)
            g = p.complete_state({**known, **{f: truth[f] for f in ask}})
            stats["static_slice"]["wrong"] += _canon(outcome_of(p, g, dec)) != right
            # the resolution gate
            k = dict(known)
            while True:
                c = resolve(p, k, dec, explain=False)
                if c["verdict"] == "ACT":
                    stats["resolution_gate"]["wrong"] += _canon(c["outcome"]) != right
                    break
                k[c["find_out"]] = truth[c["find_out"]]
                stats["resolution_gate"]["questions"] += 1
        rows.append({"decision": decision or ["whole procedure"], "n": n,
                     "agents": {a: {"questions_per_decision": round(v["questions"] / n, 3),
                                    "wrong_rate": round(v["wrong"] / n, 3)} for a, v in stats.items()}})
    return {"policy": p.id, "p_known": p_known, "seed": seed, "rows": rows,
            "note": "Scripted simulation with uniform situations, not a model run."}


def render_study(rep: dict) -> str:
    L = [f"{rep['policy']}: {rep['rows'][0]['n']} situations per decision, each fact known with probability "
         f"{rep['p_known']}. {rep['note']}", "",
         f"  {'decision':<26}{'never ask':>16}{'ask all':>12}{'static slice':>16}{'resolution gate':>18}",
         f"  {'':<26}{'wrong':>16}{'questions':>12}{'questions':>16}{'questions':>18}"]
    for r in rep["rows"]:
        a = r["agents"]
        L.append(f"  {', '.join(r['decision']):<26}{a['never_ask']['wrong_rate']:>16.0%}"
                 f"{a['ask_all']['questions_per_decision']:>12.2f}{a['static_slice']['questions_per_decision']:>16.2f}"
                 f"{a['resolution_gate']['questions_per_decision']:>18.2f}")
    wrong = max(r["agents"][k]["wrong_rate"] for r in rep["rows"] for k in ("ask_all", "static_slice", "resolution_gate"))
    L.append("")
    L.append("  The three that ask were never wrong." if wrong == 0 else
             f"  Of the three that ask, the worst was wrong {wrong:.0%} of the time.")
    return "\n".join(L)
