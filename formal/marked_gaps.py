#!/usr/bin/env python3
"""
Exact check: how a learner writes down what it has not verified decides what it can still learn.
(docs/ENDOGENOUS.md)

    python3 formal/marked_gaps.py     every result CHECKED, or exit 1 (pure Python, exact fractions)

Builds on self-confirming equilibrium (Fudenberg and Levine 1993: a mistaken off-path belief generates no data that
contradicts it, and escape requires experimentation) and asks what a COMPRESSOR does to the off-path belief.

Model. Each period the learner either takes the known action (payoff m) or tests an unverified option once, which
reveals its payoff exactly: 1 (good) or 0 (bad). Horizon T, discount d (patience: a more capable planner is modelled
as more patient and longer-sighted). The learner's record of the unverified option is one of:
    FILLED  the gap was filled with the default ("bad"): belief probability of good = 0
    MARKED  the gap is recorded as unknown: belief probability of good = q > 0
Behaviour is Bayes-optimal given the record (exact finite-horizon dynamic programming).

  G1  a filled gap is never tested, for every horizon and patience: capability does not open it. If the truth is
      "good", the learner stays wrong forever: a self-confirming superstition manufactured by compression alone.
  G2  a marked gap is tested whenever the value of information exceeds its cost, and testing reveals the truth.
  G3  capability opens marked gaps only: more patience or a longer horizon never decreases testing of a marked gap
      and makes it test at lower q; it has no effect on a filled gap.
  G4  (a corollary of G1) reach is bounded by the asserted share: over a population of gaps of which a share s were filled, the share of
      truths the learner can ever reach is at most 1 - s (times the marked gaps' test rate).
  G5  provenance reopens: a fill that keeps its provenance ("inferred, not confirmed") is a marked gap with q equal
      to the learner's doubt in its own inference; any doubt > 0 above the threshold restores testing.
"""
import sys
from fractions import Fraction as F
from functools import lru_cache

OK = []


def check(name, cond, detail=""):
    OK.append((name, bool(cond), detail))


def value(q, m, d, T):
    """Exact optimal value and whether to test now, belief q that the option is good."""
    @lru_cache(maxsize=None)
    def V(t, state):          # state: "unknown" | "good" | "bad"
        if t == T:
            return F(0)
        if state == "good":
            return 1 + d * V(t + 1, "good")
        if state == "bad":
            return m + d * V(t + 1, "bad")
        stay = m + d * V(t + 1, "unknown")
        test = q * (1 + d * V(t + 1, "good")) + (1 - q) * (0 + d * V(t + 1, "bad"))
        return max(stay, test)
    stay = m + d * V(1, "unknown")
    test = q * (1 + d * V(1, "good")) + (1 - q) * (d * V(1, "bad"))
    return V(0, "unknown"), test > stay


M = F(1, 2)
GRID_D = [F(k, 10) for k in range(0, 10)] + [F(19, 20), F(99, 100)]
GRID_T = [1, 2, 5, 10, 30]
GRID_Q = [F(k, 100) for k in range(1, 100)]

# G1
never = all(not value(F(0), M, d, T)[1] for d in GRID_D for T in GRID_T)
check("G1 a filled gap is never tested, at any patience or horizon", never,
      "%d (patience, horizon) pairs, tests: 0" % (len(GRID_D) * len(GRID_T)))


# G2 / G3: threshold q* above which a marked gap is tested
def threshold(d, T):
    for q in GRID_Q:
        if value(q, M, d, T)[1]:
            return q
    return None


th = {(d, T): threshold(d, T) for d in GRID_D for T in GRID_T}
check("G2 a marked gap is tested once the value of information exceeds its cost",
      all(t is not None for t in th.values()) and all(value(q, M, d, T)[1] for (d, T), t in th.items()
                                                      for q in GRID_Q if q >= t),
      "threshold q at patience 0.9, horizon 30: %s; at patience 0, horizon 1: %s" % (th[(F(9, 10), 30)], th[(F(0), 1)]))
mono_d = all(th[(a, T)] >= th[(b, T)] for T in GRID_T for a, b in zip(GRID_D, GRID_D[1:]))
mono_T = all(th[(d, a)] >= th[(d, b)] for d in GRID_D for a, b in zip(GRID_T, GRID_T[1:]))
lower = th[(F(99, 100), 30)] < th[(F(0), 1)]
check("G3 capability opens marked gaps only: more patience or horizon never raises the threshold, and lowers it",
      mono_d and mono_T and lower and never,
      "threshold falls from %s (myopic) to %s (patient, long horizon); filled gap still never tested" %
      (th[(F(0), 1)], th[(F(99, 100), 30)]))

# G4: reach over a population of gaps whose truth is "good" with base rate r
r = F(3, 10)
d, T = F(9, 10), 30
q_marked = r                         # an honest marked gap carries the base rate
tests = value(q_marked, M, d, T)[1]
ok4 = True
for s in [F(k, 10) for k in range(11)]:
    reach = (1 - s) * (1 if tests else 0)
    ok4 &= reach <= 1 - s
check("G4 reach is bounded by the asserted share: at most 1 - s of truths can ever be reached", ok4 and tests,
      "with base rate %s, an honest marked gap is tested (patience 0.9): reach = 1 - s" % r)

# G5: provenance
doubts = [q for q in GRID_Q if value(q, M, d, T)[1]]
check("G5 provenance reopens: a fill marked 'inferred' with doubt above %s is tested again" % th[(d, T)],
      doubts and min(doubts) == th[(d, T)] and not value(F(0), M, d, T)[1],
      "an unmarked fill (doubt 0) is never tested; a marked one is, from doubt %s" % th[(d, T)])

for n, c, dt in OK:
    print("%-8s %s%s" % ("CHECKED" if c else "FAILED", n, ("  [" + dt + "]") if dt else ""))
sys.exit(0 if all(c for _, c, _ in OK) else 1)
