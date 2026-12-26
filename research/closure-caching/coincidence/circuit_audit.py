"""Independent audit of the affine-circuit claims (ChatGPT track), reconstructed from the message of 25 Dec 2026.

Reconstruction (no archive was available):
  * evidence x in F_2^6, points encoded as 6-bit integers;
  * a rank-three obligation is a surjective linear map L: F_2^6 -> F_2^3, identified with its kernel K (dim 3);
    there are [6 choose 3]_2 = 1,395 of them;
  * a representation r(x) leaves a posterior support B = r^{-1}(r(x)); obligation L is recoverable with b extra bits
    from that state iff |L(B)| <= 2^b, i.e. B meets at most 2^b cosets of K;
  * nonlinear representation: r(x) = the c in C with x in A + c (needs A + C to tile F_2^6), 3 bits;
  * linear 3-bit representation: r(x) = x mod K' for a 3-dim subspace K'; posterior = coset of K',
    |L(K' + v)| = |K' / (K' meet K)| <= 4  iff  dim(K' meet K) >= 1.
  * the "105 selected obligations" are tested as {K : |L(A)| <= 4} (and = 4).
Checks: A is an affine circuit; A + C tiles; the count 105; the best linear K' supports exactly 81; the largest
posterior support compatible with all selected obligations has 8 points, and what such supports look like; the
number of tilings of F_2^6 by such supports; the fractional covering LP.
Usage: python circuit_audit.py outdir
"""
import sys, os, itertools, json, collections
out = sys.argv[1] if len(sys.argv) > 1 else '.'
os.makedirs(out, exist_ok=True)
N = 64
A = [0, 2, 19, 20, 21, 28, 50, 62]
C = [0, 3, 13, 14, 52, 55, 57, 58]
report = {}

def rank(vs):
    rows = [];
    for v in vs:
        for r in rows:
            v = min(v, v ^ r)
        if v: rows.append(v)
    return len(rows)

def span(gens):
    S = {0}
    for g in gens: S |= {s ^ g for s in S}
    return frozenset(S)

# --- 1. affine circuit: all 8 affinely dependent (XOR of all = 0, even size), every 7 affinely independent
xor_all = 0
for a in A: xor_all ^= a
diffs = lambda S: [s ^ S[0] for s in S[1:]]
seven_indep = all(rank(diffs(list(S))) == 6 for S in itertools.combinations(A, 7))
# minimal dependency: no proper even subset with XOR 0 (an affine dependency over F_2 is an even subset summing to 0)
proper_dep = [S for k in (2, 4, 6) for S in itertools.combinations(A, k) if not (lambda s: s)(eval('^'.join(map(str, S))))]
report['circuit'] = dict(xor_of_all=xor_all, every_7_affinely_independent=seven_indep,
                         proper_even_subsets_summing_to_0=len(proper_dep), affine_rank=rank(diffs(A)))
# --- 2. tiling
sums = sorted(a ^ c for a in A for c in C)
report['tiling'] = dict(all_64_distinct=(sums == list(range(64))))

# --- 3. all 3-dim subspaces of F_2^6
subs = set()
for gens in itertools.combinations(range(1, 64), 3):
    if rank(gens) == 3: subs.add(span(gens))
subs = sorted(subs, key=lambda s: sorted(s))
assert len(subs) == 1395, len(subs)
def coset_label(K):
    reps = {}; lab = [0] * 64
    for x in range(64):
        r = min(x ^ k for k in K); lab[x] = reps.setdefault(r, len(reps))
    return lab
LAB = [coset_label(K) for K in subs]
img = lambda li, B: len({LAB[li][x] for x in B})
sizeA = collections.Counter(img(i, A) for i in range(1395))
report['image_size_of_A_over_all_1395'] = dict(sorted(sizeA.items()))
SEL = [i for i in range(1395) if img(i, A) <= 4]
report['selected_count_le4'] = len(SEL)
report['selected_count_eq4'] = sum(1 for i in range(1395) if img(i, A) == 4)
# translation invariance of the selection (|L(A+v)| = |L(A)|), and that every translate A+c works
report['nonlinear_supports_all_selected'] = all(img(i, [a ^ c for a in A]) <= 4 for i in SEL for c in C)

# --- 4. best linear 3-bit representation
def meets(K1, K2): return len(K1 & K2) > 1
best = collections.Counter()
scores = []
for Kp in subs:
    s = sum(1 for i in SEL if meets(Kp, subs[i])); scores.append(s)
report['linear_best'] = max(scores)
report['linear_score_distribution'] = dict(sorted(collections.Counter(scores).items()))
report['linear_any_supports_all'] = max(scores) == len(SEL)
# also linear representations of other ranks r (posterior = coset of a (6-r)-dim subspace): best count for r = 3..5
def subspaces(d):
    S = set()
    for gens in itertools.combinations(range(1, 64), d):
        if rank(gens) == d: S.add(span(gens))
    return S
lin_by_rank = {}
for r in (3, 4, 5):
    best_r = 0
    for W in subspaces(6 - r):
        best_r = max(best_r, sum(1 for i in SEL if img(i, W) <= 4))
    lin_by_rank[r] = best_r
report['linear_best_by_rank_r_bits'] = lin_by_rank

# --- 5. largest feasible posterior support (hereditary: subsets of feasible sets are feasible; translation-invariant)
masks_sel = [LAB[i] for i in SEL]
def feasible_add(state, x):
    new = []
    for m, lab in zip(state, masks_sel):
        nm = m | (1 << lab[x])
        if bin(nm).count('1') > 4: return None
        new.append(nm)
    return new
maxsets = []; count_by_size = collections.Counter(); best_size = [0]
def dfs(B, state, start):
    count_by_size[len(B)] += 1
    if len(B) > best_size[0]: best_size[0] = len(B); maxsets.clear()
    if len(B) == best_size[0]: maxsets.append(tuple(B))
    for x in range(start, 64):
        ns = feasible_add(state, x)
        if ns is not None: dfs(B + [x], ns, x + 1)
st0 = feasible_add([0] * len(SEL), 0)
dfs([0], st0, 1)                                    # WLOG 0 in B by translation invariance
report['largest_feasible_support'] = best_size[0]
report['feasible_supports_containing_0_by_size'] = dict(sorted(count_by_size.items()))
big = [S for S in maxsets if len(S) == best_size[0]]
report['maximum_supports_containing_0'] = len(big)
def is_affine_circuit(S):
    x = 0
    for s in S: x ^= s
    return len(S) == 8 and x == 0 and all(rank(diffs(list(T))) == 6 for T in itertools.combinations(S, 7))
report['maximum_supports_all_affine_circuits'] = all(is_affine_circuit(S) for S in big)
# all maximum supports (every translate), for tiling counts
allmax = set()
for S in big:
    for v in range(64): allmax.add(frozenset(s ^ v for s in S))
allmax = sorted(allmax, key=sorted)
report['maximum_supports_total'] = len(allmax)

# --- 6. tilings: partitions of F_2^6 into 8 maximum supports (exact cover, unordered)
by_point = collections.defaultdict(list)
for j, S in enumerate(allmax):
    for x in S: by_point[x].append(j)
tilings = []
def cover(used, chosen):
    if used == (1 << 64) - 1: tilings.append(tuple(sorted(chosen))); return
    x = next(i for i in range(64) if not used >> i & 1)
    for j in by_point[x]:
        m = sum(1 << s for s in allmax[j])
        if not used & m: cover(used | m, chosen + [j])
cover(0, [])
report['tilings_by_maximum_supports'] = len(tilings)
transl = sum(1 for T in tilings if all(frozenset(s ^ min(allmax[T[0]]) ^ min(allmax[j]) for s in allmax[T[0]]) == allmax[j]
                                       for j in T))
report['tilings_that_are_translates_of_one_support'] = transl

# --- 7. fractional cover LP: min sum w_S s.t. each point covered >= 1, over all maximum supports
try:
    from scipy.optimize import linprog
    import numpy as np
    M = np.zeros((64, len(allmax)))
    for j, S in enumerate(allmax):
        for x in S: M[x, j] = 1
    res = linprog(np.ones(len(allmax)), A_ub=-M, b_ub=-np.ones(64), bounds=(0, None), method='highs')
    report['fractional_cover_value_max_supports_only'] = round(res.fun, 9)
except Exception as e:
    report['fractional_cover_error'] = repr(e)

for k, v in report.items(): print(k, ':', v, flush=True)
json.dump({k: (v if not isinstance(v, dict) else {str(a): b for a, b in v.items()}) for k, v in report.items()},
          open(os.path.join(out, 'circuit_audit.json'), 'w'), indent=1)
with open(os.path.join(out, 'selected_obligations.txt'), 'w') as fh:
    for i in SEL: fh.write(' '.join(map(str, sorted(subs[i]))) + '\n')
with open(os.path.join(out, 'maximum_supports.txt'), 'w') as fh:
    for S in allmax: fh.write(' '.join(map(str, sorted(S))) + '\n')
