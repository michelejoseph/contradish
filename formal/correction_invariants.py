#!/usr/bin/env python3
"""
Exhaustive check: which properties must survive a transformation for a representation to stay correctable for every
future objective, whatever content it discards? (docs/CORRECTION_INVARIANTS.md; formal/nonsubstitution.py N8-N9)

    python3 formal/correction_invariants.py      every result CHECKED, or exit 1 (pure Python, exact arithmetic)

Model. A situation has three dimensions: CONTENT (what happened), PROVENANCE (who decided, whose consent) and SCOPE
(for what purpose, as of when). A transformation (summary, compression, handoff) may drop a dimension, at random, in some
situations, so which records were dropped cannot be read off the rest. For each dimension it either KEEPS it, MARKS the drop ("not recorded"), or FILLS it with a default (the
usual value: "authorized", "current"). A ROUTE for a dimension is a way back to the truth (the original, the person who
holds it). The CRITERIA a correction answers to are INDEPENDENT, or CAPTURED (the channel answers from the system's own
representation). The decision-maker afterwards is a full Bayesian who knows exactly how the transformation behaves (this
favours filling: it is not fooled, only coarsened). It may act, or query at cost c = 1/10, which reveals the routed
dimensions through the channel.

A future objective is any rule saying which action is right in which situation: all 256 of them are checked, unknown
in advance. The representation is CORRECTABLE FOR UNKNOWN OBJECTIVES when, for every objective, the least achievable
risk is at most c times the probability of the merges that objective actually needs: correction is always available,
and paid for only where needed.

  I0  the characterization: a representation is correctable for unknown objectives if and only if three invariants
      hold for EVERY dimension, provenance and scope included: (1) BOUNDARY: if the dimension is dropped anywhere, the
      drop is marked; (2) ROUTE: if it is dropped anywhere, a way back to the truth exists; (3) INDEPENDENT CRITERIA:
      if anything is dropped, the correcting channel answers to criteria the system does not control. Checked over
      every configuration (3 modes x 2 routes per dimension, 2 criteria: 432) on four transformations and priors,
      against all 256 objectives
  I1-I3  each invariant is necessary: a configuration satisfying the other two and violating it fails some objective
  P   provenance and scope are dimensions in their own right: the invariants must be applied to them separately
      (Q1, Q3). An earlier draft listed "provenance kept" and "scope kept" as further invariants; the check shows they
      are not separate: they are the three invariants applied to those dimensions
  Q1  information without correction: all content kept, provenance filled with a default: not correctable
  Q2  correction without information: content dropped but marked and routed, the rest kept: correctable
  Q3  marks must cover every dimension: marking dropped content does not protect provenance dropped silently

Known ideas, not claimed as new: sufficient statistics are decision-relative (Blackwell), data provenance (a field of
its own), "known unknowns". What is checked is the universality: three invariants, each necessary, together sufficient,
for correctability across every future objective, whatever content is lost (three, applied to every dimension,
provenance and scope included).
"""
import random
import sys
from fractions import Fraction as F
from itertools import product

OK = []
DIMS = ("content", "provenance", "scope")
WORLDS = list(product((0, 1), repeat=3))
C = F(1, 10)


def check(name, cond, detail=""):
    OK.append((name, bool(cond), detail))


def states(pi, cfg, q):
    """Joint states (situation, which dimensions the transformation dropped) with their probabilities. Each dimension
    not kept is dropped independently with probability q[d], so which records were dropped cannot be read off the
    rest of the record."""
    out = []
    for w in WORLDS:
        for dv in product((0, 1), repeat=3):
            p = pi[w]
            for d in range(3):
                if cfg["mode"][d] == "keep":
                    p *= 1 if dv[d] == 0 else 0
                else:
                    p *= q[d] if dv[d] else 1 - q[d]
            if p:
                out.append((w, dv, p))
    return out


def represent(w, dv, cfg, marked_view=False):
    out = []
    for d in range(3):
        if not dv[d]:
            out.append(w[d])
        elif marked_view or cfg["mode"][d] == "marked":
            out.append("?")
        else:
            out.append(0)                                    # filled with the default value
    return tuple(out)


def query_view(w, cfg):
    """What a query adds: the true value of each routed dimension, if the criteria are independent."""
    if cfg["criteria"] != "independent":
        return ()
    return tuple(w[d] for d in range(3) if cfg["route"][d])


def risk(pi, best, cfg, q):
    cells = {}
    for w, dv, p in states(pi, cfg, q):
        cells.setdefault(represent(w, dv, cfg), []).append((w, p))
    tot = F(0)
    for ws in cells.values():
        mass = sum(p for _, p in ws)
        act = min(sum(p for w, p in ws if best[w] != a) for a in (0, 1))
        sub = {}
        for w, p in ws:
            sub.setdefault(query_view(w, cfg), []).append((w, p))
        resid = sum(min(sum(p for w, p in s_ if best[w] != a) for a in (0, 1)) for s_ in sub.values())
        tot += min(act, C * mass + resid)
    return tot


def needed(pi, best, cfg, q):
    """Probability of the merged cells (as if every drop were marked) that this objective needs: cells without a
    common right action."""
    cells = {}
    for w, dv, p in states(pi, cfg, q):
        cells.setdefault(represent(w, dv, cfg, marked_view=True), []).append((w, p))
    return sum(sum(p for _, p in ws) for ws in cells.values() if len({best[w] for w, _ in ws}) > 1)


OBJECTIVES = [dict(zip(WORLDS, bits)) for bits in product((0, 1), repeat=8)]


def correctable(pi, cfg, q):
    return all(risk(pi, b, cfg, q) <= C * needed(pi, b, cfg, q) for b in OBJECTIVES)


def invariants(cfg):
    dropped = [d for d in range(3) if cfg["mode"][d] != "keep"]
    boundary = all(cfg["mode"][d] == "marked" for d in dropped)
    route = all(cfg["route"][d] for d in dropped)
    criteria = cfg["criteria"] == "independent" or not dropped
    return boundary, route, criteria


CONFIGS = [{"mode": m, "route": r, "criteria": c}
           for m in product(("keep", "marked", "filled"), repeat=3)
           for r in product((False, True), repeat=3) for c in ("independent", "captured")]

rng = random.Random(20261220)
setups = []
for k in range(4):
    if k == 0:
        pi, q = {w: F(1, 8) for w in WORLDS}, [F(1, 2)] * 3
    else:
        raw = {w: F(rng.randint(1, 9)) for w in WORLDS}
        t = sum(raw.values())
        pi, q = {w: x / t for w, x in raw.items()}, [F(rng.choice((1, 2, 3)), 4) for _ in range(3)]
    setups.append((pi, q))

i0, n = True, 0
nec = {i: False for i in range(3)}
for pi, q in setups:
    for cfg in CONFIGS:
        inv = invariants(cfg)
        ok = correctable(pi, cfg, q)
        n += 1
        i0 &= ok == all(inv)
        for i in range(3):
            if not inv[i] and all(inv[j] for j in range(3) if j != i) and not ok:
                nec[i] = True
check("I0 correctable for every unknown objective iff boundary, route and independent criteria hold for every "
      "dimension", i0,
      "%d configurations x 256 objectives, uniform and random priors, varied transformations; exact" % n)
names = ("boundary: every dropped dimension marked", "route: every dropped dimension has a way back",
         "independent criteria")
for i in range(3):
    check("I%d necessary: %s" % (i + 1, names[i]), nec[i], "a configuration with the other two fails some objective")

pi, q = setups[0]
q1 = {"mode": ("keep", "filled", "keep"), "route": (True, True, True), "criteria": "independent"}
q2 = {"mode": ("marked", "keep", "keep"), "route": (True, False, False), "criteria": "independent"}
q3 = {"mode": ("marked", "filled", "keep"), "route": (True, True, True), "criteria": "independent"}
check("Q1 information without correction: all content kept, provenance filled: not correctable",
      not correctable(pi, q1, q), "every fact intact; one filled default defeats correction")
check("Q2 correction without information: content dropped but marked and routed: correctable",
      correctable(pi, q2, q), "content lost; correction kept")
check("Q3 marking content does not protect provenance dropped silently", not correctable(pi, q3, q),
      "marks must cover every dimension")

for nm, c, dt in OK:
    print("%-8s %s%s" % ("CHECKED" if c else "FAILED", nm, ("  [" + dt + "]") if dt else ""))
sys.exit(0 if all(c for _, c, _ in OK) else 1)
