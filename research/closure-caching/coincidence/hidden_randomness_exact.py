"""Exact test: can hidden random coins reach the randomized lower bound 1 - (k+1)/7 on private acquisition?

Lower bound (proved in ACQUISITION.md): with at most k private queries per path, every public transcript's posterior
support inside the tile has at most k+2 points, so leakage >= 1 - (k+1)/7. Deterministic trees (and public
randomness) are stuck at the parity-constrained frontier 6/7, 6/7, 4/7, 4/7, 3/7, 0 for k = 0..5.

Family searched: j non-adaptive private queries (kernel K, dim 6-j; the coset W is what they reveal), then a set of
p = 5-k public parities, a subspace P of functionals drawn with hidden coins from a distribution pi_W, then k-j
private queries that must finish every cell of W under P with zero error (exhaustive memoized search 'can').
The bound is met exactly iff every positive-probability transcript (P, answers, tile) has posterior uniform on k+2
points. That gives linear constraints: pi_W(P) = 0 if some x in W sits in a tile cell under P whose size is not k+2;
pi_W(P) = pi_W'(P) when W and W' meet a common (k+2)-cell. Zeros propagate through equalities; what is left is an
LP 'each coset's weights sum to 1' over component variables. A feasible point is converted to exact rationals and
the leakage recomputed in Fractions from the posteriors themselves.
Usage: python hidden_randomness_exact.py outdir
"""
import sys, os, json, itertools
from fractions import Fraction
from functools import lru_cache
import numpy as np
from scipy.optimize import linprog
out = sys.argv[1]
A = [0, 2, 19, 20, 21, 28, 50, 62]; C = [0, 3, 13, 14, 52, 55, 57, 58]
tile = [None] * 64
for t, c in enumerate(C):
    for a in A: tile[a ^ c] = t
def par(u, x): return bin(u & x).count('1') & 1
HALF = {(u, b): sum(1 << x for x in range(64) if par(u, x) == b) for u in range(1, 64) for b in (0, 1)}
def mono(W): return len({tile[x] for x in range(64) if W >> x & 1}) <= 1
@lru_cache(maxsize=None)
def can(W, r):
    if mono(W): return True
    if r == 0: return False
    for u in range(1, 64):
        W0 = W & HALF[(u, 0)]; W1 = W & HALF[(u, 1)]
        if W0 and W1 and can(W0, r - 1) and can(W1, r - 1): return True
    return False
def subspaces(d):
    S = {frozenset([0])}
    for _ in range(d): S = {frozenset(W | {w ^ v for w in W}) for W in S for v in range(64) if v not in W}
    return sorted(S, key=sorted)
def basis(S):
    B = []; span = {0}
    for v in sorted(S):
        if v not in span: B.append(v); span |= {s ^ v for s in span}
    return tuple(B)
PS = {p: [basis(S) for S in subspaces(p)] for p in range(1, 6)}
def cls(B, x): return tuple(par(u, x) for u in B)
# tile cell sizes under each public subspace
def run(k):
    p = 5 - k; target = k + 2; found = None; tried = 0
    good_tile = {}
    for B in PS[p]:
        cnt = {}
        for x in range(64): cnt[(tile[x], cls(B, x))] = cnt.get((tile[x], cls(B, x)), 0) + 1
        good_tile[B] = {x for x in range(64) if cnt[(tile[x], cls(B, x))] == target}
    for j in range(0, k + 1):
        Ks = [frozenset([0])] if j == 6 else subspaces(6 - j)
        for K in Ks:
            tried += 1
            cos = {}
            for x in range(64): cos.setdefault(min(x ^ kk for kk in K), []).append(x)
            keys = sorted(cos)
            nodes = {}  # (r, B) admissible
            for r in keys:
                W = cos[r]
                for B in PS[p]:
                    if not all(x in good_tile[B] for x in W): continue
                    cells = {}
                    for x in W: cells.setdefault(cls(B, x), 0); cells[cls(B, x)] |= 1 << x
                    if all(can(m, k - j) for m in cells.values()): nodes[(r, B)] = True
            if any(not any((r, B) in nodes for B in PS[p]) for r in keys): continue
            # equality components per B; a (k+2)-cell touching an inadmissible coset forces zero
            comps = []
            for B in PS[p]:
                parent = {r: r for r in keys}
                def f(a):
                    while parent[a] != a: parent[a] = parent[parent[a]]; a = parent[a]
                    return a
                rof = {x: min(x ^ kk for kk in K) for x in range(64)}
                cellpts = {}
                for x in good_tile[B]: cellpts.setdefault((tile[x], cls(B, x)), []).append(x)
                for pts in cellpts.values():
                    rs = {rof[x] for x in pts}
                    rs = sorted(rs)
                    for a in rs[1:]: parent[f(a)] = f(rs[0])
                groups = {}
                for r in keys: groups.setdefault(f(r), []).append(r)
                for g in groups.values():
                    if all((r, B) in nodes for r in g) and any(all(x in good_tile[B] for x in cos[r]) for r in g):
                        comps.append((B, tuple(g)))
            if not comps: continue
            Aeq = np.zeros((len(keys), len(comps)))
            for ci, (B, g) in enumerate(comps):
                for r in g: Aeq[keys.index(r), ci] = 1
            res = linprog(np.zeros(len(comps)), A_eq=Aeq, b_eq=np.ones(len(keys)), bounds=[(0, None)] * len(comps), method='highs')
            if res.status != 0: continue
            # exact rational vertex: take support, solve exactly
            v = [Fraction(z).limit_denominator(64) for z in res.x]
            ok = all(sum(v[ci] for ci in range(len(comps)) if Aeq[i, ci]) == 1 for i in range(len(keys))) and all(z >= 0 for z in v)
            if not ok: continue
            pi = {}
            for ci, (B, g) in enumerate(comps):
                if v[ci] == 0: continue
                for r in g: pi[(r, B)] = v[ci]
            # exact posterior check
            post = {}
            for (r, B), w in pi.items():
                for x in cos[r]: post.setdefault((B, cls(B, x), tile[x]), {})[x] = post.setdefault((B, cls(B, x), tile[x]), {}).get(x, 0) + w
            uni = all(len(d) == target and len(set(d.values())) == 1 for d in post.values())
            # leakage = 1 - (1/7) sum_tau P(tau) F_C(q_tau); F_C(uniform on s) = s - 1
            tot = Fraction(0)
            for d in post.values():
                m = sum(d.values()) / 64; tot += m * (len(d) - 1) if len(set(d.values())) == 1 else None
            leak = 1 - tot / 7
            found = dict(k=k, j=j, kernel=sorted(K), public_dim=p,
                         design=[dict(coset_rep=r, public_basis=list(B), prob=str(w)) for (r, B), w in sorted(pi.items())],
                         transcripts=len(post), all_posteriors_uniform=uni, leakage_exact=str(leak),
                         lower_bound=str(1 - Fraction(k + 1, 7)))
            return found, tried
    return dict(k=k, found=False), tried
rep = {}
for k in (4, 3, 1):
    r, tried = run(k); r['kernels_tried'] = tried; rep[str(k)] = r
    print({kk: vv for kk, vv in r.items() if kk != 'design'}, flush=True)
    if 'design' in r: print('design size', len(r['design']), r['design'][:6], flush=True)
json.dump(rep, open(os.path.join(out, 'hidden_randomness_exact.json'), 'w'), indent=1)
