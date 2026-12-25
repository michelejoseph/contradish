"""Batch (vectorized over many sequences) exact DPs, for exhaustive enumeration."""
import sys, itertools
D = '/mnt/user-data/outputs/pkg2/research/closure-caching/hierarchy/referee_stack'
sys.path.insert(0, D)
import numpy as np
import reflib as R


def batch_dp(C, okmat, seqs, V0):
    """C: (S,S) closed cost; okmat: (E,S) bool, state contains element; seqs: (B,L) int array;
    V0: (S,) or (B,S) initial values BEFORE the first request (first request also allows a move)."""
    B = seqs.shape[0]
    V = np.broadcast_to(V0, (B, C.shape[0])).astype(np.float32).copy()
    Cf = C.astype(np.float32)
    for t in range(seqs.shape[1]):
        V = (V[:, :, None] + Cf[None, :, :]).min(1)
        V[~okmat[seqs[:, t]]] = np.inf
    return V.min(1)


def batch_dp_free(C, okmat, seqs, start_cost):
    """free start: first state any state containing x_1, at cost start_cost; then moves."""
    B = seqs.shape[0]
    V = np.full((B, C.shape[0]), start_cost, dtype=np.float32)
    V[~okmat[seqs[:, 0]]] = np.inf
    Cf = C.astype(np.float32)
    for t in range(1, seqs.shape[1]):
        V = (V[:, :, None] + Cf[None, :, :]).min(1)
        V[~okmat[seqs[:, t]]] = np.inf
    return V.min(1)


def setup(M, ks, cs, cost='meet', relaxed=False):
    LDs = [R.layer_data(M, k, cost) for k in ks]
    ND = R.nested_data(LDs, cs, relaxed=relaxed)
    assert ND['closed']
    E = M.n
    ok_layers = [np.array([[(f >> e) & 1 for f in LD['flats']] for e in range(E)], bool) for LD in LDs]
    bottom = np.array([ch[0] for ch in ND['chains']])
    ok_nest = ok_layers[0][:, bottom]
    return LDs, ND, ok_layers, ok_nest


def all_seqs(E, L, first_fixed=None):
    if first_fixed is None:
        return np.array(list(itertools.product(range(E), repeat=L)), dtype=np.int64)
    rest = np.array(list(itertools.product(range(E), repeat=L - 1)), dtype=np.int64).reshape(-1, L - 1)
    return np.hstack([np.full((rest.shape[0], 1), first_fixed, dtype=np.int64), rest])


def gaps_fixed(M, ks, cs, seqs, chunk=20000, cost='meet', relaxed=False, starts=None):
    """For every nested initial chain (or those given) and every sequence: nested - sum c_i OPT_i."""
    LDs, ND, okL, okN = setup(M, ks, cs, cost, relaxed)
    res = []
    chains = ND['chains'] if starts is None else starts
    for ch in chains:
        ci = ND['cpos'][ch]
        V0 = np.full(len(ND['chains']), np.inf); V0[ci] = 0
        for s in range(0, len(seqs), chunk):
            sq = seqs[s:s + chunk]
            nest = batch_dp(ND['C'], okN, sq, V0)
            tot = np.zeros(len(sq))
            for l, LD in enumerate(LDs):
                v0 = np.full(len(LD['flats']), np.inf); v0[ch[l]] = 0
                tot += cs[l] * batch_dp(LD['closed'], okL[l], sq, v0)
            res.append((ch, s, nest - tot))
    return res, ND, LDs


def gaps_free(M, ks, cs, seqs, chunk=20000, cost='meet', relaxed=False):
    LDs, ND, okL, okN = setup(M, ks, cs, cost, relaxed)
    out = []
    for s in range(0, len(seqs), chunk):
        sq = seqs[s:s + chunk]
        nest = batch_dp_free(ND['C'], okN, sq, sum(c * k for c, k in zip(cs, ks)))
        tot = np.zeros(len(sq))
        for l, LD in enumerate(LDs):
            tot += cs[l] * batch_dp_free(LD['closed'], okL[l], sq, ks[l])
        out.append(nest - tot)
    return np.concatenate(out)
