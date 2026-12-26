"""How often does containment dominance settle mixed queries away from the root? (CONSOLIDATION.md section 4)

Lemma (Proposition 4.1 of CERTIFICATES.md, containment form; also cai_threshold_pruning): let Q be a mixed query at
rectangle A whose lowest cut factor f has an unmixed truncation with the same split. If a game automorphism sigma
fixes the other factors' sets and maps A^{+f} into A^{-f}, then the adversary loses nothing by answering "no on f",
so Q is no better than its truncation. (Proof: V(A,t) <= max(V(A^{+f}), V(A^{-f})) = V(A^{-f}) by monotonicity.)
For the 512-state cell, with sigma ranging over the 64 translations of the outer factor (identity on inner factors),
count over all rectangles reachable from the root in <= DEPTH answers: mixed queries whose lowest cut factor is the
outer one (the case Proposition 4.1 left open), and how many the containment criterion covers.
Usage: python containment_dominance.py outdir
"""
import os, sys, json, runpy, itertools
here = os.path.dirname(os.path.abspath(__file__))
RC = runpy.run_path(os.path.join(here, 'rect_checks.py'), run_name='lib')
n, q, profs = 5, 2, ((3, 4, 5), (4, 5), (5,))
sizes, rects, checked, rows_, sub = RC['factors'](n, q, profs)
QS = sorted({tuple(int(s[::-1], 2) for s in r) for r in rects})
H = len(sizes); FULL = tuple((1 << s) - 1 for s in sizes)
N0 = sizes[0]
# translations of the outer factor: test whether XOR of the outer index preserves the query family
def xor_outer(mask, t): return sum(1 << (i ^ t) for i in range(N0) if mask >> i & 1)
fam = set(QS)
T = [t for t in range(N0) if all((xor_outer(Qr[0], t),) + Qr[1:] in fam for Qr in QS)]
print('outer XOR translations preserving the query family:', len(T), flush=True)
def legal(A, Qr):
    rs = []
    y = tuple(a & b for a, b in zip(A, Qr))
    if all(y): rs.append(y)
    for f in range(H):
        d = list(A); d[f] = A[f] & ~Qr[f]
        if d[f]: rs.append(tuple(d))
    return None if (not rs or any(r == A for r in rs)) else rs
DEPTH = int(sys.argv[2]) if len(sys.argv) > 2 else 3
reach = {FULL}; front = [FULL]
for d in range(DEPTH):
    nxt = []
    for A in front:
        for Qr in QS:
            for r in legal(A, Qr) or []:
                if r not in reach: reach.add(r); nxt.append(r)
    front = nxt
stats = dict(rectangles=len(reach), mixed_outer=0, covered=0, mixed_inner=0, nodes_all_outer_covered=0, nodes_with_outer_mixed=0)
uncovered_examples = []
for A in reach:
    node_has = False; node_all = True
    for Qr in QS:
        if legal(A, Qr) is None: continue
        cut = [f for f in range(H) if A[f] & ~Qr[f]]
        if len(cut) < 2: continue
        if cut[0] != 0: stats['mixed_inner'] += 1; continue
        stats['mixed_outer'] += 1; node_has = True
        plus = A[0] & Qr[0]; minus = A[0] & ~Qr[0]
        ok = any((xor_outer(plus, t) & ~minus) == 0 for t in T)
        stats['covered'] += ok
        if not ok:
            node_all = False
            if len(uncovered_examples) < 3:
                uncovered_examples.append(dict(outer_size=bin(A[0]).count('1'), plus=bin(plus).count('1'),
                                               minus=bin(minus).count('1'), inner=[bin(a).count('1') for a in A[1:]]))
    if node_has:
        stats['nodes_with_outer_mixed'] += 1; stats['nodes_all_outer_covered'] += node_all
stats['depth'] = DEPTH; stats['uncovered_examples'] = uncovered_examples
print(stats, flush=True)
json.dump(stats, open(os.path.join(sys.argv[1], f'containment_dominance_depth{DEPTH}.json'), 'w'), indent=1)
