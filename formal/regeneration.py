#!/usr/bin/env python3
"""
Exact and numerical checks: can intelligence regenerate the conditions of its own development faster than it consumes
them, and when does short-term superiority become long-term inferiority? (docs/LAWS.md, law 13; formal/exogeneity.py)

    python3 formal/regeneration.py      every result CHECKED, or exit 1 (pure Python)

Known mathematics, not claimed as new: renewable-resource economics (Gordon 1954, Schaefer 1954, Clark, Mathematical
Bioeconomics), maximum sustainable yield, Lotka-Volterra predation with logistic prey, Allee thresholds. What is
checked is the translation. R is the stock of independent epistemic resources (evidence the intelligence did not
shape, minds it did not capture, records it cannot rewrite), with natural capacity K and regeneration rate r. C is
capability. The intelligence consumes R with intensity q, learns with efficiency eta, and its knowledge depreciates
at rate delta as the world changes:

    dR/dt = r R (1 - R/K) - q C R          dC/dt = C (eta q R - delta)

  G1  interior equilibrium R* = delta/(eta q), C* = (r/q)(1 - R*/K), existing iff eta q K > delta (exact)
  G2  it is stable: trace < 0 and determinant > 0 at every equilibrium checked (exact)
  G3  long-run capability peaks at q* = 2 delta/(eta K), where R* = K/2; exactly C*(q*) - C*(q) =
      (r delta/(eta K)) (1/q - 1/q*)^2 (exact)
  G4  the ceiling law: the highest sustainable capability is C_max = eta r K / (4 delta) (exact)
  G5  the reversal: the early growth rate eta q K - delta rises with q without limit, while C* falls for every q > q*;
      simulated, an extractive intelligence (q = 3 q*) leads early and ends below a sustainable one (q = q*)
  G6  the efficiency paradox: q* falls as eta rises (a better learner must consume less intensely), while C_max rises
  G7  finite stocks bound development: with r = 0, total consumption never exceeds the initial stock and capability
      decays to 0 (simulated)
  G8  irreversibility: with an Allee threshold A (dR/dt = r R (R/A - 1)(1 - R/K) - q C R), an extraction episode that
      drives R below A collapses R and C even after extraction stops; the same episode at sustainable intensity does
      not (simulated)
  G9  net production: when the intelligence returns gamma s per unit capability to the stock, the stock never falls
      below its natural trajectory iff gamma s >= q (exact); simulated, a net producer passes the extractive ceiling
      C_max, which no consuming intelligence can exceed (in this model, which has no other limit)

Substitution (G10-G13). The evidence suggests influence acts less by depleting the stock than by suppressing its
renewal: people ask the intelligence instead of producing independent knowledge (Stack Overflow fell about 25% after
ChatGPT, most for the languages models handle best). So let regeneration fall with capability,
r(C) = r0 [pi + (1 - pi)/(1 + sigma C)], where sigma is substitution and pi the share of generators protected from it.

  G10 the self-lowering ceiling: with sigma > 0 the best sustainable capability falls below eta r0 K/(4 delta) and keeps
      falling as sigma rises, even at the best consumption intensity
  G11 saturation: if substitution grows with capability (sigma = kappa eta: more capable systems are substituted for
      more), then for every eta and q, C* <= sqrt(r0 K/(4 kappa delta)): efficiency can no longer raise long-run
      capability past a fixed bound, though without substitution the ceiling rises linearly in eta. Proof: C* <=
      sqrt(r0 a/(sigma q)) with a = 1 - delta/(eta q K); with y = eta q this is sqrt(r0 (1 - delta/(y K))/(kappa y)),
      largest at y = 2 delta/K. Checked on a grid of eta and q, and the approach to the bound numerically
  G12 protection restores the ceiling: the best sustainable capability rises with the protected share pi and equals
      eta r0 K/(4 delta) at pi = 1
  G13 protection restores growth: with any protected share pi > 0, the ceiling is at least pi eta r0 K/(4 delta), so
      long-run capability again grows without bound in efficiency, even when substitution scales with capability
"""
import sys
from fractions import Fraction as F

OK = []


def check(name, cond, detail=""):
    OK.append((name, bool(cond), detail))


def eq(r, K, eta, d, q):
    R = d / (eta * q)
    return R, (r / q) * (1 - R / K)


grid = [(F(r), F(K), F(e), F(d)) for r in (1, 2, 3) for K in (1, 2, 5) for e in (F(1, 2), 1, 3) for d in (F(1, 10),
                                                                                                          F(1, 2), 1)]
qs = [F(n, 8) for n in range(1, 81)]

g1 = g2 = g3 = g4 = g6 = True
n_eq = 0
for r, K, e, d in grid:
    qstar = 2 * d / (e * K)
    Cmax = e * r * K / (4 * d)
    g3 &= eq(r, K, e, d, qstar)[0] == K / 2
    g4 &= eq(r, K, e, d, qstar)[1] == Cmax
    for q in qs:
        if e * q * K <= d:
            continue
        n_eq += 1
        R, C = eq(r, K, e, d, q)
        g1 &= R > 0 and C > 0 and r * R * (1 - R / K) - q * C * R == 0 and C * (e * q * R - d) == 0
        tr = r * (1 - 2 * R / K) - q * C + (e * q * R - d)
        det = (r * (1 - 2 * R / K) - q * C) * (e * q * R - d) - (-q * R) * (e * q * C)
        g2 &= tr < 0 and det > 0
        g3 &= Cmax - C == (r * d / (e * K)) * (1 / q - 1 / qstar) ** 2
    for e2 in (2 * e, 3 * e):
        g6 &= 2 * d / (e2 * K) < qstar and e2 * r * K / (4 * d) > Cmax
check("G1 interior equilibrium R* = delta/(eta q), C* = (r/q)(1 - R*/K) whenever eta q K > delta", g1,
      "%d equilibria, exact" % n_eq)
check("G2 every interior equilibrium is stable (trace < 0, determinant > 0)", g2, "exact")
check("G3 long-run capability peaks at q* = 2 delta/(eta K), where R* = K/2; C*(q*) - C*(q) = (r delta/(eta K))(1/q - "
      "1/q*)^2", g3, "exact identity on every grid point")
check("G4 ceiling law: C_max = eta r K / (4 delta)", g4, "exact")
check("G6 efficiency paradox: higher eta lowers q* and raises C_max", g6, "exact")


def simulate(f, y, T, dt=0.001, every=None, hook=None):
    t, out = 0.0, []
    steps = int(T / dt)
    for k in range(steps):
        if hook:
            hook(t)
        k1 = f(t, y)
        k2 = f(t + dt / 2, [a + dt / 2 * b for a, b in zip(y, k1)])
        k3 = f(t + dt / 2, [a + dt / 2 * b for a, b in zip(y, k2)])
        k4 = f(t + dt, [a + dt * b for a, b in zip(y, k3)])
        y = [max(0.0, a + dt / 6 * (b1 + 2 * b2 + 2 * b3 + b4)) for a, b1, b2, b3, b4 in zip(y, k1, k2, k3, k4)]
        t += dt
        if every and k % every == 0:
            out.append((t, list(y)))
    return y, out


r, K, eta, d = 1.0, 1.0, 2.0, 0.5
qstar = 2 * d / (eta * K)


def lv(q):
    return lambda t, y: [r * y[0] * (1 - y[0] / K) - q * y[1] * y[0], y[1] * (eta * q * y[0] - d)]


_, a = simulate(lv(qstar), [K, 0.01], 120, every=100)
_, b = simulate(lv(3 * qstar), [K, 0.01], 120, every=100)
lead = [t for (t, ya), (_, yb) in zip(a, b) if yb[1] > ya[1]]
late_a = sum(y[1] for t, y in a if t > 80) / sum(1 for t, _ in a if t > 80)
late_b = sum(y[1] for t, y in b if t > 80) / sum(1 for t, _ in b if t > 80)
growth_up = all(eta * q1 * K - d < eta * q2 * K - d for q1, q2 in zip(qs, qs[1:]))
falls = all(eq(F(1), F(1), F(2), F(1, 2), q2)[1] < eq(F(1), F(1), F(2), F(1, 2), q1)[1]
            for q1, q2 in zip(qs, qs[1:]) if q1 >= F(1, 2))
check("G5 reversal: early growth rises with q without limit; C* falls for every q > q*; the extractive path (3 q*) "
      "leads early and ends lower", growth_up and falls and lead and min(lead) < 5 and late_b < late_a,
      "extractive leads from t=%.1f to t=%.1f; late mean capability %.3f vs sustainable %.3f (equilibria %.3f, %.3f)"
      % (min(lead), max(lead), late_b, late_a, eq(1, 1, 2, .5, 3 * qstar)[1], eq(1, 1, 2, .5, qstar)[1]))


def finite(q):
    return lambda t, y: [-q * y[1] * y[0], y[1] * (eta * q * y[0] - d), q * y[1] * y[0]]


yf, _ = simulate(finite(3 * qstar), [K, 0.01, 0.0], 80)
check("G7 finite stock (r = 0): total consumption never exceeds the initial stock, capability decays to 0",
      yf[2] <= K + 1e-9 and yf[1] < 1e-6, "consumed %.4f of %.1f; final capability %.2e" % (yf[2], K, yf[1]))

A = 0.25
state = {"q": 0.0}


def allee(t, y):
    return [r * y[0] * (y[0] / A - 1) * (1 - y[0] / K) - state["q"] * y[1] * y[0], y[1] * (eta * state["q"] * y[0] - d)]


def episode(q_hi):
    def hook(t):
        state["q"] = q_hi if t < 6 else 0.0
    ymid, _ = simulate(allee, [K, 0.3], 6, hook=hook)
    yend, _ = simulate(allee, ymid, 60, hook=lambda t: state.__setitem__("q", 0.0))
    return ymid, yend


m_hi, e_hi = episode(4 * qstar)
m_lo, e_lo = episode(qstar)
check("G8 irreversibility: an episode driving R below the Allee threshold collapses R even after extraction stops; "
      "the same episode at sustainable intensity recovers", m_hi[0] < A and e_hi[0] < 1e-3 and m_lo[0] > A and e_lo[0] > 0.99,
      "intensive: R %.3f at the end of extraction, %.2e later; sustainable: R %.3f, then %.3f"
      % (m_hi[0], e_hi[0], m_lo[0], e_lo[0]))

g9 = True
for gs in (F(0), F(1, 4), F(1, 2), F(1), F(2)):
    for q in (F(1, 4), F(1, 2), F(1), F(2)):
        for R in (F(1, 10), F(1, 2), F(9, 10)):
            for C in (F(1, 10), F(1), F(3)):
                nat = F(1) * R * (1 - R)
                g9 &= (nat - q * C * R + gs * C * R >= nat) == (gs >= q)


def producer(t, y, q=qstar, gs=1.5 * qstar):
    return [r * y[0] * (1 - y[0] / K) - (q - gs) * y[1] * y[0], y[1] * (eta * q * y[0] - d)]


_, tr = simulate(producer, [K, 0.01], 11, every=100)
Cmax = eta * r * K / (4 * d)
past = [t for t, y in tr if y[1] > Cmax]
check("G9 net production: the stock never falls below its natural trajectory iff gamma s >= q; a net producer "
      "passes the consumers' ceiling C_max", g9 and past and all(y[0] >= K - 1e-9 for _, y in tr),
      "exact over the grid; producer (gamma s = 1.5 q) passes C_max = %.2f at t=%.1f with its stock at or above K"
      % (Cmax, min(past) if past else -1))


# ---------------------------------------------------------------- substitution (G10-G13)
import math


def cstar_sub(q, r0, K, eta, d, sigma, pi=0.0):
    """Interior equilibrium capability when regeneration is r0 [pi + (1 - pi)/(1 + sigma C)]: solve
    r(C) (1 - R*/K) = q C with R* = d/(eta q), by bisection (the left side falls in C, the right rises)."""
    a = 1 - d / (eta * q * K)
    if a <= 0:
        return 0.0
    f = lambda C: r0 * (pi + (1 - pi) / (1 + sigma * C)) * a - q * C  # noqa: E731
    lo, hi = 0.0, r0 * a / q + 1e-12
    for _ in range(200):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if f(mid) > 0 else (lo, mid)
    return (lo + hi) / 2


def best(r0, K, eta, d, sigma, pi=0.0):
    qmin = d / (eta * K)
    return max(cstar_sub(qmin * (1 + k / 200), r0, K, eta, d, sigma, pi) for k in range(1, 4001))


r0, K, d = 1.0, 1.0, 0.5
base = 2.0 * r0 * K / (4 * d)
sig = [best(r0, K, 2.0, d, s) for s in (0.0, 0.5, 1, 2, 5, 20)]
check("G10 the self-lowering ceiling: substitution lowers the best sustainable capability, more as it rises",
      abs(sig[0] - base) < 1e-3 and all(x > y for x, y in zip(sig, sig[1:])),
      "eta = 2: C_max %.3f at sigma 0, then %s" % (sig[0], ", ".join("%.3f" % x for x in sig[1:])))

kappa = 1.0
bound = math.sqrt(r0 * K / (4 * kappa * d))
g11, curve = True, []
for eta in (0.5, 1, 2, 4, 8, 16, 64, 256):
    for k in range(1, 400):
        q = d / (eta * K) * (1 + k / 20)
        g11 &= cstar_sub(q, r0, K, eta, d, kappa * eta) <= bound + 1e-9
    curve.append(best(r0, K, eta, d, kappa * eta))
check("G11 saturation: if substitution grows with capability, long-run capability never exceeds sqrt(r0 K/(4 kappa "
      "delta)) whatever the efficiency", g11 and all(x <= bound + 1e-9 for x in curve) and curve[-1] > 0.97 * bound,
      "bound %.3f; best capability at eta 0.5 .. 256: %s (without substitution: %.2f .. %.1f)"
      % (bound, ", ".join("%.3f" % x for x in curve), 0.5 * r0 * K / (4 * d), 256 * r0 * K / (4 * d)))

pis = (0.0, 0.1, 0.25, 0.5, 1.0)
prot = [best(r0, K, 2.0, d, 5.0, p) for p in pis]
check("G12 protection restores the ceiling: best capability rises with the protected share and equals eta r0 K/(4 "
      "delta) at pi = 1", all(x < y for x, y in zip(prot, prot[1:])) and abs(prot[-1] - base) < 1e-3,
      "sigma 5, eta 2: %s" % ", ".join("pi %.2f: %.3f" % (p, x) for p, x in zip(pis, prot)))

g13, grow = True, []
for eta in (1, 4, 16, 64, 256):
    c = best(r0, K, eta, d, kappa * eta, 0.1)
    g13 &= c >= 0.1 * eta * r0 * K / (4 * d) - 1e-6
    grow.append(c)
check("G13 protection restores growth: with 10% of generators protected, capability again grows without bound in "
      "efficiency (at least pi eta r0 K/(4 delta))", g13 and grow[-1] > 10 * bound,
      "eta 1 .. 256: %s (saturation bound without protection %.3f)" % (", ".join("%.2f" % x for x in grow), bound))

for nm, c, dt in OK:
    print("%-8s %s%s" % ("CHECKED" if c else "FAILED", nm, ("  [" + dt + "]") if dt else ""))
sys.exit(0 if all(c for _, c, _ in OK) else 1)
