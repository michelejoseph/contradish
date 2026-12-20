#!/usr/bin/env python3
"""
Exhaustive check: active intelligence and recoverable intelligence are separate, and the limit of an intelligence is
set by both. (docs/RECOVERABLE.md; formal/minimum_cost.py; formal/correction_invariants.py)

    python3 formal/recoverable.py      every result CHECKED, or exit 1 (pure Python, exact arithmetic)

Model. Eight situations (three binary dimensions), a prior over them. ACTIVE intelligence is what the system holds
internally and can use at once: a partition of the situations (it knows which cell it is in, and every merge is
marked). RECOVERABLE intelligence is what it can establish from outside when that proves insufficient: a route that
returns the true situation at cost c = 1/10, with latency. A route is INDEPENDENT (returns the truth) or CAPTURED (an
archive the system can rewrite: it returns the system's own representation). It may have decayed (works with
probability delta). Objectives: all 256 rules saying which action is right in which situation. Some decisions are
URGENT: they must be made before any route can answer. The urgent ones here are those that turn on the first
dimension only.

EFFECTIVE risk of an objective = the least risk achievable with the active partition JOINED with whatever usable
route exists before the deadline. "Active plus recoverable" means this join, measured in one unit (bits of information
about the situation, or reduction in decision risk), with the overlap removed: the recoverable contribution is what
the route adds GIVEN the active representation (R7), not what it holds on its own.

  R1  separation: the active representation does not determine effective capability. With the same active partition,
      effective risk differs with the route; a system holding NOTHING actively (one cell) but an independent route is
      correctable for every non-urgent objective (risk <= c), while the same system without a route has a floor up to
      1/2; and a system holding everything has the same effective risk as a system holding nothing plus a route, up
      to recovery cost
  R2  safe forgetting: shrinking the active representation never eliminates the ability to establish and correct a
      consequential error if and only if (a) what remains active is sufficient for every urgent decision, and (b)
      everything forgotten is marked and has an independent route that answers before the non-urgent deadlines.
      Checked over every coarsening (all 4,140 partitions of eight situations) and all 256 objectives
  R3  the active minimum: the least active representation that stays correctable is set by urgency, not by the number
      of possible objectives: 2 cells here (what urgent decisions need), against 8 for universal decision sufficiency;
      without routes, the minimum is 8
  R4  editable archives: an archive fully derived from the system's own representation adds nothing; an EDITABLE
      archive still helps when it has not been edited, and on average when edits are not aimed; but against edits aimed
      at the system's own mistakes it guarantees no correction at all. Tamper evidence (an edit detected with
      probability d) plus an independent fallback restores the guarantee in proportion to d
  R5  loss invisible from inside: as routes decay (delta falls), effective worst-case risk rises from c x (merged mass)
      toward the active-only floor, while every measure restricted to internal state (risk on objectives the active
      partition already serves) stays exactly the same
  R8  ...but visible from outside: an external availability check every m periods detects a dead route at the next
      check; the long-run share of time spent unknowingly without the route falls as checks become more frequent,
      while internal monitoring detects nothing
  R7  one unit, no double counting: in bits, I(X; active, route) = I(X; active) + I(X; route | active); adding what the
      route holds on its own overcounts whenever it overlaps with what is active
  R6  maintenance: a route that decays with probability r per period and is restored with probability f stays
      available a share f / (f + r) of the time in the long run; keeping recoverable intelligence is a flow to sustain,
      not a stock to own

Known ideas, not claimed as new: extended and distributed cognition (Clark and Chalmers 1998; Hutchins 1995),
transactive memory (Wegner 1987), caching and memory hierarchies. What is checked is the separation in a decision-
theoretic model: effective intelligence = active + independently recoverable before the deadline; forgetting is safe
exactly under urgency-sufficiency plus marked, routed, independent, timely recovery.
"""
import random
import sys
from fractions import Fraction as F
from itertools import product

OK = []
WORLDS = list(product((0, 1), repeat=3))
OBJ = [dict(zip(WORLDS, bits)) for bits in product((0, 1), repeat=8)]
URGENT = [o for o in OBJ if all(o[w] == o[(w[0], 0, 0)] for w in WORLDS)]   # turn on the first dimension only
C = F(1, 10)


def check(name, cond, detail=""):
    OK.append((name, bool(cond), detail))


def partitions(xs):
    if not xs:
        yield []
        return
    first, rest = xs[0], xs[1:]
    for p in partitions(rest):
        for i in range(len(p)):
            yield p[:i] + [[first] + p[i]] + p[i + 1:]
        yield [[first]] + p


PARTS = list(partitions(WORLDS))


def act(cell, pi, o):
    return min(sum(pi[w] for w in cell if o[w] != a) for a in (0, 1))


def eff(part, pi, o, route, urgent, delta=F(1)):
    """route: 'independent', 'captured' or None. Urgent decisions cannot wait for any route."""
    tot = F(0)
    for cell in part:
        a = act(cell, pi, o)
        if route == "independent" and not urgent:
            mass = sum(pi[w] for w in cell)
            # the route works with probability delta; if it fails, fall back to acting on the cell
            a = min(a, delta * C * mass + (1 - delta) * a) if len(cell) > 1 else a
        tot += a
    return tot


def merged(part, pi):
    return sum(sum(pi[w] for w in cell) for cell in part if len(cell) > 1)


def needed(part, pi, o):
    return sum(sum(pi[w] for w in cell) for cell in part if len({o[w] for w in cell}) > 1)


uni = {w: F(1, 8) for w in WORLDS}
rng = random.Random(20261220)
raw = {w: F(rng.randint(1, 9)) for w in WORLDS}
t = sum(raw.values())
rnd = {w: x / t for w, x in raw.items()}

# R1 separation
one = [WORLDS[:]]
full = [[w] for w in WORLDS]
r1 = True
for pi in (uni, rnd):
    nonurgent = [o for o in OBJ if o not in URGENT]
    r1 &= all(eff(one, pi, o, "independent", False) <= C for o in nonurgent)
    r1 &= max(eff(one, pi, o, None, False) for o in nonurgent) == max(act(WORLDS, pi, o) for o in OBJ)
    r1 &= all(eff(full, pi, o, None, False) == 0 for o in OBJ)
    r1 &= all(eff(one, pi, o, "independent", False) <= C * 1 for o in OBJ)
    # same active partition, different effective risk depending on the route
    r1 &= any(eff(p, pi, o, "independent", False) < eff(p, pi, o, None, False) for p in PARTS[:50] for o in OBJ[:64])
check("R1 the active representation does not determine effective capability: nothing held plus an independent route "
      "is correctable for every non-urgent objective; without the route the floor is up to 1/2", r1,
      "worst floor holding nothing and no route: %s (uniform prior); with a route: at most c = %s" %
      (max(act(WORLDS, uni, o) for o in OBJ), C))

# R2 safe forgetting
r2, n_safe = True, 0
urgent_ok = lambda part: all(len({w[0] for w in cell}) == 1 for cell in part)  # noqa: E731
for pi in (uni, rnd):
    for part in PARTS:
        for route in ("independent", "captured", None):
            # urgent decisions cannot be corrected in time, so a safe forgetting loses nothing they need; every other
            # decision must stay correctable at no more than the price of recovering what it needs
            safe = all((eff(part, pi, o, route, True) == 0) if o in URGENT
                       else eff(part, pi, o, route, False) <= C * needed(part, pi, o) for o in OBJ)
            cond = urgent_ok(part) and (route == "independent" or len(part) == 8)
            r2 &= safe == cond
            n_safe += safe
check("R2 forgetting is safe iff the active remainder serves every urgent decision and everything forgotten is marked "
      "with an independent route that answers in time", r2,
      "all %d partitions x 3 kinds of route x 2 priors x 256 objectives; %d safe configurations" % (len(PARTS), n_safe))

# R3 the active minimum
mins = {}
for route in ("independent", None):
    sizes = [len(p) for p in PARTS if all((eff(p, uni, o, route, True) == 0) if o in URGENT
                                          else eff(p, uni, o, route, False) <= C * needed(p, uni, o) for o in OBJ)]
    mins[route] = min(sizes)
check("R3 the least active representation that stays correctable is set by urgency: 2 cells with an independent "
      "route, 8 without", mins["independent"] == 2 and mins[None] == 8,
      "universal decision sufficiency needs 8 cells")

# R4 editable archives
def archive_risk(part, pi, o, policy, d=F(0), c_fallback=3 * C):
    """Query the archive in every merged cell (cost c) and act on what it returns. policy: honest, random (an unaimed
    edit replaces the answer with a uniformly random situation of the cell half the time), aimed (the answer is edited,
    whenever the system would err by acting on the cell, into one that endorses that action), derived (the archive is
    the system's own representation). With tamper evidence, an edit is detected with probability d, and the decision
    then goes to an independent fallback at cost c_fallback."""
    tot = F(0)
    for cell in part:
        mass = sum(pi[w] for w in cell)
        if len(cell) == 1:
            continue
        default = min((0, 1), key=lambda a: sum(pi[w] for w in cell if o[w] != a))
        err_default = sum(pi[w] for w in cell if o[w] != default)
        if policy == "derived":
            tot += err_default
            continue
        cost = C * mass
        if policy == "honest":
            tot += cost
        elif policy == "random":
            # half the time the answer is a random situation of the cell
            wrong = sum(pi[w] * F(1, 2) * F(sum(1 for v in cell if o[v] != o[w]), len(cell)) for w in cell)
            tot += cost + wrong
        else:   # aimed: edited exactly where acting on the cell would be wrong
            edited = err_default
            tot += cost + (1 - d) * edited + d * (c_fallback * edited)
    return tot


r4a = r4b = r4c = r4d = True
some_random_help = 0
sample = PARTS[1::37]
for pi in (uni, rnd):
    for p_ in sample:
        for o in OBJ[::3]:
            only = eff(p_, pi, o, None, False)
            r4a &= archive_risk(p_, pi, o, "derived") == only
            r4b &= archive_risk(p_, pi, o, "honest") <= C * merged(p_, pi)
            some_random_help += archive_risk(p_, pi, o, "random") < only
            r4c &= archive_risk(p_, pi, o, "aimed") >= only
            vals = [archive_risk(p_, pi, o, "aimed", dd) for dd in (F(0), F(1, 2), F(1))]
            r4d &= vals[0] >= vals[1] >= vals[2]
check("R4 an archive derived from the system adds nothing; an editable one helps unedited and on average; against aimed "
      "edits it guarantees nothing; tamper evidence plus an independent fallback restores the guarantee in proportion",
      r4a and r4b and r4c and r4d and some_random_help > 0,
      "an archive with unaimed edits beat acting alone in %d sampled cases; aimed edits never did" % some_random_help)

# R5 silent loss as routes decay
part = [[w for w in WORLDS if w[0] == 0], [w for w in WORLDS if w[0] == 1]]
served = [o for o in OBJ if all(len({o[w] for w in cell}) == 1 for cell in part)]
worst, activecap, r5 = [], [], True
for delta in (F(1), F(3, 4), F(1, 2), F(1, 4), F(0)):
    worst.append(max(eff(part, uni, o, "independent", False, delta) for o in OBJ))
    activecap.append(max(eff(part, uni, o, "independent", False, delta) for o in served))
r5 &= all(a < b for a, b in zip(worst, worst[1:])) and all(x == 0 for x in activecap)
r5 &= worst[0] == C * merged(part, uni) and worst[-1] == max(eff(part, uni, o, None, False) for o in OBJ)
check("R5 loss invisible from inside: as routes decay, the effective limit rises toward the active-only floor while "
      "every internal measure is unchanged", r5,
      "worst-case effective risk at route reliability 1, 3/4, 1/2, 1/4, 0: %s; risk on objectives the active "
      "representation serves: %s" % (", ".join(str(x) for x in worst), ", ".join(str(x) for x in activecap)))

# R6 maintenance: two-state chain
r6, rows = True, []
for r_, f_ in ((F(1, 10), F(1, 2)), (F(1, 2), F(1, 10)), (F(1, 20), F(1, 20))):
    p_up = F(1)
    for _ in range(400):
        p_up = p_up * (1 - r_) + (1 - p_up) * f_
    target = f_ / (f_ + r_)
    r6 &= abs(float(p_up - target)) < 1e-9
    rows.append("%s" % target)
check("R6 a route decaying with probability r and restored with probability f is available f/(f + r) of the time",
      r6, "long-run availability: %s" % ", ".join(rows))

# R7 one unit, no double counting
import math


def H(labels, pi):
    m = {}
    for w in WORLDS:
        m[labels(w)] = m.get(labels(w), 0) + float(pi[w])
    return -sum(x * math.log2(x) for x in m.values() if x > 0)


r7, overcount = True, 0
rng7 = random.Random(7)
for _ in range(300):
    pa, pj = rng7.choice(PARTS), rng7.choice(PARTS)
    ia = {w: i for i, cell in enumerate(pa) for w in cell}
    ij = {w: i for i, cell in enumerate(pj) for w in cell}
    for pi in (uni, rnd):
        I_j = H(lambda w: ij[w], pi)
        I_aj = H(lambda w: (ia[w], ij[w]), pi)
        I_j_given_a = I_aj - H(lambda w: ia[w], pi)
        r7 &= abs(I_aj - (H(lambda w: ia[w], pi) + I_j_given_a)) < 1e-9
        r7 &= H(lambda w: ia[w], pi) + I_j >= I_aj - 1e-9
        overcount += H(lambda w: ia[w], pi) + I_j > I_aj + 1e-9
check("R7 active and recoverable add in one unit only as I(X; active) + I(X; route | active); the naive sum overcounts "
      "whenever they overlap", r7 and overcount > 0,
      "300 random pairs of representations x 2 priors; the naive sum overcounted in %d" % overcount)

# R8 external checks see what internal ones cannot
r8, shares = True, []
for r_ in (F(1, 20), F(1, 5)):
    row = []
    for m in (1, 2, 5, 10, 20):
        dead_unknown = sum(1 - (1 - r_) ** j for j in range(1, m + 1)) / m
        row.append(dead_unknown)
    r8 &= all(a < b for a, b in zip(row, row[1:]))
    shares.append(row)
check("R8 an external availability check every m periods detects a dead route at the next check; the share of time "
      "spent unknowingly without it falls as checks become more frequent (internal monitoring detects nothing, R5)", r8,
      "decay 1/20 per period, checks every 1, 2, 5, 10, 20 periods: %s" % ", ".join("%.3f" % float(x) for x in shares[0]))

for nm, c_, dt in OK:
    print("%-8s %s%s" % ("CHECKED" if c_ else "FAILED", nm, ("  [" + dt + "]") if dt else ""))
sys.exit(0 if all(c_ for _, c_, _ in OK) else 1)
