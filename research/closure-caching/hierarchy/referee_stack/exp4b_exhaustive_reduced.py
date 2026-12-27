"""Experiment 4b: the PG(2,2)+PG(1,3) part of exp4 with smaller bounds (154 / 357 chain states)."""
import sys, time
D = '/mnt/user-data/outputs/pkg2/research/closure-caching/hierarchy/referee_stack'
sys.path.insert(0, D)
import numpy as np, reflib as R, exp3_batch as XB
out = []
def log(*a):
    s = ' '.join(str(x) for x in a); print(s, flush=True); out.append(s)
    open(D + '/out_04b_exhaustive_reduced.txt', 'w').write('\n'.join(out))
M = R.Matroid([R.comp_pg(3, 2), R.comp_pg(2, 3)]); reps = [0, 7]
for ks, Lfix, Lfree in [((2, 3, 4), 2, 5), ((2, 3), 0, 5)]:
    cs = tuple([1] * len(ks))
    for L in range(1, Lfix + 1):
        seqs = XB.all_seqs(M.n, L)
        res, ND, LDs = XB.gaps_fixed(M, ks, cs, seqs, chunk=2000)
        g = np.concatenate([x for _, _, x in res])
        log(f'PG(2,2)+PG(1,3) ranks {ks} FIXED start: length {L}, {len(ND["chains"])} chains x {len(seqs)} seqs = {len(g)} instances, nonzero gap {int((np.abs(g) > 1e-6).sum())}')
    for L in range(2, Lfree + 1):
        seqs = np.vstack([XB.all_seqs(M.n, L, first_fixed=r) for r in reps])
        g = XB.gaps_free(M, ks, cs, seqs, chunk=2000)
        log(f'PG(2,2)+PG(1,3) ranks {ks} FREE start: length {L}, {len(seqs)} seqs, nonzero gap {int((np.abs(g) > 1e-6).sum())}')
