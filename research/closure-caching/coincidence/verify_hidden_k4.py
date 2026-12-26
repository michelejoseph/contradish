"""Independent verifier for the k = 4 hidden-randomness acquisition algorithm in hidden_randomness_exact.json.

Written separately from the search. It (1) rebuilds the algorithm as an explicit randomized parity decision tree:
two private queries spanning the annihilator of the kernel, one public query drawn with hidden coins, then an
explicit two-query private completion found by brute force for each cell and checked leaf by leaf;
(2) recomputes leakage directly from the pairwise definition: for each tile and each of its 28 pairs {a, b},
I_ab = 1 - sum_tau ((P(tau|a)+P(tau|b))/2) h2(P(tau|a)/(P(tau|a)+P(tau|b))), leakage = mean over tiles and pairs,
in exact arithmetic where h2 is 0 or 1 and in floats otherwise; (3) checks the deterministic frontier value 3/7 at
k = 4 by the same formula on the 6+2 design, as a control.
Usage: python verify_hidden_k4.py results_dir
"""
import sys, os, json, math, itertools
from fractions import Fraction
d = sys.argv[1]
R = json.load(open(os.path.join(d, 'hidden_randomness_exact.json')))['4']
A = [0, 2, 19, 20, 21, 28, 50, 62]; C = [0, 3, 13, 14, 52, 55, 57, 58]
tiles = [[a ^ c for a in A] for c in C]
tid = {x: t for t, T in enumerate(tiles) for x in T}
assert len(tid) == 64
dot = lambda u, x: bin(u & x).count('1') % 2
K = set(R['kernel'])
# annihilator of K: functionals vanishing on K; must be 2-dimensional
ann = [u for u in range(1, 64) if all(dot(u, k) == 0 for k in K)]
assert len(ann) == 3, len(ann)
q1, q2 = ann[0], ann[1]
rep_of = lambda x: min(x ^ k for k in K)
pi = {}
for e in R['design']: pi.setdefault(e['coset_rep'], []).append((e['public_basis'][0], Fraction(e['prob'])))
assert set(pi) == {rep_of(x) for x in range(64)}
assert all(sum(p for _, p in v) == 1 for v in pi.values())
# the private answers (q1.x, q2.x) determine the coset
assert len({(dot(q1, x), dot(q2, x)) for x in range(64)}) == 4
assert all(len({(dot(q1, x), dot(q2, x)) for x in range(64) if rep_of(x) == r}) == 1 for r in pi)
# explicit completion: for each coset r, public u, answer b, find two private queries making all 4 leaves monochromatic
def completion(cell):
    if len({tid[x] for x in cell}) <= 1: return ()
    for a in range(1, 64):
        for b0 in range(1, 64):
            for b1 in range(1, 64):
                ok = True
                for s, bb in ((0, b0), (1, b1)):
                    half = [x for x in cell if dot(a, x) == s]
                    for s2 in (0, 1):
                        if len({tid[x] for x in half if dot(bb, x) == s2}) > 1: ok = False; break
                    if not ok: break
                if ok: return (a, b0, b1)
    return None
nleaves = 0; maxpriv = 0
for r, opts in pi.items():
    W = [x for x in range(64) if rep_of(x) == r]
    for u, p in opts:
        for b in (0, 1):
            cell = [x for x in W if dot(u, x) == b]
            comp = completion(cell); assert comp is not None, (r, u, b)
            maxpriv = max(maxpriv, 2 + (2 if comp else 0)); nleaves += 1
# transcript distributions: tau = (u, b); output E = tile is also seen (condition within tile)
def leak_of(P):  # P[x] = dict tau -> prob
    tot = 0.0; exact = Fraction(0); allexact = True
    for T in tiles:
        for a, b in itertools.combinations(T, 2):
            taus = set(P[a]) | set(P[b]); s = 0.0; sx = Fraction(0)
            for t in taus:
                pa, pb = P[a].get(t, Fraction(0)), P[b].get(t, Fraction(0)); m = (pa + pb) / 2
                if pa == 0 or pb == 0: continue
                if pa == pb: sx += m; s += float(m); continue
                allexact = False; z = float(pa / (pa + pb)); s += float(m) * (-z * math.log2(z) - (1 - z) * math.log2(1 - z))
            tot += 1 - s; exact += 1 - sx
    return tot / 224, (exact / 224 if allexact else None)
P = {x: {} for x in range(64)}
for x in range(64):
    for u, p in pi[rep_of(x)]: P[x][(u, dot(u, x))] = P[x].get((u, dot(u, x)), 0) + p
lf, le = leak_of(P)
# control: deterministic 6+2 split (every x answers the same public parity u0 that splits each tile 6/2)
u0 = next(u for u in range(1, 64) if all(sorted([sum(dot(u, x) for x in T), 8 - sum(dot(u, x) for x in T)]) == [2, 6] for T in tiles))
Pd = {x: {(u0, dot(u0, x)): Fraction(1)} for x in range(64)}
cf, ce = leak_of(Pd)
out = dict(private_per_path=maxpriv, public_per_path=1, leaves_checked=nleaves, leakage_float=lf, leakage_exact=str(le),
           control_6_2_leakage=str(ce), matches_2_7=(le == Fraction(2, 7)), control_matches_3_7=(ce == Fraction(3, 7)))
print(out)
json.dump(out, open(os.path.join(d, 'verify_hidden_k4.json'), 'w'), indent=1)
