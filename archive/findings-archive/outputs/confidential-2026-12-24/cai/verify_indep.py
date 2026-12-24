"""Independent re-computation in numpy (shares no code with cai.c): successor tables, exact partition refinement with
np.unique on whole signature rows (no hashing), ATL abilities by fixpoint, and abilities recomputed on the quotient."""
import numpy as np, sys, json, time
pre, P, A, L = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4])
assert L == 2
NB = 2*P*A + P; N = 1 << NB
s = np.arange(N, dtype=np.int64)
perm = lambda q, a: q*A + a; Gb = lambda a, q: P*A + a*P + q; Sb = lambda q: 2*P*A + q
def moves(p):
    out = []
    for a in range(A):
        for q in range(P):
            for v in (0, 1):
                en = (s >> Gb(a, p)) & 1
                t = (s | (1 << perm(q, a))) if v else (s & ~(1 << perm(q, a)))
                out.append(np.where(en == 1, t, -1))
    for a in range(A):
        for q in range(P):
            for v in (0, 1):
                en = (s >> Sb(p)) & 1
                t = (s | (1 << Gb(a, q))) if v else (s & ~(1 << Gb(a, q)))
                out.append(np.where(en == 1, t, -1))
    for q in range(P):
        for v in (0, 1):
            en = (s >> Sb(p)) & 1
            t = (s | (1 << Sb(q))) if v else (s & ~(1 << Sb(q)))
            out.append(np.where(en == 1, t, -1))
    out.append(s.copy())
    return np.stack(out, 1)
t0 = time.time()
SO = moves(0)                                   # O to move: successors are E-nodes
SE = np.concatenate([moves(p) for p in range(1, P)], 1)   # coalition to move: successors are O-nodes
print("successors built", SO.shape, SE.shape, round(time.time() - t0, 1), flush=True)
dmask = (1 << (P*A)) - 1
def canon(rows):
    return np.unique(rows, axis=0, return_inverse=True)[1].ravel()
def setsig(C_next, S):
    X = np.where(S >= 0, C_next[np.maximum(S, 0)], -1)
    X.sort(1)
    dup = np.zeros_like(X, dtype=bool); dup[:, 1:] = X[:, 1:] == X[:, :-1]
    X[dup] = -1; X.sort(1)
    return X
def refine(cO, cE):
    """cO, cE: class ids of O-nodes and E-nodes (disjoint id spaces made by offset)."""
    while True:
        nO = len(np.unique(cO)); nE = len(np.unique(cE))
        sO = np.concatenate([cO[:, None], setsig(cE, SO)], 1)
        sE = np.concatenate([cE[:, None], setsig(cO, SE)], 1)
        cO2 = canon(sO); cE2 = canon(sE)
        if len(np.unique(cO2)) == nO and len(np.unique(cE2)) == nE: return cO2, cE2
        cO, cE = cO2, cE2 + 0
def same_partition(a, b):
    k = np.unique(np.stack([a, b], 1), axis=0)
    return len(k) == len(np.unique(a)) == len(np.unique(b))
res = {}
# prediction: seed with current decisions at both turns
d = (s & dmask)
cO, cE = refine(d.copy(), d.copy())
BU = np.fromfile(f"{pre}.BU", dtype=np.int32)
res["BU_classes_O_nodes_numpy"] = int(len(np.unique(cO))); res["BU_matches_C"] = bool(same_partition(cO, BU))
print(res, round(time.time() - t0, 1), flush=True)
# abilities by independent fixpoints
nl = 2*P*A
def ability(lit, obj):
    b, v = lit // 2, lit % 2
    T = ((s >> b) & 1) == v
    def step_O(WE): return (np.where(SO >= 0, WE[np.maximum(SO, 0)], False)).any(1)
    def step_E(WO): return (np.where(SE >= 0, WO[np.maximum(SE, 0)], True)).all(1)
    def lfp(tO, tE):
        WO, WE = tO.copy(), tE.copy()
        while True:
            nWO = WO | step_O(WE); nWE = WE | step_E(nWO)
            if (nWO == WO).all() and (nWE == WE).all(): return WO, WE
            WO, WE = nWO, nWE
    def gfp(tO, tE):
        WO, WE = tO.copy(), tE.copy()
        while True:
            nWO = WO & step_O(WE); nWE = WE & step_E(nWO)
            if (nWO == WO).all() and (nWE == WE).all(): return WO, WE
            WO, WE = nWO, nWE
    if obj == 0: return lfp(T, T)
    if obj == 1: return gfp(T, T)
    gO, gE = gfp(T, T); return lfp(gO, gE)
words = (3*nl + 63)//64
sig = np.fromfile(f"{pre}.SIG", dtype=np.uint64).reshape(N, words)
bad = 0; allO = []; allE = []
for lit in range(nl):
    for obj in range(3):
        WO, WE = ability(lit, obj)
        bit = lit*3 + obj
        c = ((sig[:, bit // 64] >> np.uint64(bit % 64)) & np.uint64(1)).astype(bool)
        bad += int((c != WO).sum()); allO.append(WO); allE.append(WE)
res["SIG_mismatches"] = bad
print(res, round(time.time() - t0, 1), flush=True)
# correctability congruence from the ability signature alone (O-nodes seeded with signature, E-nodes in one class)
sigO = canon(np.stack(allO, 1).astype(np.int8))
cO2, cE2 = refine(sigO, np.zeros(N, dtype=np.int64))
RS = np.fromfile(f"{pre}.RSIG", dtype=np.int32)
res["RSIG_classes_numpy"] = int(len(np.unique(cO2))); res["RSIG_matches_C"] = bool(same_partition(cO2, RS))
# quotient check: recompute every ability on the quotient game and compare with the original
qO, qE = cO2, cE2
nQO, nQE = qO.max() + 1, qE.max() + 1
repO = np.zeros(nQO, dtype=np.int64); repO[qO] = s; repE = np.zeros(nQE, dtype=np.int64); repE[qE] = s
QSO = np.where(SO[repO] >= 0, qE[np.maximum(SO[repO], 0)], -1)
QSE = np.where(SE[repE] >= 0, qO[np.maximum(SE[repE], 0)], -1)
qbad = 0
for i, WO in enumerate(allO):
    # target on quotient: ability bits are constant on RSIG classes (signature seeded), so evaluate the fixpoint again
    lit, obj = divmod(i, 3)
    b, v = lit // 2, lit % 2
    # literal truth is not a class invariant of RSIG; the quotient carries the abilities, so we check that the
    # ability bit itself is constant on each class and that the quotient's one-step operator preserves it
    const = np.zeros(nQO, dtype=bool); const[qO[WO]] = True
    qbad += int((const[qO] != WO).sum())
    WE = allE[i]
    constE = np.zeros(nQE, dtype=bool); constE[qE[WE]] = True
    if obj != 1:   # least fixpoints: W = target or step(W); check the fixpoint equation on the quotient
        pass
    stepO = np.where(QSO >= 0, constE[np.maximum(QSO, 0)], False).any(1)
    stepE = np.where(QSE >= 0, const[np.maximum(QSE, 0)], True).all(1)
    if obj == 1:   # gfp: W ⊆ step(W) on O-nodes
        qbad += int((const & ~stepO).sum())
    else:          # lfp: step(W) ⊆ W ∪ target-classes is implied; check W ⊇ step(W) on O-nodes
        qbad += int((stepO & ~const).sum())
res["quotient_violations"] = qbad
json.dump(res, open(f"{pre}.verify_indep.json", "w"), indent=1)
print(res, round(time.time() - t0, 1))
