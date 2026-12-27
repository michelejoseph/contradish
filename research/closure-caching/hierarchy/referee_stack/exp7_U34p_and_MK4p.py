"""Experiments 7 and 8 (run as inline cells; saved here verbatim in substance for reproducibility).
7: the reported U(3,4)+coloop gap (W1={3,p}, W2={2,3,p}, requests 2 p 0 1 p 3 p 0), its deletion-minimality,
   exhaustive fixed-start search (all 24 nested chains, lengths 1..8), acquisition cost (fixed, lengths 1..7),
   free start (lengths 2..9). Outputs: out_07_U34p_check.txt, out_07b_U34p_more.txt.
8: M(K4)+coloop, ranks (2,3), exhaustive fixed start, both costs, lengths 1..6. Output: out_08_MK4p_fixed.txt."""
import sys, itertools
D = '/mnt/user-data/outputs/pkg2/research/closure-caching/hierarchy/referee_stack'
sys.path.insert(0, D)
import numpy as np, reflib as R, exp3_batch as XB


def exp7():
    M = R.Matroid([R.comp_uniform(3, 4), R.comp_coloop()]); p = 4
    fs = lambda *es: M.closure(sum(1 << e for e in es))
    seq = [2, p, 0, 1, p, 3, p, 0]
    for cost in ['meet', 'join']:
        LDs = [R.layer_data(M, k, cost) for k in (2, 3)]
        for relaxed in [False, True]:
            ND = R.nested_data(LDs, [1, 1], relaxed=relaxed)
            init = [fs(3, p), fs(2, 3, p)]
            print(cost, relaxed, R.nested_opt(ND, seq, init), [R.single_opt(LD, seq, w) for LD, w in zip(LDs, init)],
                  R.nested_opt(ND, seq, None), [R.single_opt(LD, seq, None) for LD in LDs])
    for L in range(1, 9):
        res, ND, _ = XB.gaps_fixed(M, (2, 3), (1, 1), XB.all_seqs(M.n, L), chunk=15000)
        g = np.concatenate([x for _, _, x in res]); print('fixed meet', L, len(g), int((g > 1e-6).sum()))
    for L in range(1, 8):
        res, _, _ = XB.gaps_fixed(M, (2, 3), (1, 1), XB.all_seqs(M.n, L), cost='join')
        g = np.concatenate([x for _, _, x in res]); print('fixed join', L, len(g), int((g > 1e-6).sum()))
    for L in range(2, 10):
        sq = np.vstack([XB.all_seqs(M.n, L, first_fixed=r) for r in (0, p)])
        g = XB.gaps_free(M, (2, 3), (1, 1), sq); print('free meet', L, len(sq), int((g > 1e-6).sum()))


def comp_graphic(nv):
    edges = list(itertools.combinations(range(nv), 2))
    def parts(s):
        if not s:
            yield []; return
        f, rest = s[0], s[1:]
        for P in parts(rest):
            for i in range(len(P)):
                yield P[:i] + [[f] + P[i]] + P[i + 1:]
            yield [[f]] + P
    fl = []
    for P in parts(list(range(nv))):
        blk = {v: i for i, b in enumerate(P) for v in b}
        fl.append((sum(1 << i for i, (a, b) in enumerate(edges) if blk[a] == blk[b]), nv - len(P)))
    return dict(n=len(edges), flats=fl, name=f'M(K{nv})')


def exp8():
    M = R.Matroid([comp_graphic(4), R.comp_coloop()])
    for cost in ['meet', 'join']:
        for L in range(1, 7):
            res, ND, _ = XB.gaps_fixed(M, (2, 3), (1, 1), XB.all_seqs(M.n, L), cost=cost)
            g = np.concatenate([x for _, _, x in res]); print('M(K4)+p', cost, L, len(g), int((g > 1e-6).sum()))


if __name__ == '__main__':
    exp7(); exp8()
