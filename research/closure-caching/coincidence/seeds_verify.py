"""Explicit seed (deterministic-tree) designs, verified exactly with the oracle-only protocol code of
verify_randomized_frontier.py.

 k = 1: six equal seeds (P fixed, seed = (direction v, choice bit for the third vertex)).
 k = 3: ten equal seeds built from the low-entropy design of coin_entropy_search.json (directions with laws 2/5, 2/5,
        1/5 become 4, 4 and 2 seeds; each pair's law on 5-sets is split across those seeds by counts).
        Also the least seed entropy H(U) over couplings of that design's per-pair choices (exhaustive over the order in
        which each pair's outcomes are laid on [0,1), then the common refinement).
For each: every input and every seed, the public transcript and output; posterior support and uniformity per
transcript-tile cell; how many seed occurrences each history gets; exact leakage; private count and depth.
Usage: python seeds_verify.py comp_dir results_dir
"""
import sys, os, json, math, itertools, ast
from fractions import Fraction
comp, out = sys.argv[1], sys.argv[2]
src = open(os.path.join(comp, 'verify_randomized_frontier.py')).read().split('# --- the circuit instance')[0]
g = {'__name__': 'lib'}; argv = sys.argv; sys.argv = ['x', out]
exec(compile(src, 'defs', 'exec'), g); sys.argv = argv
dot, add, Instance, run, solve_leaf, subspaces = g['dot'], g['add'], g['Instance'], g['run'], g['solve_leaf'], g['subspaces']
A = [0, 2, 19, 20, 21, 28, 50, 62]; Cset = [0, 3, 13, 14, 52, 55, 57, 58]
qb = {}; qf = []
for u in [u for u in range(1, 64) if all(dot(u, c) == 0 for c in Cset)]:
    if add(qb, u): qf.append(u)
inst = Instance(6, 3, A, qf)
def evaluate(k, seeds):
    """seeds: list of (prob, P, v, chooser) with chooser(pair) -> S tuple."""
    r = k + 2
    likes = {}; occ = {}
    for x in range(64):
        L = {}
        for si_, (pr, P, v, chooser) in enumerate(seeds):
            z = inst.pi(x)
            # the pair the private stage identifies: inside Z, {z, z+v}
            pair = tuple(sorted((z, z ^ v)))
            S = chooser(pair)
            # index of S among the canonical r-subsets of Z containing the pair (as run() builds them)
            Pperp = [b for b in range(1, 8) if all(dot(b, p_) == 0 for p_ in P)]
            Z = [zz for zz in range(8) if all(dot(b, zz) == dot(b, z) for b in Pperp)]
            others = sorted(set(Z) - set(pair))
            Slist = [tuple(sorted(set(pair) | set(c))) for c in itertools.combinations(others, r - 2)]
            idx = Slist.index(tuple(sorted(S)))
            pub, npriv, forms, _ = run(inst, lambda u: dot(u, x), k, P, v, idx)
            y0, dirs = solve_leaf(inst, forms)
            assert len(dirs) == 1 and inst.tile_of(y0) == inst.tile_of(x) and npriv == k and len(forms) == 5
            tau = (tuple(pub), inst.tile_of(y0)); L[tau] = L.get(tau, 0) + pr
            occ[(tau, x)] = occ.get((tau, x), 0) + 1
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
    return dict(seeds=len(seeds), executions=64 * len(seeds), cells=len(post),
                posterior_sizes=sorted({len(d) for d in post.values()}), all_uniform=all(len(set(d.values())) == 1 for d in post.values()),
                occurrences_per_history=sorted(set(occ.values())), leakage=str(exact / n) if allexact else None)
rep = {}
# k = 1: six seeds
P1 = subspaces(3, 2)[0]
seeds1 = []
for v in sorted(P1 - {0}):
    for bit in (0, 1):
        def ch(pair, P=P1, bit=bit):
            z = pair[0]
            Pperp = [b for b in range(1, 8) if all(dot(b, p_) == 0 for p_ in P)]
            Z = [zz for zz in range(8) if all(dot(b, zz) == dot(b, z) for b in Pperp)]
            others = sorted(set(Z) - set(pair))
            return tuple(sorted(set(pair) | {others[bit]}))
        seeds1.append((Fraction(1, 6), P1, v, ch))
rep['k1_six_seeds'] = evaluate(1, seeds1)
print('k1', rep['k1_six_seeds'], flush=True)
# k = 3: ten seeds from the low-entropy design
D = json.load(open(os.path.join(out, 'coin_entropy_search.json')))['3']['best_solution']
w = {}; p = {}
for key, val in D.items():
    t = ast.literal_eval(key); fr = Fraction(val).limit_denominator(1000)
    if t[0] == 'w': w[(t[1], t[2])] = fr
    elif t[0] == 'p': p[t[1]] = fr
P3 = frozenset(range(8))
seeds3 = []
coupling_H = {}
for v, pv in p.items():
    if pv == 0: continue
    nv = int(pv * 10); assert pv * 10 == nv
    pairs = sorted({e for (e, S) in w if e[0] ^ e[1] == v})
    lists = {}
    for e in pairs:
        lst = []
        for (e2, S), val in sorted(w.items()):
            if e2 == e:
                cnt = val / pv * nv; assert cnt.denominator == 1
                lst += [S] * int(cnt)
        assert len(lst) == nv; lists[e] = lst
    for i in range(nv):
        seeds3.append((Fraction(1, 10), P3, v, (lambda pair, lists=lists, i=i: lists[pair][i])))
    # least-entropy coupling of the per-pair choice laws for this direction (order search, common refinement)
    marg = {e: [(S, val / pv) for (e2, S), val in sorted(w.items()) if e2 == e] for e in pairs}
    best = 9e9
    for perms in itertools.product(*[list(itertools.permutations(marg[e])) for e in pairs]):
        cuts = {Fraction(0), Fraction(1)}
        for perm in perms:
            acc = Fraction(0)
            for S, q in perm: acc += q; cuts.add(acc)
        cs = sorted(cuts); atoms = [b - a for a, b in zip(cs, cs[1:]) if b > a]
        Hc = -sum(float(a) * math.log2(float(a)) for a in atoms)
        best = min(best, Hc)
    coupling_H[v] = (float(pv), best)
rep['k3_ten_seeds'] = evaluate(3, seeds3)
Hp = -sum(pv * math.log2(pv) for pv, _ in coupling_H.values())
rep['k3_design_seed_entropy'] = dict(H_direction=Hp, per_direction_min_coupling=coupling_H,
                                     H_U_min_over_couplings=Hp + sum(pv * h for pv, h in coupling_H.values()),
                                     H_U_ten_equal=math.log2(10))
print('k3', rep['k3_ten_seeds'], rep['k3_design_seed_entropy'], flush=True)
json.dump(rep, open(os.path.join(out, 'seeds_verify.json'), 'w'), indent=1, default=str)
