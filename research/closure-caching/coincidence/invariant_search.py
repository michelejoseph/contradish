"""Is the zero-private-state confusion capacity M_s(G) = max { F_G(p) : |supp p| <= s } determined by classical
graph invariants?

For a Cayley graph G (vertex-transitive), with all memory public and recovery forcing posterior supports of size
<= s, the exact one-block frontier is ell*(0) = 1 - M_s(G)/Delta (INVARIANT.md, Theorem 2: converse by the
profile bound, achievability by translating an optimal p over the group). This script searches Cayley graphs
Cay(Z_2^4, S), |S| = 6, for pairs that agree on
  - the whole adjacency spectrum (hence all spectral bounds, Hoffman, Delsarte, the bound of CIRCUIT_AUDIT Thm 3.1),
  - clique number omega and independence number alpha (hence Motzkin-Straus, and the Korner graph entropies of G and
    its complement under the uniform distribution, which for vertex-transitive graphs are log2(N/alpha) and
    log2(N/omega)),
  - Lovasz theta (computed exactly for abelian Cayley graphs by the translation-invariant LP),
but differ in M_s for some s > omega (for s <= omega, M_s = s - 1 always).
Usage: python invariant_search.py outdir
"""
import sys, os, json, itertools, math, collections
import numpy as np
from scipy.optimize import linprog, minimize
out = sys.argv[1]
import os as _os
ORDER = int(_os.environ.get('ORDER', '16'))
ALLG = {16: {'Z2^4': (2, 2, 2, 2), 'Z4xZ2^2': (4, 2, 2), 'Z4xZ4': (4, 4), 'Z8xZ2': (8, 2), 'Z16': (16,)},
        25: {'Z5^2': (5, 5), 'Z25': (25,)}, 27: {'Z3^3': (3, 3, 3), 'Z9xZ3': (9, 3), 'Z27': (27,)},
        24: {'Z24': (24,), 'Z12xZ2': (12, 2), 'Z6xZ2^2': (6, 2, 2)}}
GROUPS = ALLG[ORDER]; N = ORDER
DEGS = tuple(int(x) for x in _os.environ.get('DEGS', '5,6,7').split(','))
def elements(mods): return list(itertools.product(*[range(m) for m in mods]))
class Group:
    def __init__(self, name, mods):
        self.name, self.mods = name, mods
        self.el = elements(mods); self.ix = {g: i for i, g in enumerate(self.el)}
        self.add = [[self.ix[tuple((a + b) % m for a, b, m in zip(g, h, mods))] for h in self.el] for g in self.el]
        self.neg = [self.ix[tuple((-a) % m for a, m in zip(g, mods))] for g in self.el]
        # characters chi_k(x) = exp(2 pi i sum k_j x_j / m_j)
        self.chars = np.array([[np.exp(2j * np.pi * sum(k * x / m for k, x, m in zip(kk, xx, mods))) for xx in self.el]
                               for kk in self.el])
def spectrum(G, S): return tuple(sorted(int(round(sum(G.chars[c, d] for d in S).real)) for c in range(N)))
def adjmask(G, S): return [sum(1 << G.add[x][d] for d in S) for x in range(N)]
def clique_number(adj, comp=False):
    best = 0
    def grow(R, P):
        nonlocal best
        if len(R) > best: best = len(R)
        if len(R) + bin(P).count('1') <= best: return
        while P:
            v = P.bit_length() - 1; P &= ~(1 << v)
            nb = adj[v] if not comp else (~adj[v] & ((1 << N) - 1) & ~(1 << v))
            grow(R + [v], P & nb)
    grow([], (1 << N) - 1)
    return best
def theta(G, S):
    # translation-invariant Lovasz theta for abelian Cayley graphs: f(x) = sum_chi c_chi Re chi(x), c >= 0,
    # c_chi = c_conj(chi) enforced by using Re; f(0) = 1, f = 0 on S; maximize sum_x f(x) = N c_trivial
    R = G.chars.real
    A_eq = [np.ones(N)] + [R[:, d] for d in S]
    b_eq = [1] + [0] * len(S)
    r = linprog(-N * np.eye(N)[0], A_eq=np.array(A_eq, float), b_eq=b_eq, bounds=(0, None), method='highs')
    return round(-r.fun, 6)
def f(a, b):
    s = a + b
    return 0.0 if a <= 0 or b <= 0 else s * math.log2(s) - a * math.log2(a) - b * math.log2(b)
def M_s(adj, s, budget_note):
    best = 0.0; best_U = None
    subs = []
    for U in itertools.combinations(range(1, N), s - 1):
        U = (0,) + U
        E = [(i, j) for i, j in itertools.combinations(U, 2) if adj[i] >> j & 1]
        degmax = max(sum(1 for e in E if v in e) for v in U)
        subs.append((len(E), degmax, U, E))
    subs.sort(key=lambda t: -t[0])
    for ne, degmax, U, E in subs:
        if degmax <= best + 1e-12 or ne == 0: continue      # F_G(p) <= sum_x p_x deg_U(x) <= degmax
        k = len(U); pos = {v: i for i, v in enumerate(U)}
        def neg(z):
            w = np.exp(z - z.max()); p = w / w.sum()
            return -sum(f(p[pos[i]], p[pos[j]]) for i, j in E)
        for z0 in [np.zeros(k), np.random.default_rng(1).normal(0, 0.5, k)]:
            r = minimize(neg, z0, method='Nelder-Mead', options={'xatol': 1e-10, 'fatol': 1e-13, 'maxiter': 6000})
            if -r.fun > best: best, best_U = -r.fun, U
    return best, best_U
classes = collections.defaultdict(list)
for gname, mods in GROUPS.items():
    G = Group(gname, mods)
    orbits = sorted({tuple(sorted({x, G.neg[x]})) for x in range(1, N)})
    for k in range(1, len(orbits) + 1):
        for pick in itertools.combinations(orbits, k):
            S = tuple(sorted(set(itertools.chain(*pick))))
            if len(S) not in DEGS: continue
            spec = spectrum(G, S)
            if spec.count(len(S)) != 1: continue
            classes[(len(S), spec)].append((G, S))
print('connected graphs', sum(len(v) for v in classes.values()), 'spectral classes', len(classes), flush=True)
found = []
for (deg, spec), members in classes.items():
    reps = collections.defaultdict(list)
    for G, S in members:
        adj = adjmask(G, S)
        reps[(clique_number(adj), clique_number(adj, comp=True), theta(G, S))].append((G, S, adj))
    for (om, al, th), lst in reps.items():
        prof = {}
        for G, S, adj in lst:
            s_ = om + 1
            pr = max(sum(1 for i, j in itertools.combinations((0,) + U, 2) if adj[i] >> j & 1)
                     for U in itertools.combinations(range(1, N), s_ - 1))
            prof.setdefault(pr, (G, S, adj))
        if len(prof) < 2: continue
        vals = []
        for pr, (G, S, adj) in sorted(prof.items()):
            m, U = M_s(adj, om + 1, None)
            vals.append(dict(group=G.name, S=[G.el[d] for d in S], max_edges_in_s_set=pr, s=om + 1, M_s=round(m, 6),
                             argmax_support=[G.el[u] for u in U] if U else None, h0_leakage=round(1 - m / deg, 6)))
        rec = dict(degree=deg, spectrum=spec, omega=om, alpha=al, theta=th, graphs=vals)
        print('CLASS', rec, flush=True)
        if len({v['M_s'] for v in vals}) > 1: found.append(rec)
json.dump(dict(order=N, degrees=DEGS, found=found), open(os.path.join(out, f'invariant_search_{N}.json'), 'w'), indent=1, default=str)
print('classes with equal spectrum, omega, alpha, theta but different M_s:', len(found))
