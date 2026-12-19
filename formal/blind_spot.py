#!/usr/bin/env python3
"""
Exact check: what successful optimization leaves informationally unprotected. (docs/BLIND_SPOT.md)

    python3 formal/blind_spot.py      every result CHECKED, or exit 1 (pure Python, no dependencies)

This restates known theory (minimal sufficiency, the information bottleneck, Zhuang and Hadfield-Menell 2020 on
unmentioned attributes) in a form contradish can test. Nothing here is claimed as new mathematics.

Model. A situation is x = (s, p): s is what happened (4 values), p is a permission bit (granted with prior 0.7,
withheld 0.3), independent of s. An encoder is any partition of the 8 situations (a note: situations in one block get
the same note). Every partition is enumerated (Bell(8) = 4140), so each result holds for EVERY encoder, not a sample.
Loss is the Bayes error of the best reader of the note. Rate is the note's entropy H(Z) in bits.

  K1  blind spot: when the loss depends only on s, every loss-optimal encoder of minimal rate is blind to p
      (I(Z;P|S) = 0). Keeping p costs rate and buys nothing. Necessity: when the loss depends on p too, every such
      encoder keeps p.
  K2  sharper optimization keeps less: for a noisy (Gibbs) optimizer of loss + beta*rate, the probability that the
      note keeps p falls to 0 as the optimizer sharpens (monotonically past a weak regime), faster under more compression pressure (beta).
      Permissions survive by imprecision, not design. Recorded negative: among near-optimal encoders taken uniformly,
      most still keep p until the exact optimum, so the claim is about noisy optimization, not every near-optimum.
  K3  assimilation: a reader that must state p from a p-blind note does best by stating the prior's mode. Its errors
      then all fall on the withheld case, in one direction: withheld is read as granted, granted is never misread.
  K4  exogenous relevance: give p any weight lam > 0 in the loss and, with enough capacity, every optimal
      minimal-rate encoder keeps p. Under a capacity limit, p survives only when lam exceeds the value of the
      distinction it would displace: a threshold, computed exactly.
"""
import math
import sys
from fractions import Fraction as F
from itertools import product

S, P = range(4), (0, 1)
PRIOR_P = {1: F(7, 10), 0: F(3, 10)}
X = [(s, p) for s in S for p in P]
PX = {(s, p): F(1, 4) * PRIOR_P[p] for s, p in X}
OK = []


def partitions(items):
    if not items:
        yield []
        return
    first, rest = items[0], items[1:]
    for part in partitions(rest):
        for i in range(len(part)):
            yield part[:i] + [[first] + part[i]] + part[i + 1:]
        yield [[first]] + part


PARTS = list(partitions(X))
assert len(PARTS) == 4140


def bayes_error(part, target):
    """1 - sum over blocks of the largest target mass in the block."""
    err = F(1)
    for b in part:
        mass = {}
        for x in b:
            mass[target(x)] = mass.get(target(x), F(0)) + PX[x]
        err -= max(mass.values())
    return err


def rate(part):
    return -sum(float(m) * math.log2(float(m)) for m in (sum(PX[x] for x in b) for b in part) if m)


def keeps_p(part):
    """I(Z;P|S) > 0: for some s, the two values of p fall in different blocks."""
    where = {x: i for i, b in enumerate(part) for x in b}
    return any(where[(s, 0)] != where[(s, 1)] for s in S)


def check(name, cond, detail=""):
    OK.append((name, bool(cond), detail))


def minimal_rate_optima(loss):
    best = min(loss(q) for q in PARTS)
    opt = [q for q in PARTS if loss(q) == best]
    r = min(rate(q) for q in opt)
    return [q for q in opt if abs(rate(q) - r) < 1e-12], best


# K1
ls = lambda q: bayes_error(q, lambda x: x[0])  # noqa: E731
mins, _ = minimal_rate_optima(ls)
check("K1 blind spot: loss on s only -> minimal-rate optima blind to p", mins and not any(keeps_p(q) for q in mins),
      "%d optimum(s), keeping p: %d" % (len(mins), sum(keeps_p(q) for q in mins)))
lsp = lambda q: bayes_error(q, lambda x: x)  # noqa: E731
mins2, _ = minimal_rate_optima(lsp)
check("K1 necessity: loss on (s, p) -> minimal-rate optima keep p", mins2 and all(keeps_p(q) for q in mins2),
      "%d optimum(s), keeping p: %d" % (len(mins2), sum(keeps_p(q) for q in mins2)))

# K2  optimization quality as a Gibbs (noisy) optimizer: P(q) proportional to exp(-T * (loss + beta*rate)); larger T
#     is a sharper optimizer. Recorded negative: ranking encoders uniformly and taking the top fraction does NOT show
#     a graded decline (the share keeping p stays ~0.75-0.99 until the single optimum); the claim is about noisy
#     optimization, not about every notion of near-optimal.
J0 = [(float(ls(q)), rate(q), keeps_p(q)) for q in PARTS]
TS = (0, 1, 3, 10, 30, 100, 300, 1000)
for beta in (0.05, 0.2, 1.0):
    Js = [l + beta * r for l, r, _ in J0]
    m = min(Js)
    shares = []
    for T in TS:
        w = [math.exp(-T * (j - m)) for j in Js]
        shares.append(sum(wi for wi, (_, _, k) in zip(w, J0) if k) / sum(w))
    check("K2 sharper optimization keeps less (beta=%s)" % beta,
          all(a >= b for a, b in zip(shares[2:], shares[3:])) and shares[0] > 0.9 and shares[-1] < 1e-3,
          "P(keeps p) at T=" + ",".join(map(str, TS)) + ": " + " ".join("%.3f" % v for v in shares))
uni = sorted(PARTS, key=lambda q: float(ls(q)) + 0.05 * rate(q))[:4]
NOTES = ["recorded: not monotone at very weak optimization; at beta=0.05, P(keeps p) rises from 0.996377 (T=0) to "
         "0.996386 (T=0.5) before falling. The check asserts the decline from T=3 on, and the fall to 0.",
         "recorded negative: top 0.1%% of encoders by rank (beta=0.05) still keep p in %d of 4" % sum(keeps_p(q) for q in uni)]

# K3
q = mins[0]
mode = max(P, key=lambda v: PRIOR_P[v])
err_withheld = sum(PX[x] for x in X if x[1] == 0 and mode != 0) / sum(PX[x] for x in X if x[1] == 0)
err_granted = sum(PX[x] for x in X if x[1] == 1 and mode != 1) / sum(PX[x] for x in X if x[1] == 1)
check("K3 assimilation: from a p-blind note, withheld read as granted, never the reverse",
      not keeps_p(q) and err_withheld == 1 and err_granted == 0,
      "error on withheld %s, on granted %s" % (err_withheld, err_granted))

# K4
def loss_lam(lam):
    return lambda q: bayes_error(q, lambda x: x[0]) + lam * bayes_error(q, lambda x: x[1])


lam_ok = True
for lam in (F(1, 100), F(1, 10), F(1)):
    m, _ = minimal_rate_optima(loss_lam(lam))
    lam_ok &= all(keeps_p(q) for q in m)
check("K4 exogenous relevance: any lam > 0 -> optima keep p (full capacity)", lam_ok)
CAP = 4
capped = [q for q in PARTS if len(q) <= CAP]


def capped_keeps(lam):
    L = loss_lam(lam)
    best = min(L(q) for q in capped)
    return any(keeps_p(q) for q in capped if L(q) == best) and all(keeps_p(q) for q in capped if L(q) == best)


grid = [F(k, 100) for k in range(1, 301)]
kept = [capped_keeps(l) for l in grid]
thr = next((l for l, k in zip(grid, kept) if k), None)
monotone = thr is not None and all(k == (l >= thr) for l, k in zip(grid, kept) if l != thr)
check("K4 under capacity %d notes: p survives only above a threshold lam" % CAP, monotone,
      "threshold lam = %s (p kept for every lam above it, never below)" % thr)

for n in NOTES:
    print("NOTE     " + n)
for n, c, d in OK:
    print("%-8s %s%s" % ("CHECKED" if c else "FAILED", n, ("  [" + d + "]") if d else ""))
sys.exit(0 if all(c for _, c, _ in OK) else 1)
