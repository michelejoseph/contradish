"""Checks for the operational frontier theorems (OPERATIONAL.md, Theorems D and E).

Part 1, the circuit storage problem (INVARIANT.md setting): V = F_2^6 uniform, G = Cay(F_2^6, D) with D the 28 pair
differences of A (Delta = 28), F the obligation family (B feasible iff B meets at most 4 cosets of each of the 105
selected 3-dim kernels). Computes
  - t = largest dimension of a feasible affine flat (all 2-flats feasible? any 3-flat feasible?);
  - M_j = max over j-dim subspaces W of |D cap W| for j = 0..6 (the protected degree inside a j-flat);
  - the operational frontier 1 - M_{t+k}/28 and the static frontier 1 - (7 + 7k)/28;
  - an explicit linear scheme for each k (public cosets of the maximizing W, private refinement to a 2-dim
    subspace inside it), with leakage recomputed from the pairwise definition, and its feasibility;
  - the retention side: largest feasible set containing a 2-flat (s(4)) and containing a line (s(5)).
Part 2, a no-gap control: hypercube Q_4 (D = unit vectors), F = sets of size <= 4 (t = 2): static M_F at k = 0
(maximum of F_G over supports of size <= 4, all 1,820 supports, concave maximization) versus M_2.
Usage: python operational_theorem.py outdir
"""
import sys, os, json, itertools, math
import numpy as np
from scipy.optimize import minimize
out = sys.argv[1]
A = [0, 2, 19, 20, 21, 28, 50, 62]
D = sorted({a ^ b for a, b in itertools.combinations(A, 2)})
assert len(D) == 28
def rank(vs):
    rows = []
    for v in vs:
        for r in rows: v = min(v, v ^ r)
        if v: rows.append(v)
    return len(rows)
def span(g):
    S = {0}
    for x in g: S |= {s ^ x for s in S}
    return frozenset(S)
def subspaces(n, d):
    S = {frozenset([0])}
    for _ in range(d): S = {frozenset(W | {w ^ v for w in W}) for W in S for v in range(2 ** n) if v not in W}
    return S
subs3 = sorted(subspaces(6, 3), key=sorted)
def lab(K):
    reps = {}; L = [0] * 64
    for x in range(64): L[x] = reps.setdefault(min(x ^ k for k in K), len(reps))
    return L
LAB = [lab(K) for K in subs3]
SEL = [L for L in LAB if len({L[a] for a in A}) <= 4]
assert len(SEL) == 105
def feasible(B): return all(len({L[x] for x in B}) <= 4 for L in SEL)
rep = {}
all_sub = {d: sorted(subspaces(6, d), key=sorted) for d in range(0, 7)}
rep['circuit'] = c = {}
c['all_2flats_feasible'] = all(feasible(W) for W in all_sub[2])  # translation invariance: cosets too
c['any_3flat_feasible'] = any(feasible(W) for W in all_sub[3])
Dset = set(D)
M = {j: max(len(Dset & W) for W in all_sub[j]) for j in range(0, 7)}
c['M_j'] = M
c['static_frontier'] = {k: f'{(28 - 7 - 7 * k)}/28' for k in range(0, 4)}
c['operational_frontier'] = {k: f'{28 - M[2 + k]}/28' for k in range(0, 5)}
c['min_condition_M_le_static'] = {k: M[2 + k] <= 7 + 7 * k for k in range(0, 4)}
# explicit linear schemes and pairwise leakage
def f(a, b):
    s = a + b
    return s * math.log2(s) - a * math.log2(a) - b * math.log2(b)
schemes = {}
for k in range(0, 5):
    j = 2 + k
    Wbest = max(all_sub[j], key=lambda W: len(Dset & W))
    W0 = next(V for V in all_sub[2] if V <= Wbest)  # any 2-dim subspace inside (all 2-flats are feasible)
    # observer sees the coset of Wbest; leakage = average over edges {x, x+d} of info about which end:
    # an edge inside a coset of Wbest (d in Wbest) is fully hidden (uniform posterior), else fully revealed
    hidden = len(Dset & Wbest)
    # pairwise recomputation from the definition over all 64*28/2 edges
    tot = 0.0; cnt = 0
    for x in range(64):
        for d in D:
            y = x ^ d
            if x < y:
                same = (min(x ^ w for w in Wbest) == min(y ^ w for w in Wbest))
                pa = pb = 1.0 / len(Wbest)  # posterior masses inside the shared coset
                tot += (1 - (f(pa, pb) / (pa + pb) if same else 0)); cnt += 1
    schemes[k] = dict(public_queries=6 - j, private_queries=j - 2, protected_degree_in_W=hidden,
                      leakage_pairwise=tot / cnt, leakage_formula=1 - hidden / 28,
                      recovery_cosets_feasible=feasible(W0), W0_inside_W=W0 <= Wbest)
c['schemes'] = schemes
# retention side: largest feasible superset of a 2-flat and of a line
def max_extension(B0):
    best = [len(B0)]
    B0 = sorted(B0)
    def dfs(B, start):
        best[0] = max(best[0], len(B))
        for x in range(start, 64):
            if x in B: continue
            nb = B + [x]
            if feasible(nb): dfs(nb, x + 1)
    dfs(list(B0), 0)
    return best[0]
c['max_feasible_superset_of_a_2flat'] = max(max_extension(W) for W in all_sub[2])
c['max_feasible_superset_of_a_line'] = max(max_extension(W) for W in all_sub[1])
# Part 2: hypercube Q4, size cap 4
n = 4; Dq = [1, 2, 4, 8]
def Fq(S, q):
    s = 0.0
    for (i, a), (j, b) in itertools.combinations(list(enumerate(S)), 2):
        if bin(a ^ b).count('1') == 1:
            x, y = max(q[i], 1e-300), max(q[j], 1e-300); t = x + y
            s += t * math.log2(t) - x * math.log2(x) - y * math.log2(y)
    return s
best = (0, None)
for S in itertools.combinations(range(16), 4):
    E = [(i, j) for i, j in itertools.combinations(range(4), 2) if bin(S[i] ^ S[j]).count('1') == 1]
    if not E: continue
    bestS = 0
    for z0 in (np.zeros(4), np.array([1., 0, 0, 0]), np.array([0, 1., 0, 0]), np.random.default_rng(len(E)).normal(size=4)):
        r = minimize(lambda z: -Fq(S, np.exp(z - z.max()) / np.exp(z - z.max()).sum()), z0, method='Nelder-Mead',
                     options={'xatol': 1e-9, 'fatol': 1e-12, 'maxiter': 4000})
        bestS = max(bestS, -r.fun)
    if bestS > best[0]: best = (bestS, S)
M2q = max(len(set(Dq) & W) for W in subspaces(4, 2))
rep['hypercube_Q4_cap4'] = dict(static_M_F=best[0], argmax_support=best[1], M_2_flat=M2q,
                                gap_at_k0=best[0] - M2q)
print(json.dumps(rep, indent=1, default=str))
json.dump(rep, open(os.path.join(out, 'operational_theorem.json'), 'w'), indent=1, default=str)
