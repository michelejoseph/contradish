"""Identify the affine-circuit construction with classical objects.
Checks:
 (1) every permutation of A is induced by a unique affine map of F_2^6 (|Aut(A)| = 8! = 40320);
 (2) the 105 selected kernels are exactly the spans of the 4 pair-differences of a perfect matching of A;
 (3) the 30 kernels with |L(A)| = 8 (transversal to A) are spans of ... (tested: equal to the 30 extended-Hamming
     [8,4,4] structures: 3-spaces K such that A + K tiles);
 (4) 1_D has algebraic degree 2 and is bent (Walsh values +-8), i.e. D is the set of nonsingular vectors of a
     nondegenerate quadratic form of plus type (28 nonsingular, 35 singular nonzero);
 (5) Cay(F_2^6, D) is strongly regular with parameters (64, 28, 12, 12) (folded halved 8-cube).
Usage: python circuit_classical.py outdir   (reads outdir/selected_obligations.txt)
"""
import sys, os, json, itertools, collections
out = sys.argv[1]
A = [0, 2, 19, 20, 21, 28, 50, 62]
D = sorted({a ^ b for a, b in itertools.combinations(A, 2)})
rep = {}
def rank(vs):
    rows = []
    for v in vs:
        for r in rows: v = min(v, v ^ r)
        if v: rows.append(v)
    return len(rows)
# (1) affine automorphisms: an affine map is determined by images of 7 affinely independent points
base = A[:7]; b0 = base[0]; lin_dom = [b ^ b0 for b in base[1:]]   # 6 independent directions
def solve_linear(dom, img):
    # linear map M with M(dom_i) = img_i; return function on all of F_2^6 via coordinates in basis dom
    basis = list(dom)
    def coords(v):
        # express v in basis by Gaussian elimination on augmented vectors
        rows = [(d, 1 << i) for i, d in enumerate(basis)]
        piv = []
        for d, tag in rows:
            for pd, pt in piv:
                if d ^ pd < d: d ^= pd; tag ^= pt
            if d: piv.append((d, tag))
        t = 0
        for pd, pt in sorted(piv, key=lambda x: -x[0]):
            if v ^ pd < v: v ^= pd; t ^= pt
        assert v == 0
        return t
    def M(v):
        t = coords(v); r = 0
        for i in range(len(basis)):
            if t >> i & 1: r ^= img[i]
        return r
    return M
count = 0
for perm in itertools.permutations(A, 7):
    c0 = perm[0]; M = solve_linear(lin_dom, [p ^ c0 for p in perm[1:]])
    g = lambda x: M(x ^ b0) ^ c0
    if sorted(g(a) for a in A) == sorted(A): count += 1
rep['affine_automorphisms_of_A'] = count
# (2) perfect matchings of A -> spans of their 4 pair differences
def span(gens):
    S = {0}
    for g in gens: S |= {s ^ g for s in S}
    return frozenset(S)
def matchings(pts):
    if not pts: yield []; return
    a = pts[0]
    for i in range(1, len(pts)):
        for rest in matchings(pts[1:i] + pts[i + 1:]): yield [(a, pts[i])] + rest
M_spans = {span([a ^ b for a, b in m]) for m in matchings(A)}
SEL = {frozenset(map(int, l.split())) for l in open(os.path.join(out, 'selected_obligations.txt'))}
rep['perfect_matchings'] = sum(1 for _ in matchings(A))
rep['matching_spans_distinct'] = len(M_spans)
rep['selected_equals_matching_spans'] = (M_spans == SEL)
rep['matching_span_dims'] = sorted({rank(list(s - {0})) for s in M_spans})
# (3) transversal 3-spaces: A + K tiles
subs3 = set()
S2 = {frozenset([0])}
for d in range(1, 4):
    S2 = {frozenset(W | {w ^ v for w in W}) for W in S2 for v in range(64) if v not in W}
trans = [K for K in S2 if len({a ^ k for a in A for k in K}) == 64]
rep['transversal_3_spaces'] = len(trans)
# each transversal K together with ... record how many of the 28 directions and 35 others each contains
rep['transversal_contains_D_elements'] = sorted(collections.Counter(len(K & set(D)) for K in trans).items())
# (4) bent and degree
f = [1 if x in D else 0 for x in range(64)]
walsh = sorted(collections.Counter(sum((-1) ** (f[x] ^ (bin(w & x).count('1') & 1)) for x in range(64)) for w in range(64)).items())
rep['walsh_spectrum_of_1_D'] = walsh
anf = f[:]
for i in range(6):
    for x in range(64):
        if x >> i & 1: anf[x] ^= anf[x ^ (1 << i)]
rep['algebraic_degree_of_1_D'] = max(bin(x).count('1') for x in range(64) if anf[x])
# (5) SRG parameters
Ds = set(D)
lam = {len({d for d in D if (d ^ x) in Ds}) for x in D}
mu = {len({d for d in D if (d ^ x) in Ds}) for x in range(1, 64) if x not in Ds}
rep['srg_lambda_values'] = sorted(lam); rep['srg_mu_values'] = sorted(mu)
for k, v in rep.items(): print(k, ':', v, flush=True)
json.dump(rep, open(os.path.join(out, 'circuit_classical.json'), 'w'), indent=1, default=str)
