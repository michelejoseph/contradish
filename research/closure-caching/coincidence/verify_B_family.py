"""Independent oracle-only check of ChatGPT's construction attaining the randomized frontier at k = N - B - 2 with
N/B - 1 equal seeds, and of the likelihood bound that makes that number of seeds least.

Instance (any N = 2^d): F_2^n, n = N - 2, is the space of even subsets of {0..N-1} modulo complement. Coordinates:
bits 0..N-3 of the representative with bit N-1 clear (bit N-2 is then the parity). A = {a_0 = 0, a_i = {0, i}} is an
affine circuit; phi_j(y) = parity |y ∩ M_j|, M_j = {i : bit j of i}, is a linear map onto F_2^d with phi(a_i) = i, and
C = ker phi. Forms are again even subsets U, pairing parity |U ∩ y|.

Protocol (the algorithm sees x only through query answers):
1. Privately query phi_1..phi_{d-1}: gives z0 = phi(x) with bit 0 cleared, so pi(x) is in {z0, z0 + 1}.
2. Blocks are cosets of W = span(e_0..e_{b-1}); h = z0 >> b. Seed a, uniform nonzero in F_2^{d-b}; g = h XOR a.
3. S = {z : z >> b != g} (r = N - B points); D = span of a_z - a_s, z, s in S. Publicly query the reduced basis of
   D-perp (B - 1 forms).
4. Privately complete all measured forms to a basis of w-perp, w = a_z0 + a_{z0+1}. Output the tile of the leaf.
Checks: every query count; total rank n - 1 with kernel {0, w}; the leaf lies in one tile; for each tile checked,
every transcript's posterior is uniform on exactly r points; exact leakage 1 - (k + 1)/(N - 1).
N = 8 and 16: every input. N = 32 and 64: every point of a seeded sample of tiles.
Usage: python verify_B_family.py outdir [tiles_for_N32_and_N64]
"""
import sys, os, json, random, time
from fractions import Fraction
out = sys.argv[1]; os.makedirs(out, exist_ok=True)
T32 = int(sys.argv[2]) if len(sys.argv) > 2 else 64
par = lambda v: bin(v).count('1') & 1
def rank_basis(vecs):
    basis = {}  # pivot -> vector (bit-reduced)
    for v in vecs:
        for p in sorted(basis, reverse=True):
            if v >> p & 1: v ^= basis[p]
        if v:
            p = v.bit_length() - 1
            for q in list(basis):
                if basis[q] >> p & 1: basis[q] ^= v
            basis[p] = v
    return basis
def nullspace(vecs, n):
    """Forms c with parity(c & v) = 0 for all v in vecs, as a reduced basis."""
    B = rank_basis(vecs); piv = sorted(B)
    free = [j for j in range(n) if j not in B]
    res = []
    for f in free:
        c = 1 << f
        for p in piv:
            if B[p] >> f & 1: c |= 1 << p
        res.append(c)
    return sorted(rank_basis(res).values())
def run(N, B, tiles):
    d = N.bit_length() - 1; b = B.bit_length() - 1; n = N - 2; r = N - B; k = r - 2
    full = (1 << N) - 1
    def canon(m): return m ^ full if m >> (N - 1) & 1 else m
    def coords(m): m = canon(m); return m & ((1 << n) - 1)
    def form(Umask):  # coefficient vector of the form parity|U ∩ y| in coordinates (basis e_j = {j, N-2})
        return sum(1 << j for j in range(n) if par(Umask & ((1 << j) | (1 << (N - 2)))))
    a = [0] + [coords((1 << 0) | (1 << i)) for i in range(1, N)]
    phi = [form(sum(1 << i for i in range(N) if i >> j & 1)) for j in range(d)]
    def pi(y): return sum(par(phi[j] & y) << j for j in range(d))
    assert all(pi(a[i]) == i for i in range(N))
    Cpts_basis = nullspace(phi, n)  # C = ker phi, as points
    def tile_of(y): return y ^ a[pi(y)]
    seeds = list(range(1, 1 << (d - b))); cache = {}
    pub = {}
    for g in range(1 << (d - b)):
        S = [z for z in range(N) if z >> b != g]
        D = [a[z] ^ a[S[0]] for z in S[1:]]
        pub[g] = nullspace(D, n)
        assert len(pub[g]) == B - 1 and len(rank_basis(D)) == r - 1
    priv1 = phi[1:]
    def protocol(query, seed):
        ans1 = [query(u) for u in priv1]
        z0 = sum(v << (j + 1) for j, v in enumerate(ans1))
        g = (z0 >> b) ^ seed
        P = pub[g]; ansP = [query(u) for u in P]
        w = a[z0] ^ a[z0 | 1]
        measured = priv1 + P
        assert all(par(u & w) == 0 for u in measured)
        key = (g, z0)
        if key not in cache:  # the completion depends only on the forms measured so far, not on x
            wperp = nullspace([w], n); extra = []
            for u in wperp:
                if len(rank_basis(measured + extra + [u])) > len(rank_basis(measured + extra)): extra.append(u)
            cache[key] = (extra, nullspace(measured + extra, n))
        extra, ker = cache[key]
        ansE = [query(u) for u in extra]
        allf = measured + extra
        assert len(rank_basis(allf)) == n - 1 and len(ker) == 1
        return dict(g=g, pub=tuple(ansP), npriv=len(priv1) + len(extra), npub=len(P), ker=ker,
                    answers=ans1 + ansP + ansE, w=w)
    rng = random.Random(20261225 + N * 100 + B)
    if N <= 16:
        Cpts = [0]
        for v in Cpts_basis: Cpts += [c ^ v for c in Cpts]
        tl = Cpts
    else:
        tl = []
        for _ in range(tiles):
            c = 0
            for v in Cpts_basis:
                if rng.random() < 0.5: c ^= v
            tl.append(c)
    ex = 0; bad = 0; leak = Fraction(0); ntrans = 0
    for c in tl:
        post = {}
        for z in range(N):
            x = a[z] ^ c
            for s in seeds:
                q = lambda u, x=x: par(u & x)
                res = protocol(q, s); ex += 1
                assert res['npriv'] == k and res['npub'] == B - 1 and res['npriv'] + res['npub'] == n - 1
                # leaf: kernel of all forms is {0, w}; both leaf points are in the tile of x
                assert res['ker'] == [res['w']]
                assert tile_of(x) == c and tile_of(x ^ res['w']) == c
                key = (res['g'], res['pub'], c)
                post.setdefault(key, {}); post[key][z] = post[key].get(z, 0) + 1
        for key, m in post.items():
            ntrans += 1
            if len(m) != r or len(set(m.values())) != 1: bad += 1
            tot = sum(m.values()); F = Fraction(len(m) - 1)  # uniform posterior: F = s - 1
            leak += Fraction(tot, len(seeds) * N) * (1 - F / (N - 1))
    leak /= len(tl)
    return dict(N=N, B=B, d=d, b=b, n=n, r=r, k=k, seeds=len(seeds), executions=ex, tiles_checked=len(tl),
                transcripts=ntrans, nonuniform_or_wrong_size=bad, leakage=str(leak),
                frontier=str(1 - Fraction(k + 1, N - 1)), likelihood_bound_atom=str(Fraction(N - r, r)),
                seed_prob=str(Fraction(1, len(seeds))))
res = []
for N, B in ((8, 2), (16, 2), (16, 4), (32, 2), (32, 4), (32, 8), (64, 2), (64, 4), (64, 8), (64, 16)):
    t0 = time.time(); x = run(N, B, T32); x['seconds'] = round(time.time() - t0, 1); res.append(x); print(x, flush=True)
    json.dump(res, open(os.path.join(out, 'verify_B_family.json'), 'w'), indent=1)
print('all ok:', all(x['nonuniform_or_wrong_size'] == 0 and x['leakage'] == x['frontier'] and x['seed_prob'] == x['likelihood_bound_atom'] for x in res))
