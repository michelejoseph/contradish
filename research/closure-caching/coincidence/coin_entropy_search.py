"""Least coin entropy inside the construction's family, with P fixed (the coset Z of P has 2^j points).

A design is a law p on directions v in P minus 0 and, for each pair e = {z, z+v} of Z, a law q_e on the r-subsets S of Z
containing e. With w_e(S) = p_{v(e)} q_e(S), the posterior on S is uniform iff every point of S has the same weighted
degree sum_{e in S, e containing x} w_e(S) (the observer's likelihood of S from x). These are linear constraints in
(w, p, t); the coin entropy given x, H(v) + sum_v p_v H(q_{e(x,v)}), averaged over x, is concave, so its minimum is
at a vertex. Vertices are sampled by LPs with random costs (HiGHS dual simplex); the minimum found is an upper bound
on the family minimum, exact only if the sample hits the minimizing vertex.
Usage: python coin_entropy_search.py outdir
"""
import sys, os, json, itertools, math
import numpy as np
from scipy.optimize import linprog
out = sys.argv[1]
rep = {}
for k, j, trials in ((1, 2, 3000), (3, 3, 3000), (4, 3, 3000)):
    r = k + 2; Z = list(range(2 ** j)); dirs = list(range(1, 2 ** j))
    edges = [(a, b) for a, b in itertools.combinations(Z, 2)]
    Ss = [S for S in itertools.combinations(Z, r)]
    var = {}
    for e in edges:
        for S in Ss:
            if set(e) <= set(S): var[('w', e, S)] = len(var)
    for v in dirs: var[('p', v)] = len(var)
    for S in Ss: var[('t', S)] = len(var)
    nv = len(var); Aeq = []; beq = []
    for S in Ss:
        for x in S:
            row = np.zeros(nv); row[var[('t', S)]] = -1
            for e in edges:
                if x in e and set(e) <= set(S): row[var[('w', e, S)]] += 1
            Aeq.append(row); beq.append(0)
    for e in edges:
        row = np.zeros(nv); row[var[('p', e[0] ^ e[1])]] = -1
        for S in Ss:
            if set(e) <= set(S): row[var[('w', e, S)]] += 1
        Aeq.append(row); beq.append(0)
    row = np.zeros(nv)
    for v in dirs: row[var[('p', v)]] = 1
    Aeq.append(row); beq.append(1)
    Aeq = np.array(Aeq); beq = np.array(beq)
    rng = np.random.default_rng(k)
    best = (9e9, None); best_sol = None
    def entropy(sol):
        p = {v: sol[var[('p', v)]] for v in dirs}
        Hp = -sum(pv * math.log2(pv) for pv in p.values() if pv > 1e-12)
        tot = 0.0
        for x in Z:
            s = Hp
            for v in dirs:
                if p[v] <= 1e-12: continue
                e = tuple(sorted((x, x ^ v)))
                qs = [sol[var[('w', e, S)]] / p[v] for S in Ss if set(e) <= set(S)]
                s += p[v] * -sum(q * math.log2(q) for q in qs if q > 1e-12)
            tot += s / len(Z)
        return tot
    for t in range(trials):
        c = rng.normal(size=nv)
        res = linprog(c, A_eq=Aeq, b_eq=beq, bounds=[(0, None)] * nv, method='highs-ds')
        if res.status != 0: continue
        # each point of S must have positive degree when S is used (support exactly S): enforced by equal degrees t_S;
        # a used S with t_S = 0 cannot occur since its w are 0
        H = entropy(res.x)
        if H < best[0] - 1e-9:
            p = {v: round(float(res.x[var[('p', v)]]), 6) for v in dirs}
            best = (H, p)
            best_sol = {str(kk): float(res.x[ii]) for kk, ii in var.items() if res.x[ii] > 1e-12}
    rep[k] = dict(r=r, Z_size=2 ** j, min_entropy_found_bits=best[0], direction_law=best[1],
                  best_solution=best_sol, construction_entropy_bits=math.log2((2 ** j - 1) * math.comb(2 ** j - 2, r - 2)))
    print(k, rep[k], flush=True)
json.dump(rep, open(os.path.join(out, 'coin_entropy_search.json'), 'w'), indent=1, default=str)
