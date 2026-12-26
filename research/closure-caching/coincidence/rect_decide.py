"""Rectangular lower bound at the budgets that matter (RECTANGLE.md section 3).

L >= joint Alon-Furedi always (Theorem 3) and L <= R <= F (Theorem 2), so L(t) = F(t) holds automatically wherever
F(t) equals the joint Alon-Furedi bound. At each remaining budget, rect.c mode 3 decides whether the rectangular
adversary forces F(t) states. "FORCES" at every such budget proves L = R = F for the cell. "NOT" would be a
counterexample to L = R (R = F is already certified for every cell used here).
Cells: every cell where F departs from the joint Alon-Furedi bound and rect_nontrivial.csv has no complete L frontier.
Usage: python rect_decide.py out.csv RECT_BIN_DIR [--timeout S]
"""
import os, sys, csv, ast, math, subprocess, time, runpy
here = os.path.dirname(os.path.abspath(__file__))
RC = runpy.run_path(os.path.join(here, 'rect_checks.py'), run_name='lib')
L = RC['L']
if __name__ == '__main__':
    outp, bindir = sys.argv[1], sys.argv[2]
    timeout = int(sys.argv[sys.argv.index('--timeout') + 1]) if '--timeout' in sys.argv else 300
    full = {}
    p = os.path.join(here, 'results', 'rect_nontrivial.csv')
    if os.path.exists(p):
        for r in csv.DictReader(open(p)):
            if r['L_eq_F'] == 'True': full[(r['n'], r['q'], r['profiles'])] = True
    cells = sorted(RC['load_cells']('nontrivial'), key=lambda r: int(r['states']))
    todo = [r for r in cells if (r['n'], r['q'], r['profiles']) not in full]
    fields = ['n', 'q', 'profiles', 'states', 'factor_sizes', 'budgets_checked', 'results', 'all_forced', 'secs']
    done = set()
    if os.path.exists(outp): done = {(r['n'], r['q'], r['profiles']) for r in csv.DictReader(open(outp))}
    else:
        with open(outp, 'w', newline='') as fh: csv.DictWriter(fh, fieldnames=fields).writeheader()
    print('cells with full L frontier', len(full), 'to decide', len(todo), flush=True)
    for r in todo:
        if (r['n'], r['q'], r['profiles']) in done: continue
        t0 = time.time()
        n, q, profs = int(r['n']), int(r['q']), ast.literal_eval(r['profiles'])
        sizes, rects, checked, rows, sub = RC['factors'](n, q, profs)
        F = ast.literal_eval(r['F']); AF = ast.literal_eval(r['AF'])
        words = sum((s + 63) // 64 for s in sizes); W = next(w for w in (4, 8, 16, 24) if w >= words)
        path = os.path.join(here, 'csrc', '_tmp_rect.txt')
        with open(path, 'w') as fh:
            fh.write(f"{len(sizes)} {' '.join(map(str, sizes))} {len(rects)}\n")
            for x in rects: fh.write(' '.join(x) + '\n')
            fh.write('SUB\n')
            for row in sub: fh.write(' '.join(map(str, row)) + '\n')
        res = {}; timed_out = False
        for t in range(len(F)):
            if AF[t] == F[t]: continue
            if timed_out: res[t] = 'SKIPPED'; continue      # after one timeout the larger budgets are skipped
            try:
                o = subprocess.run([os.path.join(bindir, f'rect{W}'), path, str(t), '3', str(F[t])], capture_output=True,
                                   text=True, timeout=timeout).stdout.split()[0]
            except subprocess.TimeoutExpired:
                o = 'TIMEOUT'; timed_out = True
            res[t] = o
            if o == 'NOT': print('COUNTEREXAMPLE to L = R', n, q, profs, 't', t, 'F', F[t], flush=True)
        row = dict(n=n, q=q, profiles=str(profs), states=math.prod(sizes), factor_sizes=str(sizes),
                   budgets_checked=len(res), results=str(res), all_forced=all(v == 'FORCES' for v in res.values()),
                   secs=round(time.time() - t0, 1))
        with open(outp, 'a', newline='') as fh: csv.DictWriter(fh, fieldnames=fields).writerow(row)
        if not row['all_forced']: print(row, flush=True)
    os.path.exists(os.path.join(here, 'csrc', '_tmp_rect.txt')) and os.unlink(os.path.join(here, 'csrc', '_tmp_rect.txt'))
