#!/usr/bin/env python3
"""
Exact check: the growth law for preserving possibilities under finite resources and uncertain future requirements.
(docs/LAWS.md, law 12)

    python3 formal/growth.py      every result CHECKED, or exit 1 (pure Python)

Known mathematics, not claimed as new: Kelly (1956), proportional betting; Cohen (1966) and bet-hedging theory; Cover
(1991) and Cover and Ordentlich (1996), universal portfolios; Krichevsky and Trofimov (1981) for the mixture used in
W5. What is checked here is the translation: an intelligence divides finite resources b over m possibilities; each
period one requirement x arrives with probability p(x); development is multiplied by o(x) b(x) (what was preserved for
the requirement that came, at return o). Development compounds, so the long-run measure is the growth rate
W(b) = sum_x p(x) log(o(x) b(x)).

  W1  preserve in proportion to probability: b = p maximizes W, whatever the returns o (payoff-independence)
  W2  never preserve zero of anything that might be needed: b(x) = 0 with p(x) > 0 gives W = -infinity (ruin)
  W3  the price of misunderstanding is exact: allocating by beliefs q instead of p loses exactly KL(p || q) in growth,
      infinite wherever q(x) = 0 < p(x)
  W4  the value of understanding is exact: side information Y about the requirement raises the optimal growth rate
      by exactly the mutual information I(X; Y)
  W5  under deep uncertainty (no probabilities known), a fixed mixture over all allocations, never zero anywhere,
      grows almost as fast as the best constant allocation chosen in hindsight: for every sequence of n
      requirements, the shortfall is at most (m - 1)/2 log(n + 1) + log 2 (checked exhaustively over all count
      vectors for m = 2, 3, 4)
"""
import math
import random
import sys
from itertools import product

OK = []


def check(name, cond, detail=""):
    OK.append((name, bool(cond), detail))


def W(b, p, o):
    s = 0.0
    for x in range(len(p)):
        if p[x] == 0:
            continue
        if b[x] == 0:
            return -math.inf
        s += p[x] * math.log(o[x] * b[x])
    return s


def kl(p, q):
    s = 0.0
    for a, c in zip(p, q):
        if a == 0:
            continue
        if c == 0:
            return math.inf
        s += a * math.log(a / c)
    return s


def simplex(m, k):
    for c in product(range(k + 1), repeat=m - 1):
        if sum(c) <= k:
            yield [x / k for x in c] + [(k - sum(c)) / k]


rng = random.Random(1)
cases = []
for _ in range(60):
    m = rng.choice([2, 3, 4])
    p = [rng.random() for _ in range(m)]
    p = [x / sum(p) for x in p]
    o = [rng.uniform(0.5, 6) for _ in range(m)]
    cases.append((p, o))

# W1
w1 = True
for p, o in cases:
    best = W(p, p, o)
    for b in simplex(len(p), 20 if len(p) < 4 else 12):
        w1 &= W(b, p, o) <= best + 1e-12
p2, o2 = [0.6, 0.1, 0.3], [1.0, 50.0, 3.0]
best2 = max(simplex(3, 20), key=lambda b: W(b, p2, o2))
w1 &= all(abs(x - y) < 1e-9 for x, y in zip(best2, p2))
check("W1 preserve in proportion to probability: b = p maximizes growth for every return profile", w1,
      "60 random cases over a grid of allocations; with p = %s, a 50x return on the second possibility leaves the "
      "best grid allocation at %s" % (p2, [round(x, 2) for x in best2]))

# W2
w2 = all(W([0.0] + [1.0 / (len(p) - 1)] * (len(p) - 1), p, o) == -math.inf for p, o in cases if p[0] > 0)
check("W2 never preserve zero of anything that might be needed: one zero is ruin", w2,
      "allocation 0 to a possibility with p > 0 gives growth -infinity in every case")

# W3
w3 = True
for p, o in cases:
    q = [rng.random() + 0.01 for _ in p]
    q = [x / sum(q) for x in q]
    w3 &= abs((W(p, p, o) - W(q, p, o)) - kl(p, q)) < 1e-9
    qz = [0.0] + [1.0 / (len(p) - 1)] * (len(p) - 1)
    w3 &= W(p, p, o) - W(qz, p, o) == math.inf and kl(p, qz) == math.inf
check("W3 the price of misunderstanding: growth lost by allocating by beliefs q = KL(p || q), infinite at q = 0 < p",
      w3, "exact to 1e-9 in 60 cases")

# W4
w4 = True
for _ in range(40):
    m, k = rng.choice([2, 3]), rng.choice([2, 3])
    joint = [[rng.random() for _ in range(k)] for _ in range(m)]
    t = sum(map(sum, joint))
    joint = [[v / t for v in r] for r in joint]
    px = [sum(r) for r in joint]
    py = [sum(joint[x][y] for x in range(m)) for y in range(k)]
    o = [rng.uniform(0.5, 6) for _ in range(m)]
    w_no = W(px, px, o)
    w_info = sum(py[y] * W([joint[x][y] / py[y] for x in range(m)], [joint[x][y] / py[y] for x in range(m)], o)
                 for y in range(k))
    mi = sum(joint[x][y] * math.log(joint[x][y] / (px[x] * py[y])) for x in range(m) for y in range(k))
    w4 &= abs((w_info - w_no) - mi) < 1e-9
check("W4 the value of understanding: side information raises optimal growth by exactly I(X;Y)", w4,
      "exact to 1e-9 in 40 random joint distributions")


# W5: Dirichlet(1/2) mixture (Krichevsky-Trofimov) against the best constant allocation in hindsight
def log_kt(counts):
    n, m = sum(counts), len(counts)
    s = sum(math.lgamma(c + 0.5) for c in counts) - m * math.lgamma(0.5)
    return s + math.lgamma(m / 2) - math.lgamma(n + m / 2)


def log_best(counts):
    n = sum(counts)
    return sum(c * math.log(c / n) for c in counts if c)


def compositions(n, m):
    if m == 1:
        yield (n,)
        return
    for c in range(n + 1):
        for rest in compositions(n - c, m - 1):
            yield (c,) + rest


w5, worst = True, {}
for m, ns in ((2, range(1, 401)), (3, range(1, 121)), (4, range(1, 41))):
    for n in ns:
        bound = (m - 1) / 2 * math.log(n + 1) + math.log(2)
        r = max(log_best(c) - log_kt(c) for c in compositions(n, m))
        w5 &= r <= bound + 1e-12
        worst[(m, n)] = (r, bound)
check("W5 under deep uncertainty a never-zero mixture nearly matches hindsight: shortfall <= (m-1)/2 log(n+1) + log 2",
      w5, "worst shortfall over every sequence: m=2,n=400: %.3f (bound %.3f); m=3,n=120: %.3f (bound %.3f); "
          "m=4,n=40: %.3f (bound %.3f)" % (*worst[(2, 400)], *worst[(3, 120)], *worst[(4, 40)]))

for nm, c, dt in OK:
    print("%-8s %s%s" % ("CHECKED" if c else "FAILED", nm, ("  [" + dt + "]") if dt else ""))
sys.exit(0 if all(c for _, c, _ in OK) else 1)
