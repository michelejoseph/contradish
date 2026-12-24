import numpy as np, sys, json
pre, P, A, L = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4])
NB = 2*P*A + (L-1)*P
ld = lambda x: np.fromfile(f'{pre}.{x}', dtype=np.int32)
E0, BU, BL, RS = ld('E0'), ld('BU'), ld('BL'), ld('RSIG')
N = len(E0)
sig = np.fromfile(f'{pre}.SIG', dtype=np.uint64).reshape(N, -1)
_, SG = np.unique(sig, axis=0, return_inverse=True); SG = SG.ravel()
def n(a): return int(len(np.unique(a)))
def refines(a, b):
    k = a.astype(np.int64) * (int(b.max()) + 1) + b
    return n(k) == n(a)
def join(a, b): return np.unique(a.astype(np.int64) * (int(b.max()) + 1) + b, return_inverse=True)[1].ravel()
names = [f"perm[{q}][{a}]" for q in range(P) for a in range(A)] + [f"G{a}∋{q}" for a in range(A) for q in range(P)] + \
        [f"S{k}∋{q}" for k in range(2, L+1) for q in range(P)]
s = np.arange(N, dtype=np.int64)
def relevance(C):
    out = {}
    for b in range(NB):
        t = s ^ (1 << b)
        out[names[b]] = float((C[s] != C[t]).mean())
    return out
res = dict(states=N, E0=n(E0), BU=n(BU), BL=n(BL), SIG=n(SG), SIG_E0=n(join(SG, E0)), RSIG=n(RS),
           BU_refines_RSIG=refines(BU, RS), RSIG_refines_BU=refines(RS, BU), RSIG_refines_E0=refines(RS, E0),
           BU_refines_SIG=refines(BU, SG), RSIG_refines_SIG=refines(RS, SG))
# strain: pairs equal on current decisions but not behaviourally equivalent
cnt = lambda C: np.bincount(np.unique(C, return_inverse=True)[1].ravel()).astype(np.int64)
pairs = lambda C: int((cnt(C) * (cnt(C) - 1) // 2).sum())
res['pairs_same_E0'] = pairs(E0); res['pairs_same_BU'] = pairs(BU); res['pairs_same_RSIG_and_E0'] = pairs(join(RS, E0))
res['strain_share'] = 1 - res['pairs_same_BU'] / res['pairs_same_E0']
res['relevance_BU'] = relevance(BU); res['relevance_RSIG'] = relevance(RS); res['relevance_SIG'] = relevance(SG)
json.dump(res, open(f'{pre}.analysis.json', 'w'), indent=1, ensure_ascii=False)
for k, v in res.items():
    if isinstance(v, dict): print(k, {a: round(b, 3) for a, b in v.items() if not a.startswith('perm')})
    else: print(k, v)
