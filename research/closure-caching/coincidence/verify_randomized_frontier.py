"""Independent implementation and exact check of ChatGPT's hidden-randomness construction (k = 0..4 on the circuit,
and sampled checks on the d = 4 member of the claimed infinite family).

Written from the protocol description only (the attached verify.py and NOTE.md were not available). The protocol
touches the input only through an oracle q(u) = u.x; it enumerates its own randomness (P, v, S).
  (a) P uniform among j-dim subspaces of the quotient F_2^d (j = ceil(log2 r), r = k + 2);
  (b) public: canonical basis of P-perp in the quotient dual, lifted through pi; the answers give the coset Z;
  (c) v uniform in P minus 0;
  (d) private: j - 1 quotient forms extending P-perp to a basis of v-perp; the answers give the pair {z, z + v};
  (e) S uniform among r-subsets of Z containing the pair;
  (f) D = span of differences of the representatives a_z, z in S;
  (g) public: extend the public forms to a basis of D-perp (canonical greedy);
  (h) private: extend all measured forms to a basis of w-perp, w = a_z + a_{z+v}.
The leaf is solved from forms and answers alone, must lie in one tile, and gives the output.
Checks: per-path counts (public, private, depth), zero error, exact transcript likelihoods, posterior support and
uniformity, exact pairwise leakage, coin entropy H(coins | X) and H(coins | X, transcript).
Usage: python verify_randomized_frontier.py outdir
"""
import sys, os, json, itertools, math, random
from fractions import Fraction
from math import comb
out = sys.argv[1]
def dot(u, x): return bin(u & x).count('1') & 1
def reduce(basis, v):  # basis: dict pivot->vector (pivot = highest bit)
    while v:
        p = v.bit_length() - 1
        if p in basis: v ^= basis[p]
        else: return v
    return 0
def add(basis, v):
    v = reduce(basis, v)
    if v: basis[v.bit_length() - 1] = v; return True
    return False
def span_of(vs):
    S = {0}
    for v in vs:
        if v not in S: S |= {s ^ v for s in S}
    return S
def perp(vecs, n):  # all forms u in F_2^n with u.v = 0 for v in vecs, as a sorted list
    return [u for u in range(2 ** n) if all(dot(u, v) == 0 for v in vecs)]
def subspaces(d, j):
    S = {frozenset([0])}
    for _ in range(j): S = {frozenset(W | {w ^ v for w in W}) for W in S for v in range(2 ** d) if v not in W}
    return sorted(S, key=sorted)
class Instance:
    def __init__(self, n, d, A, qforms):
        self.n, self.d, self.A, self.q = n, d, A, qforms  # qforms: d forms on F_2^n defining pi
        self.pi = lambda x: sum(dot(f, x) << t for t, f in enumerate(qforms))
        self.rep = {self.pi(a): a for a in A}
        assert len(self.rep) == 2 ** d == len(A)
        self.N = len(A)
    def lift(self, beta):  # quotient form beta (on F_2^d) -> form on F_2^n
        u = 0
        for t in range(self.d):
            if beta >> t & 1: u ^= self.q[t]
        return u
    def tile_of(self, x):
        c = x ^ self.rep[self.pi(x)]  # x = a_z + c with c in C
        return c
def run(inst, x_oracle, k, P, v, S_choice_index):
    """Run the protocol once. x_oracle(u) returns u.x. Returns (public list, private count, output tile, leaf)."""
    n, d = inst.n, inst.d
    r = k + 2; j = max(1, math.ceil(math.log2(r)))
    pub = []; priv = []; ans = {}
    basis = {}
    def query(u, public):
        a = x_oracle(u); ans[u] = a
        assert add(basis, u), 'dependent query'
        (pub if public else priv).append((u, a))
    # (b) canonical basis of P-perp (quotient dual), lifted
    Pperp = [b for b in range(1, 2 ** d) if all(dot(b, p) == 0 for p in P)]
    qb = {}
    pub_q = []
    for b in Pperp:
        if add(qb, b): pub_q.append(b)
    for b in pub_q: query(inst.lift(b), True)
    # coset Z from answers
    Z = [z for z in range(2 ** d) if all(dot(b, z) == ans[inst.lift(b)] for b in pub_q)]
    assert len(Z) == 2 ** j
    # (d) private: extend P-perp to a basis of v-perp
    vperp = [b for b in range(1, 2 ** d) if dot(b, v) == 0]
    priv_q = []
    for b in vperp:
        if add(qb, b): priv_q.append(b)
    assert len(priv_q) == j - 1
    for b in priv_q: query(inst.lift(b), False)
    pair_cands = [z for z in Z if all(dot(b, z) == ans[inst.lift(b)] for b in priv_q)]
    assert len(pair_cands) == 2 and pair_cands[0] ^ pair_cands[1] == v
    pair = set(pair_cands)
    # (e) S: r-subset of Z containing the pair, chosen by index among a canonical list
    others = sorted(set(Z) - pair)
    Slist = [tuple(sorted(pair | set(c))) for c in itertools.combinations(others, r - 2)]
    S = Slist[S_choice_index]
    # (f) D
    base = inst.rep[S[0]]
    Dg = [inst.rep[z] ^ base for z in S[1:]]
    Dspan = span_of(Dg)
    assert len(Dspan) == 2 ** (r - 1)
    # (g) public extension to D-perp
    Dperp = perp(Dg, n)
    for (u, _) in pub: assert dot(u, Dg[0]) == 0 or True
    assert all(all(dot(u, g) == 0 for g in Dg) for u, _ in pub), 'initial public forms not in D-perp'
    for u in Dperp:
        if u and reduce(basis, u): query(u, True)
    # (h) private extension to w-perp
    z1, z2 = sorted(pair); w = inst.rep[z1] ^ inst.rep[z2]
    assert all(dot(u, w) == 0 for u in list(dict(pub)) + list(dict(priv))), 'measured forms not in w-perp'
    for u in range(1, 2 ** n):
        if dot(u, w) == 0 and reduce(basis, u): query(u, False)
    # leaf from forms and answers only
    forms = [(u, a) for u, a in pub + priv]
    return pub, len(priv), forms, len(Slist)
def leaf_points(inst, forms):
    # solve u.y = a for all (u, a); small n: Gaussian elimination
    n = inst.n
    rows = []
    for u, a in forms:
        rv = u | (a << n)
        for rr in rows:
            if (rv >> (rr.bit_length() - 1 - 0)) & 1 and False: pass
        rows.append(rv)
    # elimination on n columns
    piv = {}
    for rv in rows:
        for c in range(n - 1, -1, -1):
            if rv >> c & 1:
                if c in piv: rv ^= piv[c]
                else: piv[c] = rv; break
        else:
            assert not (rv >> n & 1), 'inconsistent'
    # back-substitute to particular solution with free vars 0
    y = 0
    for c in sorted(piv):
        rv = piv[c]; val = (rv >> n) & 1
        for c2 in range(c):
            if rv >> c2 & 1: val ^= (y >> c2) & 1
        if val: y |= 1 << c
    free = [c for c in range(n) if c not in piv]
    # kernel vectors
    ker = []
    for f in free:
        vct = 1 << f
        for c in sorted(piv):
            rv = piv[c]; val = 0
            for c2 in range(c):
                if rv >> c2 & 1: val ^= (vct >> c2) & 1
            if rv >> f & 1 and f > c: pass
        ker.append(f)
    # simpler: enumerate leaf as y + span(kernel) computed directly by brute force on the kernel of forms
    K = [t for t in range(2 ** n) if all(dot(u, t) == 0 for u, _ in forms)] if n <= 8 else None
    return y, K
def solve_leaf(inst, forms):
    """Return the leaf as (y0, direction) with direction a list; uses only forms and answers."""
    n = inst.n
    piv = {}
    for u, a in forms:
        rv = u | (a << n)
        for c in range(n - 1, -1, -1):
            if rv >> c & 1:
                if c in piv: rv ^= piv[c]
                else: piv[c] = rv; break
        else:
            assert not (rv >> n & 1)
    # full reduction
    for c in sorted(piv, reverse=True):
        for c2 in piv:
            if c2 != c and piv[c2] >> c & 1: piv[c2] ^= piv[c]
    free = [c for c in range(n) if c not in piv]
    y0 = 0
    for c, rv in piv.items():
        if rv >> n & 1: y0 |= 1 << c
    dirs = []
    for f in free:
        vct = 1 << f
        for c, rv in piv.items():
            if rv >> f & 1: vct |= 1 << c
        dirs.append(vct)
    return y0, dirs
def exhaustive(inst, k, inputs=None, restrict_P=None):
    n, d = inst.n, inst.d
    r = k + 2; j = max(1, math.ceil(math.log2(r)))
    Ps = subspaces(d, j)
    likes = {}  # x -> {tau: prob}
    coin_given = {}
    stats = dict(paths=0, max_private=0, min_private=99, depth=set(), public=set(), zero_error=True)
    xs = inputs if inputs is not None else range(2 ** n)
    for x in xs:
        orac = lambda u, x=x: dot(u, x)
        L = {}; joint = {}
        for P in Ps:
            if restrict_P is not None and P not in restrict_P: continue
            pP = Fraction(1, len(Ps))
            for v in sorted(P - {0}):
                pv = Fraction(1, 2 ** j - 1)
                # number of S choices is fixed: comb(2^j - 2, r - 2)
                nS = comb(2 ** j - 2, r - 2)
                for si in range(nS):
                    pub, npriv, forms, nS2 = run(inst, orac, k, P, v, si)
                    assert nS2 == nS
                    y0, dirs = solve_leaf(inst, forms)
                    pts = [y0] + [y0 ^ dd for dd in dirs] if len(dirs) == 1 else None
                    ok = pts is not None and len({inst.tile_of(p) for p in pts}) == 1 and x in pts
                    stats['zero_error'] &= ok
                    tile = inst.tile_of(y0)
                    tau = (tuple(pub), tile)
                    pr = pP * pv * Fraction(1, nS)
                    L[tau] = L.get(tau, 0) + pr
                    joint[(tau, (tuple(sorted(P)), v, si))] = pr
                    stats['paths'] += 1; stats['max_private'] = max(stats['max_private'], npriv)
                    stats['min_private'] = min(stats['min_private'], npriv)
                    stats['depth'].add(len(forms)); stats['public'].add(len(pub))
        likes[x] = L; coin_given[x] = joint
    return likes, coin_given, stats, len(Ps) * (2 ** j - 1) * comb(2 ** j - 2, r - 2)
def h2(p): return 0.0 if p in (0, 1) else -(p * math.log2(p) + (1 - p) * math.log2(1 - p))
# --- the circuit instance
A = [0, 2, 19, 20, 21, 28, 50, 62]; Cset = [0, 3, 13, 14, 52, 55, 57, 58]
Cperp = [u for u in range(1, 64) if all(dot(u, c) == 0 for c in Cset)]
qb = {}; qforms = []
for u in Cperp:
    if add(qb, u): qforms.append(u)
assert len(qforms) == 3
inst = Instance(6, 3, A, qforms)
assert sorted(inst.tile_of(x) for x in range(64)) == sorted(c for c in Cset for _ in range(8))
rep = {'circuit': {}}
for k in range(0, 5):
    likes, coins, stats, nchoices = exhaustive(inst, k)
    tiles = {}
    for x in range(64): tiles.setdefault(inst.tile_of(x), []).append(x)
    # posteriors
    post = {}
    for x, L in likes.items():
        for tau, p in L.items(): post.setdefault(tau, {})[x] = p
    supp = sorted({len(dd) for dd in post.values()}); uni = all(len(set(dd.values())) == 1 for dd in post.values())
    # pairwise leakage
    tot = 0.0; exact = Fraction(0); allexact = True; npairs = 0
    for T in tiles.values():
        for a, b in itertools.combinations(T, 2):
            s = 0.0; sx = Fraction(0)
            for tau in set(likes[a]) | set(likes[b]):
                pa, pb = likes[a].get(tau, Fraction(0)), likes[b].get(tau, Fraction(0))
                if pa == 0 or pb == 0: continue
                m = (pa + pb) / 2
                if pa == pb: sx += m; s += float(m)
                else: allexact = False; s += float(m) * h2(float(pa / (pa + pb)))
            tot += 1 - s; exact += 1 - sx; npairs += 1
    # coin entropy given X and given (X, tau)
    Hc = math.log2(nchoices)
    Hc_given = 0.0
    for x in range(64):
        byt = {}
        for (tau, c), p in coins[x].items(): byt.setdefault(tau, []).append(p)
        for ps in byt.values():
            m = sum(ps)
            Hc_given += float(m) / 64 * -sum(float(p / m) * math.log2(float(p / m)) for p in ps)
    rep['circuit'][k] = dict(choices_per_input=nchoices, executions=stats['paths'], transcripts_tile=len(post),
                             posterior_support_sizes=supp, all_uniform=uni,
                             leakage_exact=str(exact / npairs) if allexact else None, leakage_float=tot / npairs,
                             target=str(1 - Fraction(k + 1, 7)), private_per_path=[stats['min_private'], stats['max_private']],
                             public_per_path=sorted(stats['public']), depth=sorted(stats['depth']), zero_error=stats['zero_error'],
                             coin_entropy_bits=Hc, coin_entropy_given_x_and_transcript_bits=Hc_given)
    print('circuit', k, rep['circuit'][k], flush=True)
# --- d = 4 member: n = 14, A = {0, e_1..e_14, s}, pi(e_i) = the 14 nonzero vectors of F_2^4 other than m
n, d = 14, 4
m_missing = 15
cols = [c for c in range(1, 16) if c != m_missing]
A4 = [0] + [1 << i for i in range(n)] + [(1 << n) - 1]
q4 = [sum(((cols[i] >> t) & 1) << i for i in range(n)) for t in range(d)]
inst4 = Instance(n, d, A4, q4)
xor = 0
for a in A4: xor ^= a
def rk(vs):
    b = {}
    return sum(add(b, v) for v in vs)
fam = dict(sum_zero=(xor == 0), every_15_affinely_independent=all(rk([a ^ S[0] for a in S[1:]]) == 14 for S in itertools.combinations(A4, 15)),
           pi_bijective_on_A=(len(inst4.rep) == 16))
rep['family_d4'] = {'instance': fam, 'k': {}}
print('family', fam, flush=True)
rng = random.Random(0)
for k, samples in ((1, 12), (3, 6), (6, 6), (12, 1)):
    r = k + 2; j = max(1, math.ceil(math.log2(r))); Ps = subspaces(d, j)
    res = []
    for _ in range(samples):
        x = rng.randrange(2 ** n); P = rng.choice(Ps); v = rng.choice(sorted(P - {0})); si = rng.randrange(comb(2 ** j - 2, r - 2))
        pub, npriv, forms, _ = run(inst4, lambda u: dot(u, x), k, P, v, si)
        y0, dirs = solve_leaf(inst4, forms); tile = inst4.tile_of(y0)
        tau = (tuple(pub), tile)
        # likelihood of tau for every point of x's tile; P is fixed by tau's first public forms (canonical basis of
        # P-perp), so only that P can produce tau
        T = [inst4.rep[z] ^ tile for z in range(16)]
        lik = {}
        for y in T:
            Ly = Fraction(0)
            for v2 in sorted(P - {0}):
                for s2 in range(comb(2 ** j - 2, r - 2)):
                    pub2, _, forms2, _ = run(inst4, lambda u, y=y: dot(u, y), k, P, v2, s2)
                    y02, _ = solve_leaf(inst4, forms2)
                    if tuple(pub2) == tau[0] and inst4.tile_of(y02) == tile:
                        Ly += Fraction(1, len(Ps)) * Fraction(1, 2 ** j - 1) * Fraction(1, comb(2 ** j - 2, r - 2))
            if Ly: lik[y] = Ly
        res.append(dict(private=npriv, depth=len(forms), support=len(lik), uniform=len(set(lik.values())) == 1, x_in_support=x in lik))
    ok = all(rr['support'] == r and rr['uniform'] and rr['x_in_support'] and rr['private'] == k and rr['depth'] == n - 1 for rr in res)
    rep['family_d4']['k'][k] = dict(samples=res, all_ok=ok, predicted_leakage=str(1 - Fraction(k + 1, 15)))
    print('family k', k, ok, flush=True)
json.dump(rep, open(os.path.join(out, 'verify_randomized_frontier.json'), 'w'), indent=1, default=str)
print(json.dumps({kk: {k2: {k3: v3 for k3, v3 in v2.items() if k3 != 'samples'} for k2, v2 in vv.items()} if isinstance(vv, dict) else vv
                  for kk, vv in rep.items()}, indent=1, default=str))
