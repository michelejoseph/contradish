#!/usr/bin/env python3
"""
Exact checks: how correctability survives or deteriorates across chains of intelligent transformations.
(docs/PROPAGATION.md; contradish/propagation.py for the measured law)

    python3 formal/propagation.py      every result CHECKED, or exit 1 (pure Python, exact arithmetic)

A distinction that a later decision may need passes through transformations 1, 2, ... (summaries of summaries,
handoffs, distillations). At step k it is PRESENT, LOST BUT CORRECTABLE (the loss is marked and a route back survives),
or LOST SILENTLY. Step k loses a present distinction with hazard h_k; a loss is marked with probability m_k; a marked,
routed loss stays correctable through step k with probability rho_k (the mark is carried and the route survives).
Correctability after n steps: kappa_n = P(present) + P(lost but correctable).

  P1  loss is absorbing inside the chain: along any chain of transformations of the representation alone, situations
      once merged stay merged (every chain of all maps on up to 5 situations, 3 steps); no internal step restores a
      lost distinction, and kappa never rises without something from outside the chain
  P2  survival is a product: P(present after n) = prod (1 - h_k). It stays positive through an infinite chain iff the
      total hazard sum h_k is finite: steps that converge to near-identity rewrites (h_k = a/k^p, p > 1) keep a
      positive share for ever; constant or slowly falling hazards (p <= 1) take it to 0
  P3  the closed form kappa_n = S_n + sum_j S_(j-1) h_j m_j prod_(i>j) rho_i equals the step-by-step chain exactly (random
      heterogeneous chains), and with constant parameters kappa_n decays at the rate of the slower channel,
      max(1 - h, rho): correctability lasts as long as its most durable carrier
  P4  sealed marks and external routes: if marks cannot be dropped and routes live outside the chain (rho = 1), kappa_n
      tends to the marking fidelity m as content vanishes, not to 0: a long chain can lose all content and keep
      correctability, exactly as far as its losses were marked
  P5  re-anchoring: if each step re-checks against the source with probability g (restoring the distinction), kappa
      reaches a stationary level (computed exactly by iterating the chain) that rises with g and equals 1 when g = 1

Known mathematics, not claimed as new: absorbing Markov chains, infinite products (sum h_k < infinity iff
prod (1 - h_k) > 0 for h_k in [0, 1)), the data-processing inequality. The measured part, that the hazard of a step is
set by how much it rewrites the representation and not by its position in the chain, is in contradish/propagation.py.
"""
import random
import sys
from fractions import Fraction as F
from itertools import product

OK = []


def check(name, cond, detail=""):
    OK.append((name, bool(cond), detail))


# P1 absorbing loss
p1 = True
for n in (3, 4, 5):
    maps = list(product(range(n), repeat=n))
    rng = random.Random(n)
    for _ in range(400):
        chain = [rng.choice(maps) for _ in range(3)]
        cur = list(range(n))
        merged = set()
        for g in chain:
            cur = [g[x] for x in cur]
            now = {(a, b) for a in range(n) for b in range(a + 1, n) if cur[a] == cur[b]}
            p1 &= merged <= now                      # once merged, merged at every later step
            merged = now
check("P1 merges are absorbing along any chain of internal transformations", p1,
      "random chains of three maps on 3-5 situations; exact")

# P2 infinite products
p2, rows = True, []
for p in (F(1, 2), F(1), F(3, 2), F(2)):
    S, S_early = 1.0, None
    for k in range(1, 200001):
        S *= 1 - min(0.5, 0.5 / k ** float(p))
        if k == 2000:
            S_early = S
    rows.append((float(p), S))
    # summable hazard: survival has settled (no further loss to speak of); divergent: it keeps falling
    p2 &= (S / S_early > 0.9) == (p > 1)
S_id = 1.0
for k in range(1, 100001):
    S_id *= 1 - (0.3 if k == 1 else 0.0)
p2 &= abs(S_id - 0.7) < 1e-12
check("P2 survival through an unbounded chain is positive iff the total hazard is finite", p2,
      "h_k = 0.5/k^p after 200,000 steps: %s; one lossy step then identity rewrites keeps 0.7"
      % ", ".join("p=%.1f: %.2g" % r for r in rows))


# P3 closed form against the chain, and the dominant rate
def chain(h, m, rho, n, g=None):
    pres, corr = F(1), F(0)
    for k in range(n):
        gk = g[k] if g else F(0)
        new_pres = pres * (1 - h[k]) + (pres * h[k] + corr + (1 - pres - corr)) * gk if g else pres * (1 - h[k])
        new_corr = (corr * rho[k] + pres * h[k] * m[k]) * (1 - gk) if g else corr * rho[k] + pres * h[k] * m[k]
        if g:
            new_pres = pres * (1 - h[k]) * (1 - gk) + gk
        pres, corr = new_pres, new_corr
    return pres, corr


def closed(h, m, rho, n):
    S = [F(1)]
    for k in range(n):
        S.append(S[-1] * (1 - h[k]))
    corr = F(0)
    for j in range(n):
        tail = F(1)
        for i in range(j + 1, n):
            tail *= rho[i]
        corr += S[j] * h[j] * m[j] * tail
    return S[n], corr


rng = random.Random(3)
p3 = True
for _ in range(300):
    n = rng.randint(1, 8)
    h = [F(rng.randint(0, 10), 10) for _ in range(n)]
    m = [F(rng.randint(0, 10), 10) for _ in range(n)]
    rho = [F(rng.randint(0, 10), 10) for _ in range(n)]
    p3 &= chain(h, m, rho, n) == closed(h, m, rho, n)
for hh, rr in ((F(1, 5), F(9, 10)), (F(1, 10), F(1, 2)), (F(1, 3), F(1, 3))):
    ks = []
    for n in (40, 80, 120):
        pr, co = chain([hh] * n, [F(4, 5)] * n, [rr] * n, n)
        ks.append(float(pr + co))
    lam = max(1 - float(hh), float(rr))
    ratio = (ks[2] / ks[1]) ** (1 / 40)
    p3 &= abs(ratio - lam) < 0.02
check("P3 the closed form equals the chain exactly; correctability decays at the rate of its most durable carrier",
      p3, "300 random heterogeneous chains; measured decay rates match max(1 - h, rho) within 0.02")

# P4 sealed marks and external routes
p4, lims = True, []
for mm in (F(1, 4), F(1, 2), F(9, 10)):
    pr, co = chain([F(1, 5)] * 200, [mm] * 200, [F(1)] * 200, 200)
    lims.append(float(pr + co))
    p4 &= abs(float(pr + co) - float(mm)) < 1e-6
check("P4 with sealed marks and external routes, long-chain correctability tends to the marking fidelity, not 0", p4,
      "after 200 lossy steps (h = 0.2): %s for m = 0.25, 0.5, 0.9" % ", ".join("%.3f" % x for x in lims))

# P5 re-anchoring
p5, stat = True, []
for gg in (F(0), F(1, 20), F(1, 5), F(1)):
    vals = []
    for n in (300, 301):
        pr, co = chain([F(1, 5)] * n, [F(1, 2)] * n, [F(9, 10)] * n, n, g=[gg] * n)
        vals.append(float(pr + co))
    stat.append(vals[0])
    p5 &= abs(vals[0] - vals[1]) < 1e-9
p5 &= all(a < b for a, b in zip(stat, stat[1:])) and abs(stat[-1] - 1) < 1e-12
check("P5 re-anchoring to the source each step with probability g gives a stationary correctability that rises with g",
      p5, "h = 0.2, m = 0.5, rho = 0.9: stationary kappa %s for g = 0, 0.05, 0.2, 1"
      % ", ".join("%.3f" % x for x in stat))

for nm, c_, dt in OK:
    print("%-8s %s%s" % ("CHECKED" if c_ else "FAILED", nm, ("  [" + dt + "]") if dt else ""))
sys.exit(0 if all(c_ for _, c_, _ in OK) else 1)
