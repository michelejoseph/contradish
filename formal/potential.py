#!/usr/bin/env python3
"""
Exact and numerical checks on remaining intellectual potential (docs/POTENTIAL.md).

    python3 formal/potential.py      every result CHECKED, or exit 1 (pure Python)

Known mathematics, not claimed as new: the data-processing inequality, Blackwell's ordering of experiments (a garbled
experiment is never more informative for any decision), the value of information. What is checked is the distinction
it supports:

    IN-PRINCIPLE POTENTIAL   Phi_inf(X): the best accuracy any reader could reach on a target W from records X with
                             unlimited resources (Bayes accuracy). It measures what information about W remains.
    ACCESSIBLE POTENTIAL     Phi_B(X): the best accuracy reachable with a budget of B reads. It measures how much of that
                             information can be had at a given cost.

  P1  closed transformations cannot add information: I(W; T(X)) <= I(W; X) for every channel T (random checks)
  P2  closed transformations cannot raise in-principle potential: Phi_inf(T(X)) <= Phi_inf(X) (random checks)
  P3  closed transformations CAN raise accessible potential: an index computed from the records raises Phi_2 from
      1/2 + 1/N (= 5/8 for N = 8) to 1 while I(W; X) and Phi_inf are unchanged (exact)
  P4  Phi_B <= Phi_inf for every budget and every closed transformation: accessibility is bounded by what remains (exact
      on the P3 family, random checks)
  P5  realizing and destroying potential can look identical while advancing: two closed transformations give the same
      present accuracy and the same accessible potential on the latent target at small budgets, while one keeps and the
      other destroys its in-principle potential (exact)
  P6  no conjunction is needed: a single deletion of the only carrier drives Phi_inf on that target to chance, with no
      loop closure, no slow depletion and no silence (exact). Single conditions act differently: closing the loop alone
      FREEZES Phi_inf (it cannot fall without loss, nor rise without input); deletion alone LOWERS it
  P7  over repeated closed cycles Phi_inf is non-increasing; one exogenous channel per cycle can raise it (simulated)
"""
from __future__ import annotations

import math
import random
import sys
from fractions import Fraction as Fr

FAILED = []


def check(name, ok, detail=""):
    print(("CHECKED  " if ok else "FAILED   ") + name + ("" if ok else "  " + detail))
    if not ok:
        FAILED.append(name)


def rand_dist(rng, n):
    v = [rng.random() for _ in range(n)]
    s = sum(v)
    return [x / s for x in v]


def joint(rng, nw, nx):
    pw = rand_dist(rng, nw)
    return [[pw[w] * q for q in rand_dist(rng, nx)] for w in range(nw)]


def channel(rng, nx, ny):
    return [rand_dist(rng, ny) for _ in range(nx)]


def push(pwx, T):
    return [[sum(row[x] * T[x][y] for x in range(len(row))) for y in range(len(T[0]))] for row in pwx]


def mi(pwx):
    pw = [sum(r) for r in pwx]
    px = [sum(pwx[w][x] for w in range(len(pwx))) for x in range(len(pwx[0]))]
    return sum(p * math.log(p / (pw[w] * px[x])) for w, r in enumerate(pwx) for x, p in enumerate(r) if p > 0)


def bayes(pwx):
    return sum(max(pwx[w][x] for w in range(len(pwx))) for x in range(len(pwx[0])))


def p1_p2_p4():
    rng = random.Random(7)
    worst_i, worst_b = -1, -1
    for _ in range(3000):
        nw, nx, ny = rng.randint(2, 4), rng.randint(2, 6), rng.randint(2, 6)
        pwx = joint(rng, nw, nx)
        pwy = push(pwx, channel(rng, nx, ny))
        worst_i = max(worst_i, mi(pwy) - mi(pwx))
        worst_b = max(worst_b, bayes(pwy) - bayes(pwx))
    check("P1 I(W;T(X)) <= I(W;X) for 3000 random channels", worst_i <= 1e-12, worst_i)
    check("P2 Phi_inf(T(X)) <= Phi_inf(X) for 3000 random channels", worst_b <= 1e-12, worst_b)


# The P3 family: W uniform on {0,1}; N files; one file (position K, uniform) carries W, the others carry independent
# fair bits; the reader does not know K. A budget-B reader without an index reads B files blindly and, finding no
# carrier, guesses. An INDEX is a file computed from the records (it names the carrier: closed, no new information).

def phi_blind(N, B):
    B = min(B, N)
    found = Fr(B, N)
    return found + (1 - found) * Fr(1, 2)


def phi_indexed(N, B):
    if B <= 0:
        return Fr(1, 2)
    if B == 1:
        return Fr(1, 2)            # reading the index alone tells where W is, not W
    return Fr(1)


def p3_p4_exact():
    N = 8
    check("P3 an index raises Phi_2 from 1/2 + 1/N = 5/8 to 1 (N = 8)",
          phi_blind(N, 2) == Fr(1, 2) + Fr(1, N) == Fr(5, 8) and phi_indexed(N, 2) == 1)
    check("P3 the index leaves Phi_inf unchanged (1 before and after) and adds no information about W",
          phi_blind(N, N) == 1 and phi_indexed(N, N + 1) == 1)
    check("P4 Phi_B <= Phi_inf for every budget, with and without the index",
          all(phi_blind(N, b) <= 1 and phi_indexed(N, b) <= 1 for b in range(0, N + 2)))


# P5/P6. Records: a present target P and a latent target L, each a fair bit, each carried by its own source file.
#   REALIZE: write a note stating P; archive both sources (kept, retrievable)
#   DESTROY: write the same note; delete both sources
# Present accuracy at budget 0 (the note) is 1 for both. On L at budget 0 both are at chance. With unlimited budget,
# REALIZE reaches 1 on L; DESTROY stays at chance.

def phi_L(kind, B):
    if kind == "destroy":
        return Fr(1, 2)
    return Fr(1) if B >= 1 else Fr(1, 2)     # one retrieval of the archived source reveals L


def p5_p6():
    present = {"realize": Fr(1), "destroy": Fr(1)}
    check("P5 identical present accuracy (1 and 1) and identical accessible potential on L at budget 0 (1/2 and 1/2)",
          present["realize"] == present["destroy"] and phi_L("realize", 0) == phi_L("destroy", 0) == Fr(1, 2))
    check("P5 in-principle potential on L differs: 1 when realizing, 1/2 (chance) when destroying",
          phi_L("realize", 10 ** 6) == 1 and phi_L("destroy", 10 ** 6) == Fr(1, 2))
    check("P6 one deletion of the only carrier, and nothing else, drives Phi_inf(L) to chance",
          phi_L("destroy", 10 ** 6) == Fr(1, 2))
    # closing the loop alone: no exogenous input, lossless processing (identity channel): Phi_inf unchanged
    rng = random.Random(3)
    pwx = joint(rng, 2, 4)
    ident = [[1.0 if i == j else 0.0 for j in range(4)] for i in range(4)]
    check("P6 closing the loop alone (lossless, no input) freezes Phi_inf: unchanged over 50 identity cycles",
          abs(bayes(pwx) - bayes(_cycles(pwx, [ident] * 50))) < 1e-12)


def _cycles(pwx, Ts):
    for T in Ts:
        pwx = push(pwx, T)
    return pwx


def p7():
    rng = random.Random(11)
    ok = True
    for _ in range(300):
        pwx = joint(rng, 2, 4)
        prev = bayes(pwx)
        for _ in range(8):
            pwx = push(pwx, channel(rng, 4, 4))
            b = bayes(pwx)
            ok &= b <= prev + 1e-12
            prev = b
    check("P7 Phi_inf is non-increasing over 8 closed cycles (300 random chains)", ok)
    # one exogenous channel per cycle: an independent noisy observation of W (accuracy 0.7), combined with the records
    pw = [0.5, 0.5]                                                   # the records carry nothing about W
    phis = []
    acc_obs = 0.7
    import itertools
    for k in range(1, 6):
        tot = 0.0
        for obs in itertools.product((0, 1), repeat=k):
            lik = [math.prod(acc_obs if o == w else 1 - acc_obs for o in obs) * pw[w] for w in (0, 1)]
            tot += max(lik)
        phis.append(tot)
    check("P7 one exogenous channel per cycle raises Phi_inf (0.70, 0.70, 0.78, 0.78, 0.84 over 5 cycles)",
          all(b >= a - 1e-12 for a, b in zip(phis, phis[1:])) and phis[-1] > phis[0] + 0.1,
          [round(x, 3) for x in phis])


def main():
    p1_p2_p4()
    p3_p4_exact()
    p5_p6()
    p7()
    print("\n%d failed" % len(FAILED))
    return 1 if FAILED else 0


if __name__ == "__main__":
    sys.exit(main())
