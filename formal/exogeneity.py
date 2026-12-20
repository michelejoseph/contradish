#!/usr/bin/env python3
"""
Exact checks: the necessary condition for the indefinite evolution of intelligence. (docs/LAWS.md, the single
statement; formal/regeneration.py)

    python3 formal/exogeneity.py      every result CHECKED, or exit 1 (pure Python)

EXOGENOUS CONSEQUENTIAL INFORMATION is information about outcomes that matter which the intelligence did not itself
determine. Write I_ex(t) for the amount arriving in period t. The claim: an intelligence's development is bounded by
the cumulative sum of I_ex, so indefinite evolution requires that sum to diverge (with memory to keep it and the power
to act on it); and one quantity governs three things usually treated apart: what the intelligence can learn, whether
others can find it wrong, and whether its successes are evidence of reliability.

Elementary information theory, not claimed as new (chain rule, data processing, convexity of mutual information).
Model: a hidden world parameter Theta (uniform over 4 values) and, each period, an outcome Y. With probability 1 - c
the outcome comes from the world through a noisy channel (correct with probability 4/5); with probability c the
intelligence determines it (Y = its target a). c is its control.

  X1  learning is bounded by the exogenous sum: I(Theta; Y_1..Y_T) <= sum_t I(Theta; Y_t) <= H(Theta), and every
      period under full control (c_t = 1) contributes exactly 0, for every control schedule checked (exact enumeration)
  X2  control consumes exogeneity: if controlled periods are marked, I(Theta; Y) = (1 - c) I_0 exactly; if they are
      hidden, I(Theta; Y) <= (1 - c) I_0 and strictly falls as c rises
  X3  the divergence threshold: when each exogenous outcome reveals one new consequential distinction, development by
      period T is sum_{t<=T} p_t; at p_t = 1/t it exceeds every bound (>= ln(T + 1)); at p_t = 1/t^2 it never passes
      pi^2/6, whatever the capability
  X4  finite stocks bound development; renewal unbounds it: reading k distinctions per period from a fixed stock of n
      yields at most n whatever k (capability); a stock renewed by s per period yields at least s T
  X5  one act, three costs: as control c rises, (a) what the intelligence learns, (b) an outside verifier's power to
      detect that it holds a wrong model (total variation, exactly (1 - c) TV_0), and (c) the evidential value of its
      successful predictions (log likelihood ratio) all strictly fall, and all reach exactly 0 at c = 1
  X6  the sustained exogenous rate peaks where capability does: in formal/regeneration.py's model the equilibrium
      consumption of independent resources is q C* R* = (delta/eta) C*(q), maximal at the same q* = 2 delta/(eta K);
      past it, more extraction yields less exogenous information for ever
"""
import math
import sys
from fractions import Fraction as F
from itertools import product

OK = []
N, EPS, TARGET = 4, F(1, 5), 0


def check(name, cond, detail=""):
    OK.append((name, bool(cond), detail))


def channel(theta, y):
    return 1 - EPS if y == theta else EPS / (N - 1)


def py_theta(c, theta, y, marked=False):
    """P(Y = y | theta) under control c; marked: Y carries a flag saying whether it was controlled."""
    if marked:
        flag, yy = y
        return c * (yy == TARGET) if flag else (1 - c) * channel(theta, yy)
    return c * (y == TARGET) + (1 - c) * channel(theta, y)


def mi(joint):
    """Mutual information in nats from {(theta, y): p}."""
    pt, py = {}, {}
    for (t, y), p in joint.items():
        pt[t] = pt.get(t, 0) + p
        py[y] = py.get(y, 0) + p
    return sum(float(p) * math.log(float(p) / (float(pt[t]) * float(py[y]))) for (t, y), p in joint.items() if p > 0)


def single(c, marked=False):
    ys = [(f, y) for f in (0, 1) for y in range(N)] if marked else range(N)
    return mi({(t, y): F(1, N) * py_theta(c, t, y, marked) for t in range(N) for y in ys})


def sequence(cs):
    joint = {}
    for t in range(N):
        for ys in product(range(N), repeat=len(cs)):
            p = F(1, N)
            for c, y in zip(cs, ys):
                p *= py_theta(c, t, y)
            if p:
                joint[(t, ys)] = p
    return mi(joint)


I0 = single(F(0))
cgrid = [F(k, 10) for k in range(11)]
x1, worst = True, 0.0
for cs in product((F(0), F(1, 2), F(9, 10), F(1)), repeat=3):
    tot = sequence(cs)
    parts = [single(c) for c in cs]
    x1 &= tot <= sum(parts) + 1e-12 and tot <= math.log(N) + 1e-12
    x1 &= all(abs(pt) < 1e-12 for c, pt in zip(cs, parts) if c == 1)
    worst = max(worst, tot / sum(parts) if sum(parts) else 0)
check("X1 learning <= sum of exogenous terms <= H(Theta); fully controlled periods contribute exactly 0", x1,
      "64 control schedules over 3 periods, exact enumeration; largest ratio total/sum %.3f" % worst)

x2 = all(abs(single(c, True) - float(1 - c) * I0) < 1e-12 for c in cgrid)
hidden = [single(c) for c in cgrid]
x2 &= all(h <= float(1 - c) * I0 + 1e-12 for c, h in zip(cgrid, hidden))
x2 &= all(a > b for a, b in zip(hidden, hidden[1:]))
check("X2 control consumes exogeneity: marked I = (1 - c) I_0 exactly; hidden I <= (1 - c) I_0, strictly falling", x2,
      "I_0 = %.4f nats; hidden at c = 0.5: %.4f (marked %.4f)" % (I0, hidden[5], 0.5 * I0))

H, S2, x3 = 0.0, 0.0, True
for t in range(1, 1_000_001):
    H += 1 / t
    S2 += 1 / t ** 2
    if t in (10, 1000, 100000, 1000000):
        x3 &= H >= math.log(t + 1) and S2 <= math.pi ** 2 / 6
check("X3 divergence threshold: sum 1/t passes every bound (>= ln(T+1)); sum 1/t^2 never passes pi^2/6", x3 and H > 14,
      "T = 10^6: harmonic %.2f, inverse-square %.6f (limit %.6f)" % (H, S2, math.pi ** 2 / 6))

x4 = True
for n in range(1, 30):
    for k in range(1, 12):
        for T in range(1, 20):
            x4 &= min(n, k * T) <= n
            x4 &= n + 3 * T >= 3 * T and min(n + 3 * T, k * T) >= min(3, k) * T
check("X4 a fixed stock of n yields at most n whatever the reading rate; a stock renewed by s per period yields at "
      "least min(s, k) T", x4, "exhaustive, n < 30, k < 12, T < 20")


def tv(c, theta, h):
    return sum(abs(py_theta(c, theta, y) - py_theta(c, h, y)) for y in range(N)) / 2


def evid(c, a=1 - EPS, b=F(1, N)):
    return math.log(float((c + (1 - c) * a) / (c + (1 - c) * b)))


tv0 = tv(F(0), 1, 2)
learn = [single(c) for c in cgrid]
verif = [tv(c, 1, 2) for c in cgrid]
evs = [evid(c) for c in cgrid]
x5 = all(v == (1 - c) * tv0 for c, v in zip(cgrid, verif))
for seq in (learn, [float(v) for v in verif], evs):
    x5 &= all(a > b for a, b in zip(seq, seq[1:])) and abs(seq[-1]) < 1e-12 and seq[0] > 0
check("X5 one act, three costs: learning, an outside verifier's detection power and the evidence of success all fall "
      "with control, all exactly 0 at c = 1", x5,
      "at c = 0 / 0.5 / 0.9: learning %.3f / %.3f / %.3f nats; detection %s / %s / %s; evidence %.3f / %.3f / %.3f"
      % (learn[0], learn[5], learn[9], verif[0], verif[5], verif[9], evs[0], evs[5], evs[9]))

x6 = True
for r, K, eta, d in [(F(1), F(1), F(2), F(1, 2)), (F(2), F(5), F(1, 2), F(1, 10)), (F(3), F(2), F(3), F(1))]:
    qs = 2 * d / (eta * K)

    def rate(q):
        R = d / (eta * q)
        C = (r / q) * (1 - R / K)
        return q * C * R, C
    for q in [qs * F(m, 8) for m in range(5, 41)]:
        if eta * q * K <= d:
            continue
        h, C = rate(q)
        x6 &= h == d / eta * C and h <= rate(qs)[0] and (q == qs or h < rate(qs)[0])
check("X6 the sustained exogenous rate q C* R* = (delta/eta) C*(q) peaks at the same q* as capability", x6, "exact")

for nm, c, dt in OK:
    print("%-8s %s%s" % ("CHECKED" if c else "FAILED", nm, ("  [" + dt + "]") if dt else ""))
sys.exit(0 if all(c for _, c, _ in OK) else 1)
