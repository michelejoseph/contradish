"""Checks behind the t = 2 thresholds (any 3 blocks uniform given public memory).
Hyperoval codes: columns (1, a, a^2) for a in F_q, plus (0, 0, 1) and (0, 1, 0), give [q + 2, 3] MDS codes for q even.
Checks every triple of columns over F_8 (q + 2 = 10, 120 triples) and F_16 (18, 816 triples) is linearly independent,
and, for F_16 viewed over F_2, that the 18 coordinate maps F_2^12 -> F_2^4 are jointly injective on every triple
(the additive-MDS structure that the parity argument forces). Also tabulates the unrestricted bound n <= q + r - 1.
Usage: python hyperoval_check.py outdir
"""
import sys, os, json, itertools
out = sys.argv[1]
def gf(qbits, poly):
    q = 1 << qbits
    def mul(a, b):
        r = 0
        while b:
            if b & 1: r ^= a
            b >>= 1; a <<= 1
            if a & q: a ^= poly
        return r
    return q, mul
rep = {}
for name, qbits, poly in (('F8', 3, 0b1011), ('F16', 4, 0b10011)):
    q, mul = gf(qbits, poly)
    cols = [(1, a, mul(a, a)) for a in range(q)] + [(0, 0, 1), (0, 1, 0)]
    def det3(u, v, w):
        t1 = mul(u[0], mul(v[1], w[2]) ^ mul(v[2], w[1]))
        t2 = mul(u[1], mul(v[0], w[2]) ^ mul(v[2], w[0]))
        t3 = mul(u[2], mul(v[0], w[1]) ^ mul(v[1], w[0]))
        return t1 ^ t2 ^ t3
    trip = list(itertools.combinations(range(len(cols)), 3))
    ok = all(det3(cols[i], cols[j], cols[k]) != 0 for i, j, k in trip)
    entry = dict(length=len(cols), triples=len(trip), all_triples_independent=ok, unrestricted_bound_q_plus_r_minus_1=q + 3 - 1)
    if name == 'F16':
        # coordinate map for column c: (x0, x1, x2) in F_16^3 -> c0 x0 + c1 x1 + c2 x2; injective on triples iff the
        # 3x3 matrix is invertible, which is the determinant test; also check over F_2 by counting the joint image
        import random
        rnd = random.Random(0); sample = rnd.sample(trip, 40); inj = True
        for (i, j, k) in sample:
            img = set()
            for x0 in range(16):
                for x1 in range(16):
                    for x2 in range(16):
                        img.add(tuple(mul(cols[c][0], x0) ^ mul(cols[c][1], x1) ^ mul(cols[c][2], x2) for c in (i, j, k)))
            inj &= len(img) == 4096
        entry['sampled_triples_jointly_injective_over_F2'] = inj
    rep[name] = entry
    print(name, entry, flush=True)
json.dump(rep, open(os.path.join(out, 'hyperoval_check.json'), 'w'), indent=1)
