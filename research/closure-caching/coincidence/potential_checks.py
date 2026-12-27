"""What must a potential for the rectangular game see? (CERTIFICATES.md section 4)

On the 512-state cell F_2^5, (3,4,5) > (4,5) > (5), outer coordinates are x = (x1, x2, x3), each x_m in F_2^2 (an
F_2-vector of the two free coordinates). For a set A0 of outer states, and c in F_2^3 \\ {0}, the form c.x takes
some number of distinct values on A0. Exact rectangular values L(A, t) are computed for many A = A0 x Omega_1 x Omega_2
with |A0| fixed, and three candidate signatures are tested for whether they determine the whole frontier t -> L(A, t):
  S0: factor sizes only;
  S1: which forms are constant on A0;
  S2: the number of distinct values of every form on A0 (a translation-invariant "alphabet profile").
A signature that does not determine L cannot be the basis of a potential (two rectangles with the same signature and
different values would contradict any Phi(signature) with Phi = L on reachable rectangles).
Usage: python potential_checks.py out.csv
"""
import os, sys, csv, math, itertools, random, runpy
from functools import lru_cache
here = os.path.dirname(os.path.abspath(__file__))
RC = runpy.run_path(os.path.join(here, 'rect_checks.py'), run_name='lib')
n, q, profs = 5, 2, ((3, 4, 5), (4, 5), (5,))
sizes, rects, checked, rows, sub = RC['factors'](n, q, profs)
H = len(sizes)
QS = [tuple(int(s[::-1], 2) for s in r) for r in rects]
J0 = profs[0]
free0 = [len([c for c in range(j - 1) if (c + 1) not in J0]) for j in J0]
pts0 = list(itertools.product(*[list(itertools.product(range(q), repeat=f)) for f in free0]))
X = [tuple(int(''.join(map(str, xm)), 2) for xm in x) for x in pts0]      # x_m as 2-bit integers
FULL = tuple((1 << s) - 1 for s in sizes)

@lru_cache(maxsize=None)
def Lval(A, t):
    p = math.prod(bin(a).count('1') for a in A)
    if t == 0 or p == 1: return p
    best = Lval(A, t - 1)
    for Qr in QS:
        resps = []
        y = tuple(a & b for a, b in zip(A, Qr))
        if all(y): resps.append(y)
        for f in range(H):
            d = list(A); d[f] = A[f] & ~Qr[f]
            if d[f]: resps.append(tuple(d))
        if any(r == A for r in resps) or not resps: continue
        v = max(Lval(r, t - 1) for r in resps)
        if v < best: best = v
        if best == 1: break
    return best

def forms_profile(S):
    prof = []
    for c in itertools.product(range(2), repeat=3):
        if not any(c): continue
        vals = {X[i][0] * c[0] ^ X[i][1] * c[1] ^ X[i][2] * c[2] if False else
                ((X[i][0] if c[0] else 0) ^ (X[i][1] if c[1] else 0) ^ (X[i][2] if c[2] else 0)) for i in S}
        prof.append(len(vals))
    return tuple(prof)

random.seed(7)
rowsout = []
for size in (2, 3, 4, 6):            # |A0| = 8 dropped: too slow in Python, no new information
    samples = set()
    # structured: affine-like sets and random sets
    while len(samples) < 220:
        samples.add(tuple(sorted(random.sample(range(sizes[0]), size))))
    T = 7
    data = []
    for S in samples:
        A0 = sum(1 << i for i in S)
        fr = tuple(Lval((A0,) + FULL[1:], t) for t in range(T + 1))
        prof = forms_profile(S)
        data.append((S, prof, tuple(p == 1 for p in prof), fr))
    for name, key in (('S0 sizes', lambda d: 0), ('S1 constant forms', lambda d: d[2]), ('S2 alphabet profile', lambda d: d[1])):
        groups = {}
        for d in data: groups.setdefault(key(d), set()).add(d[3])
        conflicts = [(k, v) for k, v in groups.items() if len(v) > 1]
        ex = ''
        if conflicts:
            k, v = conflicts[0]; v = sorted(v)
            ex = f'example signature {k}: frontiers {v[0]} and {v[-1]}'
        rowsout.append((size, name, len(data), len(groups), len(conflicts), ex))
        print(rowsout[-1], flush=True)
with open(sys.argv[1], 'w', newline='') as fh:
    w = csv.writer(fh); w.writerow(['|A0|', 'signature', 'sets', 'signature classes', 'classes with conflicting frontiers', 'example'])
    w.writerows(rowsout)
