"""Rectangular adversary checks (RECTANGLE.md).

For each nested flag cell:
  1. Factorization: every membership yes-set equals the product of its projections onto the level factors
     Omega_0 x ... x Omega_{h-1}. Checked state by state against actual subspace membership.
  2. L(t): exact value of the rectangular adversary game (csrc/rect.c, mode 0). L <= R <= F (Theorem 1).
  3. G(t): the same game against the greedy largest-product adversary (mode 1). L <= G.
A cell with L(t) < F(t) at a budget where R = F is already certified is a counterexample to L = R.
Usage: python rect_checks.py out.csv RECT_BIN_DIR [--cells small|nontrivial|open]
"""
import os, sys, csv, ast, math, subprocess, time, runpy, tempfile
here = os.path.dirname(os.path.abspath(__file__))
L = runpy.run_path(os.path.join(here, 'frontier_certificates.py'), run_name='lib')

def factors(n, q, profs):
    chains, rows = L['chain_states'](n, q, profs)
    sizes = [math.prod(r[0] for r in lev) for lev in rows]
    N = len(chains); assert N == math.prod(sizes)
    masks = L['query_masks'](n, q, chains)
    def coords(s):
        out = []
        for nl in reversed(sizes): out.append(s % nl); s //= nl
        return out[::-1]
    C = [coords(s) for s in range(N)]
    # translation table on Omega_0: index of x_i - x_a (outer free coordinates, componentwise mod q)
    import itertools
    J0 = profs[0]
    free0 = [len([c for c in range(j - 1) if (c + 1) not in J0]) for j in J0]
    digs = [list(itertools.product(range(q), repeat=f)) for f in free0]
    pts0 = list(itertools.product(*digs)); index0 = {p: i for i, p in enumerate(pts0)}
    sub = [[index0[tuple(tuple((u - w) % q for u, w in zip(xr, ar)) for xr, ar in zip(x, a))] for a in pts0] for x in pts0]
    assert len(pts0) == sizes[0]
    rects = []; checked = 0
    for m in masks:
        proj = [set() for _ in sizes]
        for s in range(N):
            if (m >> s) & 1:
                for l, c in enumerate(C[s]): proj[l].add(c)
        for s in range(N):                       # rectangle test against actual membership
            inrect = all(C[s][l] in proj[l] for l in range(len(sizes)))
            assert inrect == bool((m >> s) & 1), (n, q, profs)
        checked += N
        rects.append([''.join('1' if i in proj[l] else '0' for i in range(sizes[l])) for l in range(len(sizes))])
    # translation invariance of the query family (needed for the canonical form in rect.c)
    rs = {tuple(r) for r in rects}
    for a in range(sizes[0]):
        for r in rects:
            moved = ['0'] * sizes[0]
            for i, ch in enumerate(r[0]):
                if ch == '1': moved[sub[i][a]] = '1'
            assert (''.join(moved),) + tuple(r[1:]) in rs, ('translation invariance fails', n, q, profs)
    return sizes, rects, checked, rows, sub

def run_rect(sizes, rects, T, mode, bindir, timeout, sub=None):
    words = sum((s + 63) // 64 for s in sizes)
    W = next(w for w in (4, 8, 16, 24) if w >= words)
    with tempfile.NamedTemporaryFile('w', suffix='.txt', delete=False) as fh:
        fh.write(f"{len(sizes)} {' '.join(map(str, sizes))} {len(rects)}\n")
        for r in rects: fh.write(' '.join(r) + '\n')
        if sub is not None:
            fh.write('SUB\n')
            for row in sub: fh.write(' '.join(map(str, row)) + '\n')
        path = fh.name
    try:
        out = subprocess.run([os.path.join(bindir, f'rect{W}'), path, str(T), str(mode)], capture_output=True,
                             text=True, timeout=timeout)
        lines = out.stdout.strip().split('\n')
        return [int(x) for x in lines[0].split(',')], int(lines[1].split()[1])
    except subprocess.TimeoutExpired as e:
        part = (e.stdout or b'').decode() if isinstance(e.stdout, bytes) else (e.stdout or '')
        got = [int(x) for x in part.strip().split('\n')[0].split(',') if x] if part.strip() else []
        return ('timeout', got), None
    finally:
        os.unlink(path)

def load_cells(kind):
    rows = []
    for f in ('frontier_certificates.csv', 'frontier_certificates_big.csv'):
        for r in csv.DictReader(open(os.path.join(here, 'results', f))):
            r['_src'] = f; rows.append(r)
    def nontrivial(r): return r.get('af_tight') == 'False' or r.get('status', 'AF = F') != 'AF = F'
    if kind == 'small': return [r for r in rows if r['_src'] == 'frontier_certificates.csv' and r['R'] not in ('None', 'unfinished')]
    if kind == 'open': return [r for r in rows if r.get('status', '') in ('OPEN: C < F', 'MILP limit') or r.get('certificate') == 'False']
    return [r for r in rows if nontrivial(r)]

if __name__ == '__main__':
    outp, bindir = sys.argv[1], sys.argv[2]
    kind = sys.argv[sys.argv.index('--cells') + 1] if '--cells' in sys.argv else 'nontrivial'
    timeout = int(sys.argv[sys.argv.index('--timeout') + 1]) if '--timeout' in sys.argv else 300
    cells = sorted(load_cells(kind), key=lambda r: int(r['states'])); print('cells', len(cells), flush=True)
    fields = ['n', 'q', 'profiles', 'states', 'factor_sizes', 'queries', 'membership_checks', 'F', 'R', 'L', 'G',
              'L_eq_F', 'G_eq_F', 'memo_L', 'secs']
    done = set()
    if os.path.exists(outp): done = {(r['n'], r['q'], r['profiles']) for r in csv.DictReader(open(outp))}
    else:
        with open(outp, 'w', newline='') as fh: csv.DictWriter(fh, fieldnames=fields).writeheader()
    tot = 0
    for r in cells:
        if (r['n'], r['q'], r['profiles']) in done: continue
        t0 = time.time()
        n, q, profs = int(r['n']), int(r['q']), ast.literal_eval(r['profiles'])
        sizes, rects, checked, rows, sub = factors(n, q, profs)
        F = ast.literal_eval(r['F']); T = len(F) - 1
        Lv, memo = run_rect(sizes, rects, T, 0, bindir, timeout, sub)
        Gv, _ = run_rect(sizes, rects, T, 1, bindir, timeout, sub)
        Rk = r['R'] if r['_src'] == 'frontier_certificates.csv' and r['R'] not in ('None', 'unfinished') else ''
        row = dict(n=n, q=q, profiles=str(profs), states=math.prod(sizes), factor_sizes=str(sizes), queries=len(rects),
                   membership_checks=checked, F=str(F), R=Rk, L=str(Lv), G=str(Gv),
                   L_eq_F=(Lv == F), G_eq_F=(Gv == F), memo_L=memo, secs=round(time.time() - t0, 1))
        with open(outp, 'a', newline='') as fh: csv.DictWriter(fh, fieldnames=fields).writerow(row)
        tot += checked
        if Lv != F or Gv != F:
            print({k: row[k] for k in ('n', 'q', 'profiles', 'states', 'F', 'L', 'G', 'secs')}, flush=True)
    print('membership checks this run', tot, flush=True)
