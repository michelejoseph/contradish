"""Checks for ChatGPT's local optimality theorem (ENTROPY_RIGIDITY_AUDIT.md, section 5) and for the counts and
determinant bounds of section 4.

Usage: python local_theorem_checks.py OUT.json
"""
import sys, itertools, math, json, random
from decimal import Decimal, getcontext
getcontext().prec = 50
out = {}
# Diameter lemma: every connected graph on six vertices in which every edge lies in a triangle has diameter <= 3.
E = list(itertools.combinations(range(6), 2)); worst = 0; count = 0
for m in range(1 << 15):
    adj = [set() for _ in range(6)]; es = [E[i] for i in range(15) if m >> i & 1]
    for u, v in es: adj[u].add(v); adj[v].add(u)
    if not all(adj[u] & adj[v] for u, v in es): continue
    D = 0; ok = True
    for s in range(6):
        dist = {s: 0}; fr = [s]
        while fr:
            nf = []
            for x in fr:
                for y in adj[x]:
                    if y not in dist: dist[y] = dist[x] + 1; nf.append(y)
            fr = nf
        if len(dist) < 6: ok = False; break
        D = max(D, max(dist.values()))
    if ok: count += 1; worst = max(worst, D)
out['diameter_lemma'] = dict(graphs_checked=1 << 15, connected_with_every_edge_in_triangle=count, max_diameter=worst)
# The endpoint bracket ln(16/3) + 31/32 - 81/31, and where the bracket ln(1/(6d)) + 1 - d - 81d/(1-d) vanishes.
out['bracket_at_1_32'] = str((Decimal(16) / 3).ln() + Decimal(31) / 32 - Decimal(81) / 31)[:22]
f = lambda x: math.log(1 / (6 * x)) + 1 - x - 81 * x / (1 - x)
lo, hi = 1 / 32, 0.05
for _ in range(80):
    mid = (lo + hi) / 2; lo, hi = (mid, hi) if f(mid) > 0 else (lo, mid)
out['bracket_root'] = lo
# Counts quoted in ChatGPT's message.
out['strategies_N8'] = math.prod(range(7, 0, -2)) * 6 ** 4
out['vertex_support_bound_N8'] = 1 + 2 * math.comb(8, 3)
out['hadamard_bound'] = {j: math.floor((j - 1) ** ((j - 1) / 2)) for j in (6, 7)}
out['triples'] = {n: (4 ** n - 3 * 3 ** n + 3 * 2 ** n - 1) // 6 for n in (6, 7)}
# Random sanity check of the Case A inequalities (the proof does not depend on it).
random.seed(1); bad = 0
for _ in range(20000):
    dl = random.random() / 32
    x = [random.uniform(-1, 1) for _ in range(6)]; m = sum(x) / 6; x = [v - m for v in x]
    a = dl / (2 * (1 - dl)); sc = a / max(x); x = [v * sc for v in x]
    if min(x) < -5 * a: continue
    q = [1 / 6 + v for v in x]
    if min(q) <= 0: continue
    D = sum(qi * math.log(6 * qi) for qi in q)
    if not (sum(v * v for v in x) <= 30 * a * a + 1e-15 and D <= 45 * dl * dl / (1 - dl) ** 2 + 1e-15): bad += 1
out['caseA_random_violations'] = bad
json.dump(out, open(sys.argv[1], 'w'), indent=1)
print(json.dumps(out, indent=1))
