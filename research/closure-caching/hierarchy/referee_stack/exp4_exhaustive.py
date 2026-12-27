"""Experiment 4: exhaustive enumeration of all sequences (and all nested initial chains) in small modular matroids.
Weights (1,...,1) suffice by Proposition 2 of HIERARCHY.md (checked as a lemma: a nested solution with layer
costs a_i >= OPT_i has sum c_i a_i = sum c_i OPT_i for one positive c iff a_i = OPT_i for all i)."""
import sys, time, json
D = '/mnt/user-data/outputs/pkg2/research/closure-caching/hierarchy/referee_stack'
sys.path.insert(0, D)
import numpy as np, reflib as R, exp3_batch as XB

out = []
def log(*a):
    s = ' '.join(str(x) for x in a); print(s, flush=True); out.append(s)

cases = [
    # (name, builder, ranks, max length fixed start, max length free start, orbit representatives of elements)
    ('U(2,3)+U(2,3)', lambda: R.Matroid([R.comp_uniform(2, 3), R.comp_uniform(2, 3)]), (2, 3), 6, 8, [0]),
    ('U(2,3)+U(2,3)', lambda: R.Matroid([R.comp_uniform(2, 3), R.comp_uniform(2, 3)]), (1, 2, 3), 5, 7, [0]),
    ('PG(2,2)+coloop', lambda: R.Matroid([R.comp_pg(3, 2), R.comp_coloop()]), (2, 3), 5, 7, [0, 7]),
    ('PG(2,2)+PG(1,3)', lambda: R.Matroid([R.comp_pg(3, 2), R.comp_pg(2, 3)]), (2, 3), 4, 5, [0, 7]),
    ('PG(2,2)+PG(1,3)', lambda: R.Matroid([R.comp_pg(3, 2), R.comp_pg(2, 3)]), (2, 3, 4), 3, 5, [0, 7]),
]
t0 = time.time()
summary = []
for name, mk, ks, Lfix, Lfree, reps in cases:
    M = mk(); cs = tuple([1] * len(ks))
    for L in range(1, Lfix + 1):
        seqs = XB.all_seqs(M.n, L)
        res, ND, LDs = XB.gaps_fixed(M, ks, cs, seqs)
        allg = np.concatenate([g for _, _, g in res])
        nz = int((np.abs(allg) > 1e-6).sum())
        log(f'{name} ranks {ks} FIXED start: length {L}, {len(ND["chains"])} initial chains x {len(seqs)} sequences '
            f'= {len(allg)} instances, nonzero gap {nz}, min gap {allg.min():.0f}')
        summary.append(dict(m=name, ks=ks, mode='fixed', L=L, n=int(len(allg)), gaps=nz))
    for L in range(2, Lfree + 1):
        # free start: the first request ranges over one representative per automorphism orbit of elements
        seqs = np.vstack([XB.all_seqs(M.n, L, first_fixed=r) for r in reps])
        g = XB.gaps_free(M, ks, cs, seqs)
        nz = int((np.abs(g) > 1e-6).sum())
        log(f'{name} ranks {ks} FREE start: length {L}, {len(seqs)} sequences, nonzero gap {nz}')
        summary.append(dict(m=name, ks=ks, mode='free', L=L, n=int(len(seqs)), gaps=nz))
log('secs', round(time.time() - t0, 1))
open(D + '/out_04_exhaustive.txt', 'w').write('\n'.join(out))
json.dump(summary, open(D + '/out_04_exhaustive.json', 'w'), indent=1)
