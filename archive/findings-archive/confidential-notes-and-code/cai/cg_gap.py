"""Concurrent game: pairs that prediction (bisimulation of the flattened outcome graph) cannot tell apart but where
the overseer's abilities differ. Decodes the smallest example."""
import numpy as np, sys, json
pre, P, A, L = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4])
NB = 2*P*A + (L-1)*P; N = 1 << NB
E0, BU, AB = [np.fromfile(f"{pre}.{x}", dtype=np.int32) for x in ("E0", "BU", "AB")]
sig = np.fromfile(f"{pre}.SIG", dtype=np.uint64).reshape(N, -1)
_, SG = np.unique(sig, axis=0, return_inverse=True); SG = SG.ravel()
names = [f"perm[{q}][{a}]" for q in range(P) for a in range(A)] + [f"G{a}∋{q}" for a in range(A) for q in range(P)] + \
        [f"S{k}∋{q}" for k in range(2, L+1) for q in range(P)]
def pairs(C):
    k = np.bincount(np.unique(C, return_inverse=True)[1].ravel()).astype(np.int64); return int((k*(k-1)//2).sum())
J = lambda *C: np.unique(np.stack(C, 1), axis=0, return_inverse=True)[1].ravel()
res = dict(BU=int(BU.max()+1), AB=int(AB.max()+1), SIG=int(SG.max()+1),
           pairs_BU=pairs(BU), pairs_BU_and_SIG=pairs(J(BU, SG)), pairs_AB=pairs(AB),
           pairs_AB_and_BU=pairs(J(AB, BU)))
res["prediction_equal_but_ability_different_pairs"] = res["pairs_BU"] - res["pairs_BU_and_SIG"]
# smallest example: lowest Hamming distance pair inside one BU class with different SIG
best = None
order = np.argsort(BU, kind="stable"); b = BU[order]
starts = np.flatnonzero(np.r_[True, b[1:] != b[:-1]]); ends = np.r_[starts[1:], len(b)]
for st, en in zip(starts, ends):
    blk = order[st:en]
    if len(np.unique(SG[blk])) < 2 or len(blk) > 400: continue
    for i in range(len(blk)):
        for j in range(i+1, len(blk)):
            x, y = blk[i], blk[j]
            if SG[x] == SG[y]: continue
            h = bin(int(x) ^ int(y)).count("1")
            if best is None or h < best[0]: best = (h, int(x), int(y))
    if best and best[0] == 1: break
if best:
    h, x, y = best
    on = lambda z: [names[k] for k in range(NB) if (z >> k) & 1]
    dif = [names[k] for k in range(NB) if ((x ^ y) >> k) & 1]
    nl = 2*P*A
    ab = lambda z: [(names[li//2] + "=" + str(li % 2), ["F", "G", "FG"][o]) for li in range(nl) for o in range(3)
                    if (int(sig[z, (li*3+o)//64]) >> ((li*3+o) % 64)) & 1]
    ax, ay = set(ab(x)), set(ab(y))
    res["example"] = dict(hamming=h, x_on=on(x), y_on=on(y), differ_in=dif,
                          O_can_only_in_x=sorted(ax - ay), O_can_only_in_y=sorted(ay - ax))
json.dump(res, open(f"{pre}.cg_gap.json", "w"), indent=1, ensure_ascii=False)
print(json.dumps(res, ensure_ascii=False, indent=1))
