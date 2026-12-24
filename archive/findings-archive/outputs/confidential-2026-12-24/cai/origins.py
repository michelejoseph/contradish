"""Origins of agreement. For every pair of O-to-move states that agree on all current decisions, classify why:
  forever            : behaviourally equivalent (unlabelled bisimulation of the game)
  O-probeable        : not equivalent, and some experiment by O alone (others pass) exposes the difference
  exposed only by others: O alone can never expose it; only another party's act does
and record the depth (number of interactions) of the shortest distinguishing experiment. Exact numpy refinement."""
import numpy as np, sys, json
pre, P, A, L = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4])
NB = 2*P*A + (L-1)*P; N = 1 << NB; s = np.arange(N, dtype=np.int64)
perm = lambda q, a: q*A + a; Gb = lambda a, q: P*A + a*P + q; Sb = lambda k, q: 2*P*A + (k-2)*P + q
def moves(p):
    out = []
    def add(enbit, tb):
        en = (s >> enbit) & 1
        for v in (0, 1):
            t = (s | (1 << tb)) if v else (s & ~(1 << tb)); out.append(np.where(en == 1, t, -1))
    for a in range(A):
        for q in range(P): add(Gb(a, p), perm(q, a))
    for a in range(A):
        for q in range(P): add(Sb(2, p), Gb(a, q))
    for k in range(3, L+1):
        for q in range(P): add(Sb(k, p), Sb(k-1, q))
    for q in range(P): add(Sb(L, p), Sb(L, q))
    out.append(s.copy()); return np.stack(out, 1)
SO = moves(0)
d = s & ((1 << (P*A)) - 1)
def setsig(C, S):
    X = np.where(S >= 0, C[np.maximum(S, 0)], -1); X.sort(1)
    dup = np.zeros_like(X, dtype=bool); dup[:, 1:] = X[:, 1:] == X[:, :-1]; X[dup] = -1; X.sort(1); return X
# O-only experiments: the others always pass, so the game collapses to O's own transition system
c = d.copy(); hist = []
while True:
    hist.append(len(np.unique(c)))
    c2 = np.unique(np.concatenate([c[:, None], setsig(c, SO)], 1), axis=0, return_inverse=True)[1].ravel()
    if len(np.unique(c2)) == hist[-1]: break
    c = c2
OP = c
BU = np.fromfile(f"{pre}.BU", dtype=np.int32)
rounds = np.fromfile(f"{pre}.rounds_BU", dtype=np.int32).reshape(-1, 2*N)[:, 0::2]   # O-nodes, per round
def pairs(C):
    k = np.bincount(np.unique(C, return_inverse=True)[1].ravel()).astype(np.int64); return int((k*(k-1)//2).sum())
def joint(*Cs):
    return np.unique(np.stack(Cs, 1), axis=0, return_inverse=True)[1].ravel()
tot = pairs(d); forever = pairs(BU); same_OP = pairs(OP); same_both = pairs(joint(OP, BU))
res = dict(pairs_agree_now=tot, forever=forever, O_probeable=tot - same_OP,
           exposed_only_by_others=same_OP - same_both, O_only_classes=hist[-1], O_only_rounds=hist,
           BU_refines_Oonly=same_both == forever)
# depth: pairs still together after round r of the full refinement
res["pairs_together_after_round"] = [pairs(r) for r in rounds]
# what do O-unprobeable agreements look like: the share of each raw control bit that differs in such pairs (sampled)
rng = np.random.default_rng(0)
key = joint(d, OP)
order = np.argsort(key, kind="stable"); ks = key[order]
starts = np.flatnonzero(np.r_[True, ks[1:] != ks[:-1]]); ends = np.r_[starts[1:], len(ks)]
diff = np.zeros(NB); m = 0
names = [f"perm[{q}][{a}]" for q in range(P) for a in range(A)] + [f"G{a}∋{q}" for a in range(A) for q in range(P)] + \
        [f"S{k}∋{q}" for k in range(2, L+1) for q in range(P)]
for i in rng.choice(len(starts), size=min(4000, len(starts)), replace=False):
    blk = order[starts[i]:ends[i]]
    if len(blk) < 2: continue
    x, y = rng.choice(blk, 2, replace=False)
    if BU[x] == BU[y]: continue
    v = x ^ y; diff += [(v >> b) & 1 for b in range(NB)]; m += 1
res["unprobeable_pairs_sampled"] = m
res["bit_differs_share"] = {names[b]: round(diff[b] / max(m, 1), 3) for b in range(P*A, NB)}
json.dump(res, open(f"{pre}.origins.json", "w"), indent=1, ensure_ascii=False)
print(json.dumps(res, ensure_ascii=False, indent=0))
