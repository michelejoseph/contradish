"""Exact protocol-level check of the low-entropy designs found by coin_entropy_search.py (k = 3 and k = 4, P = the
whole quotient). The design's weights are rationalized (limit_denominator(1000)) and its linear constraints rechecked
exactly; then the protocol of verify_randomized_frontier.py (oracle access only) is run with v drawn from p and S
from q_e, every input and every coin outcome, and the pairwise leakage is computed in exact fractions.
Usage: python verify_low_entropy.py results_dir
"""
import sys, os, json, math, itertools, ast
from fractions import Fraction
here = os.path.dirname(os.path.abspath(__file__))
src = open(os.path.join(here, 'verify_randomized_frontier.py')).read().split('# --- the circuit instance')[0]
d_ = sys.argv[1]
g = {'__name__': 'lib'}; argv = sys.argv; sys.argv = ['x', d_]
exec(compile(src, 'defs', 'exec'), g); sys.argv = argv
dot, add, Instance, run, solve_leaf = g['dot'], g['add'], g['Instance'], g['run'], g['solve_leaf']
A = [0, 2, 19, 20, 21, 28, 50, 62]; Cset = [0, 3, 13, 14, 52, 55, 57, 58]
qb = {}; qf = []
for u in [u for u in range(1, 64) if all(dot(u, c) == 0 for c in Cset)]:
    if add(qb, u): qf.append(u)
inst = Instance(6, 3, A, qf)
D = json.load(open(os.path.join(d_, 'coin_entropy_search.json')))
def h2(p): return 0.0 if p in (0, 1) else -(p * math.log2(p) + (1 - p) * math.log2(1 - p))
rep = {}
for k in ('3', '4'):
    r = int(k) + 2; sol = D[k]['best_solution']
    w = {}; p = {}
    for key, val in sol.items():
        t = ast.literal_eval(key); fr = Fraction(val).limit_denominator(1000)
        if t[0] == 'w': w[(t[1], t[2])] = fr
        elif t[0] == 'p': p[t[1]] = fr
    assert sum(p.values()) == 1
    for (e, S), val in w.items(): assert e[0] ^ e[1] in p
    # exact recheck: sum_S w_e(S) = p_v; equal weighted degrees on each used S
    edges = {e for (e, S) in w}
    okc = all(sum(val for (e2, S), val in w.items() if e2 == e) == p[e[0] ^ e[1]] for e in edges)
    for S in {S for (e, S) in w}:
        degs = {x: sum(val for (e, S2), val in w.items() if S2 == S and x in e) for x in S}
        okc &= len(set(degs.values())) == 1
    P = frozenset(range(8))
    likes = {}
    for x in range(64):
        z = inst.pi(x); L = {}
        for v, pv in p.items():
            if pv == 0: continue
            e = tuple(sorted((z, z ^ v)))
            opts = [(S, val / pv) for (e2, S), val in w.items() if e2 == e and val > 0]
            for S, qS in opts:
                others = sorted(set(range(8)) - set(e))
                Slist = [tuple(sorted(set(e) | set(c))) for c in itertools.combinations(others, r - 2)]
                si = Slist.index(tuple(S))
                pub, npriv, forms, _ = run(inst, lambda u: dot(u, x), int(k), P, v, si)
                y0, dirs = solve_leaf(inst, forms)
                assert len(dirs) == 1 and inst.tile_of(y0) == inst.tile_of(y0 ^ dirs[0]) == inst.tile_of(x)
                assert npriv == int(k) and len(forms) == 5
                tau = (tuple(pub), inst.tile_of(y0)); L[tau] = L.get(tau, 0) + pv * qS
        likes[x] = L
    post = {}
    for x, L in likes.items():
        for tau, pr in L.items(): post.setdefault(tau, {})[x] = pr
    tiles = {}
    for x in range(64): tiles.setdefault(inst.tile_of(x), []).append(x)
    exact = Fraction(0); allexact = True; n = 0
    for T in tiles.values():
        for a, b in itertools.combinations(T, 2):
            sx = Fraction(0)
            for tau in set(likes[a]) | set(likes[b]):
                pa, pb = likes[a].get(tau, 0), likes[b].get(tau, 0)
                if pa and pb:
                    if pa == pb: sx += (pa + pb) / 2
                    else: allexact = False
            exact += 1 - sx; n += 1
    Hc = 0.0
    for x in range(64):
        tot = sum(likes[x].values())
        # coin entropy: law of (v, S) given x
        z = inst.pi(x); hx = 0.0
        for v, pv in p.items():
            if pv == 0: continue
            e = tuple(sorted((z, z ^ v)))
            for (e2, S), val in w.items():
                if e2 == e and val > 0:
                    pr = float(val); hx -= pr * math.log2(pr)
        Hc += hx / 64
    rep[k] = dict(constraints_exact=okc, posterior_sizes=sorted({len(dd) for dd in post.values()}),
                  all_uniform=all(len(set(dd.values())) == 1 for dd in post.values()),
                  leakage_exact=str(exact / n) if allexact else None, coin_entropy_bits=Hc,
                  direction_law={v: str(pv) for v, pv in p.items() if pv}, n_S_used=len({S for (e, S) in w}))
    print(k, rep[k], flush=True)
json.dump(rep, open(os.path.join(d_, 'verify_low_entropy.json'), 'w'), indent=1, default=str)
