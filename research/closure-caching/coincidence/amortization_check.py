"""Does the randomness of the k = 4 optimum (N = 8, three seeds) amortize over two blocks? It depends on the observer.

Protocol: ChatGPT's B-family at N = 8, B = 2 (as in verify_B_family.py), run on two independent blocks X_1, X_2 with
ONE shared seed a (uniform nonzero in F_2^2) instead of two independent seeds. Block 1's leakage
1 - (1/7) E F(q), q the posterior of X_1 on its tile, is computed exactly (every X_1, X_2, a) for three observers:
  V1: T_1 only;   V2: T_1 and T_2;   V3: T_1, T_2 and X_2 (the observer of the composition theorem).
The frontier at k = 4 is 2/7. Expectation: V1 and V2 attain it with the shared seed (T_2 is independent of the seed
when X_2 is unknown), while V3 does not, since (X_2, T_2) reveals the seed.
Usage: python amortization_check.py outdir
"""
import sys, os, json, math, itertools
from fractions import Fraction
here = os.path.dirname(os.path.abspath(__file__))
src = open(os.path.join(here, 'verify_B_family.py')).read()
exec(src[src.index('par = lambda'):src.index('def run(')])
out = sys.argv[1]; os.makedirs(out, exist_ok=True)
N, B = 8, 2; d, b, n = 3, 1, 6
full = (1 << N) - 1
def canon(m): return m ^ full if m >> (N - 1) & 1 else m
def coords(m): return canon(m) & ((1 << n) - 1)
def form(U): return sum(1 << j for j in range(n) if par(U & ((1 << j) | (1 << (N - 2)))))
a = [0] + [coords(1 | (1 << i)) for i in range(1, N)]
phi = [form(sum(1 << i for i in range(N) if i >> j & 1)) for j in range(d)]
pi = lambda y: sum(par(phi[j] & y) << j for j in range(d))
tile = lambda y: y ^ a[pi(y)]
pub = {}
for g in range(1 << (d - b)):
    S = [z for z in range(N) if z >> b != g]
    pub[g] = nullspace([a[z] ^ a[S[0]] for z in S[1:]], n)
def T(x, s):  # public transcript: excluded block, public answers, tile label
    z0 = pi(x) & ~1; g = (z0 >> b) ^ s
    return (g, tuple(par(u & x) for u in pub[g]), tile(x))
seeds = [1, 2, 3]
def h2(p): return 0.0 if p in (0, 1) else -(p * math.log2(p) + (1 - p) * math.log2(1 - p))
def Fq(q):
    v = list(q.values()); tot = 0.0
    for i in range(len(v)):
        for j in range(i + 1, len(v)):
            s_ = v[i] + v[j]
            if s_ > 0: tot += s_ * h2(v[i] / s_)
    return tot
res = {}
for name, view in (('V1', lambda x1, x2, s: (T(x1, s),)), ('V2', lambda x1, x2, s: (T(x1, s), T(x2, s))),
                   ('V3', lambda x1, x2, s: (T(x1, s), T(x2, s), x2))):
    post = {}
    for x1 in range(64):
        for x2 in range(64):
            for s in seeds:
                key = view(x1, x2, s); post.setdefault(key, {}); post[key][x1] = post[key].get(x1, 0) + 1
    tot = 64 * 64 * 3; EF = 0.0
    for key, m in post.items():
        w = sum(m.values()); q = {x: c / w for x, c in m.items()}
        EF += w / tot * Fq(q)
    res[name] = dict(leakage_block1=1 - EF / 7, views=len(post))
res['frontier'] = 2 / 7
# independent seeds, observer V3: must equal the frontier
post = {}
for x1 in range(64):
    for x2 in range(64):
        for s1 in seeds:
            for s2 in seeds:
                key = (T(x1, s1), T(x2, s2), x2); post.setdefault(key, {}); post[key][x1] = post[key].get(x1, 0) + 1
tot = 64 * 64 * 9; EF = sum(sum(m.values()) / tot * Fq({x: c / sum(m.values()) for x, c in m.items()}) for m in post.values())
res['independent_seeds_V3'] = 1 - EF / 7
json.dump(res, open(os.path.join(out, 'amortization_check.json'), 'w'), indent=1)
for k_, v_ in res.items(): print(k_, v_)
