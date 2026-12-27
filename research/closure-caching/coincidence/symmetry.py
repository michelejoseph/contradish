"""Symmetries of the rectangular game for a nested flag cell (CERTIFICATES.md section 1).

1. Enumerates the full unitriangular group U of the standard flag of F_q^n (q prime; for q = 2 this is all of the
   Borel group, since the diagonal torus is trivial) and computes the permutation each g induces on chain states,
   from the actual subspace action (g maps v to g v, so v in W iff g v in g W).
2. Keeps the g that act as product maps on Omega_0 x ... x Omega_{h-1} (needed for the rectangular game: a product
   map sends rectangles to rectangles and "no on factor i" to "no on factor i").
3. Checks exhaustively that every kept g permutes the rectangle query family.
4. Compares with the block criterion of CERTIFICATES.md Proposition 1.1 (g never moves a free basis vector into a pivot
   position, level by level).
5. Splits the effective group as translations x stabiliser of the origin of Omega_0, and writes the data rect2.c needs.
Usage: python symmetry.py n q "profiles" out_prefix
"""
import os, sys, ast, itertools, math, runpy, json
import numpy as np
here = os.path.dirname(os.path.abspath(__file__))
RC = runpy.run_path(os.path.join(here, 'rect_checks.py'), run_name='lib')
L = RC['L']

def main(n, q, profs, out):
    chains, rows = L['chain_states'](n, q, profs)
    sizes = [math.prod(r[0] for r in lev) for lev in rows]; N = len(chains)
    pts = L['points'](n, q); pidx = {p: i for i, p in enumerate(pts)}; P = len(pts)
    h = len(profs)
    red = [[L['rref'](ch[l], q) for ch in chains] for l in range(h)]
    mem = np.zeros((N, h * P), dtype=bool)
    for s in range(N):
        for l in range(h):
            R, piv = red[l][s]
            for i, v in enumerate(pts):
                if L['member'](v, R, piv, q): mem[s, l * P + i] = True
    keys = {mem[s].tobytes(): s for s in range(N)}
    assert len(keys) == N
    def normalize(v):
        v = [int(x) % q for x in v]
        lead = next(x for x in v if x); inv = pow(lead, q - 2, q)
        return tuple((x * inv) % q for x in v)
    above = [(i, j) for j in range(n) for i in range(j)]            # g e_j = e_j + sum_{i<j} g_ij e_i
    def coords(s):
        out = []
        for nl in reversed(sizes): out.append(s % nl); s //= nl
        return out[::-1]
    C = np.array([coords(s) for s in range(N)])
    J = [[j - 1 for j in pr] for pr in profs]
    kept = []; total = 0
    for vals in itertools.product(range(q), repeat=len(above)):
        total += 1
        G = np.eye(n, dtype=int)
        for (i, j), a in zip(above, vals): G[i, j] = a
        perm_pts = [pidx[normalize(G.dot(np.array(v)) % q)] for v in pts]
        cols = np.concatenate([[l * P + perm_pts[i] for i in range(P)] for l in range(h)])
        # state s goes to the state t whose membership row is mem[s] pushed forward: t has (l, g v) iff s has (l, v)
        pushed = np.zeros_like(mem); pushed[:, cols] = mem
        sp = np.array([keys[pushed[s].tobytes()] for s in range(N)])
        Cn = C[sp]
        ok = True; fac = []
        for f in range(h):
            m = {}
            for a, b in zip(C[:, f], Cn[:, f]):
                if m.setdefault(a, b) != b: ok = False; break
            if not ok: break
            fac.append([int(m[a]) for a in range(sizes[f])])
        # block criterion of Proposition 1.1
        crit = all(G[i, c] == 0 for i in J[0] for c in range(n) if c not in J[0] and i < c)
        kept.append((vals, ok, crit, fac if ok else None, [[int(x) for x in r] for r in G.tolist()]))
    prod_maps = [k for k in kept if k[1]]
    agree = all(k[1] == k[2] for k in kept)
    print('unitriangular group order', total, 'product maps', len(prod_maps), 'block criterion agrees on every g', agree, flush=True)
    # query-family invariance, exhaustively
    sizes_, rects, checked, rows_, sub = RC['factors'](n, q, profs)
    rs = {tuple(r) for r in rects}
    eff = {}
    for vals, ok, crit, fac, G in prod_maps:
        for r in rects:
            img = []
            for f in range(h):
                o = ['0'] * sizes[f]
                for a in range(sizes[f]):
                    if r[f][a] == '1': o[fac[f][a]] = '1'
                img.append(''.join(o))
            assert tuple(img) in rs, 'a product map does not preserve the query family'
        eff.setdefault(tuple(tuple(x) for x in fac), G)
    print('distinct effective product maps', len(eff), '(kernel order', len(prod_maps) // len(eff), ')', flush=True)
    # split: translations T (identity on inner factors, x -> x + delta) and Lambda0 = stabiliser of 0 in Omega_0
    lam0 = [g for g in eff if g[0][0] == 0]
    tr_tab = [tuple(sub[x][a] for x in range(sizes[0])) for a in range(sizes[0])]    # x -> x - a
    T = {(t, *[tuple(range(sizes[f])) for f in range(1, h)]) for t in tr_tab}
    assert T <= set(eff), 'translations are not all in the effective group'
    assert len(eff) == len(T) * len(lam0), 'G is not T x Lambda0'
    # normality of T
    for g in lam0:
        ginv0 = [0] * sizes[0]
        for a, b in enumerate(g[0]): ginv0[b] = a
        for t in tr_tab:
            conj = tuple(g[0][t[ginv0[x]]] for x in range(sizes[0]))
            assert conj in set(tr_tab), 'T is not normal'
    print('|T| =', len(T), '|Lambda0| =', len(lam0), 'T normal: yes', flush=True)
    json.dump({'n': n, 'q': q, 'profiles': profs, 'sizes': sizes, 'lambda0': [list(map(list, g)) for g in lam0],
               'lambda0_matrices': [eff[g] for g in lam0], 'unitriangular_order': total,
               'product_maps': len(prod_maps), 'effective': len(eff), 'criterion_agrees': agree},
              open(out + '_sym.json', 'w'))
    with open(out + '_rect2.txt', 'w') as fh:
        fh.write(f"{h} {' '.join(map(str, sizes))} {len(rects)}\n")
        for r in rects: fh.write(' '.join(r) + '\n')
        fh.write('SUB\n')
        for row in sub: fh.write(' '.join(map(str, row)) + '\n')
        fh.write(f'LAMBDA {len(lam0)}\n')
        for g in lam0:
            for f in range(h): fh.write(' '.join(map(str, g[f])) + '\n')

if __name__ == '__main__':
    main(int(sys.argv[1]), int(sys.argv[2]), ast.literal_eval(sys.argv[3]), sys.argv[4])
