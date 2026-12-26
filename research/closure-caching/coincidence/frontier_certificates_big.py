"""Larger fields and deeper nesting for the nested-cache frontier (NESTED.md, section 3).

Uses the functions of frontier_certificates.py unchanged. Cells: F_2^6, F_3^5, F_5^3, F_5^4, depth-3 chains in F_2^6
(every 3rd) and depth-4 chains in F_2^5 (all) and F_2^6 (every 10th), all chain profiles whose joint fiber has at most MAXN = 1024 states and whose inner levels carry hidden
information.

Shortcut: Theorem N1's embedding gives R(t) >= AF(t) (Alon-Furedi on the joint grid), and the refined allocation
gives R(t) <= F(t). Where AF = F at every budget the frontier is certified without integer programming. Elsewhere
C(t) is computed by MILP and the cell is certified when C = F.
Usage: python frontier_certificates_big.py out.csv
"""
import os, sys, csv, math, itertools, time, runpy
here = os.path.dirname(os.path.abspath(__file__))
L = runpy.run_path(os.path.join(here, 'frontier_certificates.py'), run_name='lib')
MAXN = 1024
MILP_SECONDS = 60          # per budget; a cell that hits it is reported as 'MILP limit', not certified
from scipy.optimize import milp as _milp
L['cover_min'].__globals__['milp'] = lambda *a, **k: _milp(*a, **{**k, 'options': {'time_limit': MILP_SECONDS}})

def chains_of(J, depth):
    """strictly decreasing chains of nonempty profiles below J, of the given length (excluding J)."""
    if depth == 0: yield (); return
    for r in range(1, len(J)):
        for c in itertools.combinations(J, r):
            for rest in chains_of(c, depth - 1): yield (c,) + rest

def size_of(q, profs):
    N = math.prod(q ** (j - i - 1) for i, j in enumerate(profs[0])); inner = 1
    for l in range(1, len(profs)):
        P = [profs[l - 1].index(j) for j in profs[l]]
        inner *= math.prod(q ** (p - i) for i, p in enumerate(P))
    return N * inner, inner

def cells():
    out = []
    stride = {(6, 2, 2): 3, (6, 2, 3): 10}   # deterministic thinning of the largest families
    seen = {}
    for n, q, depths in [(6, 2, (1, 2, 3)), (5, 3, (1, 2)), (3, 5, (1, 2)), (4, 5, (1, 2)), (5, 2, (3,))]:
        for k in range(2, n):
            for J in itertools.combinations(range(1, n + 1), k):
                for d in depths:
                    for ch in chains_of(J, d):
                        profs = (J,) + ch
                        N, inner = size_of(q, profs)
                        if inner > 1 and 4 <= N <= MAXN:
                            key = (n, q, d); seen[key] = seen.get(key, -1) + 1
                            if seen[key] % stride.get(key, 1) == 0: out.append((n, q, profs))
    return out

def run(n, q, profs, rows_out):
    t0 = time.time()
    chains, rows = L['chain_states'](n, q, profs)
    N = len(chains); sizes = [r[0] for lev in rows for r in lev]
    Q = sum(s - 1 for s in sizes)
    F = [L['formula'](rows, q, t) for t in range(Q + 1)]
    F0 = [L['formula'](rows, q, t, crude=True) for t in range(Q + 1)]
    AF = [L['af_min'](sizes, t) for t in range(Q + 1)]
    if AF == F:
        C = None; how = 'AF = F'
    else:
        # C(t) is needed only where AF(t) < F(t): elsewhere AF <= C <= R <= F pins all three
        masks = L['query_masks'](n, q, chains)
        C = [F[t] if AF[t] == F[t] else L['cover_min'](N, masks, t) for t in range(Q + 1)]
        how = 'C = F' if C == F else 'OPEN: C < F' if all(c is not None for c in C) else 'MILP limit'
    row = dict(n=n, q=q, depth=len(profs), profiles=str(profs), states=N,
               sizes=str([[r[0] for r in lev] for lev in rows]), Q=Q, C=str(C), F=str(F), F0=str(F0), AF=str(AF),
               status=how, crude_tight=(F0 == F), secs=round(time.time() - t0, 1))
    rows_out.append(row)
    if how != 'AF = F' or F0 != F:
        print({k: row[k] for k in ('n', 'q', 'profiles', 'states', 'C', 'F', 'F0', 'AF', 'status', 'secs')}, flush=True)

FIELDS = ['n', 'q', 'depth', 'profiles', 'states', 'sizes', 'Q', 'C', 'F', 'F0', 'AF', 'status', 'crude_tight', 'secs']
if __name__ == '__main__':
    out = sys.argv[1]; done = set(); res = []
    if os.path.exists(out):                       # resume: rows are appended as each cell finishes
        res = list(csv.DictReader(open(out))); done = {(int(r['n']), int(r['q']), r['profiles']) for r in res}
    else:
        with open(out, 'w', newline='') as fh: csv.DictWriter(fh, fieldnames=FIELDS).writeheader()
    cs = cells()
    cs = sorted(cs, key=lambda c: (c[1] == 3, size_of(c[1], c[2])[0]))   # cheap cells first; F_3^5 last
    print('cells', len(cs), 'already done', len(done), flush=True)
    for i, (n, q, profs) in enumerate(cs):
        if (n, q, str(profs)) in done: continue
        new = []; run(n, q, profs, new)
        with open(out, 'a', newline='') as fh: csv.DictWriter(fh, fieldnames=FIELDS).writerow(new[0])
        res.append(new[0])
        if i % 50 == 0: print('progress', i, len(cs), flush=True)
    for r in res:
        r['crude_tight'] = str(r['crude_tight']) == 'True'; r['depth'] = int(r['depth'])
    from collections import Counter
    print('status', Counter(r['status'] for r in res), 'crude formula wrong in', sum(not r['crude_tight'] for r in res),
          'by depth', Counter((r['depth'], r['status']) for r in res))
