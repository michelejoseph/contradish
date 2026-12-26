"""Extra exact checks for HIDDEN.md section 3: the conjectured membership-query complexity of a Schubert cell,
Q(J) = sum_i (q^{f_i} - 1) with f_i = j_i - i, and of the furthest-in-future decision W ^ F_{j_k - 1},
Q_dec(J) = sum_{i<k} (q^{f_i} - 1), on cells not covered by hidden_checks.py.

Uses the lattice definitions of hidden_checks.py (same folder; only definitions before its part A are executed).
The game value is computed exactly by depth-first minimax with alpha-beta style cut-offs (a branch is abandoned as
soon as it cannot beat the best strategy found so far); results are exact, not bounds. Each cell has a time limit;
a cell that hits it is reported as unfinished, never as agreeing.
"""
import os, sys, csv, time, math
here = os.path.dirname(os.path.abspath(__file__))
src = open(os.path.join(here, 'hidden_checks.py')).read()
head = src.split('# ---------------- A: fiber sizes')[0]
ns = {}; exec(head, ns)

class Timeout(Exception): pass

def minimax_ab(N, masks, labels, limit_s):
    full = (1 << N) - 1
    Q = sorted(set(m for m in masks if m and m != full))
    exact, lower = {}, {}
    t0 = time.time()
    def nlabels(S):
        return len({labels[i] for i in range(N) if S >> i & 1})
    def val(S, beta):
        """exact value if it is < beta, otherwise any number >= beta"""
        if S in exact: return exact[S]
        if lower.get(S, 0) >= beta: return lower[S]
        if time.time() - t0 > limit_s: raise Timeout
        L = nlabels(S)
        if L <= 1: exact[S] = 0; return 0
        lb = max(math.ceil(math.log2(L)), lower.get(S, 0))
        if lb >= beta: return lb
        best = beta
        seen = set()
        splits = []
        for y in Q:
            a = S & y
            if a == 0 or a == S or a in seen: continue
            b = S & ~y
            seen.add(a); seen.add(b)
            splits.append((max(bin(a).count('1'), bin(b).count('1')), a, b))
        splits.sort()
        for _, a, b in splits:
            va = val(a, best - 1)
            if va >= best - 1: continue
            vb = val(b, best - 1)
            if vb >= best - 1: continue
            best = 1 + max(va, vb)
            if best <= lb: break
        if best < beta: exact[S] = best
        else: lower[S] = max(lower.get(S, 0), beta)
        return best
    v = val(full, 10 ** 9)
    return v

rows = []
def case(n, q, J, limit_s=240):
    k = len(J)
    V, idx, span, levels = ns['all_subspaces'](n, q)
    F = ns['std_flag'](n, q, span)
    objs = [W for W in levels[k] if ns['profile'](W, F, lambda S: ns['dim'](S, q)) == J]
    pts = {}
    for i, v in enumerate(V):
        if any(v):
            lead = next(c for c in v if c)
            pts[tuple((x * pow(lead, q - 2, q)) % q for x in v)] = i
    masks = [sum(1 << t for t, W in enumerate(objs) if i in W) for i in pts.values()]
    f = [j - i for i, j in enumerate(J, 1)]
    pred = sum(q ** x - 1 for x in f); pred_dec = sum(q ** x - 1 for x in f[:-1])
    t = time.time()
    try:
        rec = minimax_ab(len(objs), masks, list(range(len(objs))), limit_s)
    except Timeout:
        rec = 'unfinished'
    keep = F[J[-1] - 1]; lab = [W & keep for W in objs]; m = {x: i for i, x in enumerate(set(lab))}
    try:
        dec = minimax_ab(len(objs), masks, [m[x] for x in lab], limit_s)
    except Timeout:
        dec = 'unfinished'
    rows.append((f'F_{q}^{n}', J, len(objs), rec, pred, dec, pred_dec, round(time.time() - t, 1)))
    print(rows[-1], flush=True)
FINISHED = [(5, 2, (1, 3, 5)), (5, 2, (2, 3, 5)), (5, 2, (1, 4, 5)), (5, 2, (3, 4, 5)), (5, 2, (2, 4)),
            (4, 3, (1, 3)), (4, 3, (2, 3)), (6, 2, (1, 3, 6)), (6, 2, (2, 3, 6))]
# Attempted on 2026-12-25 and NOT finished within the time limits: F_2^6 (2,6) reconstruction (its decision part
# finished, value 1 as predicted); F_2^5 (4,5) and F_3^4 (3,4) were not reached. Each has a row with 3 or 4 hidden
# coordinates. Pass --hard to try them again; a timeout is reported as 'unfinished', never as agreeing.
HARD = [(6, 2, (2, 6)), (5, 2, (4, 5)), (4, 3, (3, 4))]
for n, q, J in FINISHED + (HARD if '--hard' in sys.argv else []):
    case(n, q, J)
sys.argv = [a for a in sys.argv if a != '--hard']
if len(sys.argv) > 1:
    with open(sys.argv[1], 'w', newline='') as fh:
        w = csv.writer(fh); w.writerow(['space', 'profile', 'fiber', 'reconstruction', 'sum (q^f_i - 1)', 'decision', 'sum over i<k', 'seconds']); w.writerows(rows)
