"""2D unambiguous correspondences: a local law on pair letters (x, y). A pair array is valid when every horizontal
pair of cells is in Hh, every vertical pair in Hv, and every cell on the top/bottom/left/right edge is in the
corresponding edge set. The correspondence proves count(F) = count(G) on a rectangle if every F-array has exactly
one valid partner and every G-array exactly one. This generalises the 1D unambiguous transducer (pair letters =
transitions, edge sets = initial/final states) and is not a function computed cell by cell, so the corner-letter
invariant does not constrain it.

Synthesis: Z3 over the Boolean tables, with exactly-one constraints on all arrays of small sizes.
Checks: brute force on larger sizes, and exact per-height verification (columns as letters) by series equality."""
import itertools
from fractions import Fraction


def arrays(A, m, n):
    q = len(A)
    rows = [r for r in itertools.product(range(q), repeat=n) if all(A[r[j]][r[j + 1]] for j in range(n - 1))]
    out = []
    def rec(acc):
        if len(acc) == m:
            out.append(tuple(acc)); return
        for r in rows:
            if not acc or all(A[acc[-1][j]][r[j]] for j in range(n)):
                rec(acc + [r])
    rec([])
    return out


def synth(A, B, sizes=((1, 1), (1, 2), (2, 1), (2, 2), (1, 3), (3, 1), (2, 3), (3, 2), (1, 4), (4, 1)), timeout_ms=300000):
    import z3, time
    q = len(A); t0 = time.perf_counter()
    P = [(a, b) for a in range(q) for b in range(q)]
    Hh = {(p, r): z3.Bool(f"h{p[0]}{p[1]}_{r[0]}{r[1]}") for p in P for r in P}
    Hv = {(p, r): z3.Bool(f"v{p[0]}{p[1]}_{r[0]}{r[1]}") for p in P for r in P}
    E = {side: {p: z3.Bool(f"{side}{p[0]}{p[1]}") for p in P} for side in "TBLR"}
    s = z3.Solver(); s.set("timeout", timeout_ms)
    for (m, n) in sizes:
        XF, YG = arrays(A, m, n), arrays(B, m, n)
        def valid(x, y):
            c = []
            for i in range(m):
                for j in range(n):
                    p = (x[i][j], y[i][j])
                    if j + 1 < n: c.append(Hh[(p, (x[i][j + 1], y[i][j + 1]))])
                    if i + 1 < m: c.append(Hv[(p, (x[i + 1][j], y[i + 1][j]))])
                    if i == 0: c.append(E["T"][p])
                    if i == m - 1: c.append(E["B"][p])
                    if j == 0: c.append(E["L"][p])
                    if j == n - 1: c.append(E["R"][p])
            return z3.And(c)
        V = {(x, y): valid(x, y) for x in XF for y in YG}
        for x in XF:
            s.add(z3.PbEq([(V[(x, y)], 1) for y in YG], 1))
        for y in YG:
            s.add(z3.PbEq([(V[(x, y)], 1) for x in XF], 1))
    r = s.check()
    out = dict(result=str(r), t=time.perf_counter() - t0)
    if r == z3.sat:
        mdl = s.model()
        ev = lambda v: z3.is_true(mdl.eval(v, model_completion=True))
        out["H"] = dict(Hh={k for k, v in Hh.items() if ev(v)}, Hv={k for k, v in Hv.items() if ev(v)},
                        E={side: {p for p, v in d.items() if ev(v)} for side, d in E.items()})
    return out


def check_size(H, A, B, m, n):
    XF, YG = arrays(A, m, n), arrays(B, m, n)
    def valid(x, y):
        for i in range(m):
            for j in range(n):
                p = (x[i][j], y[i][j])
                if j + 1 < n and (p, (x[i][j + 1], y[i][j + 1])) not in H["Hh"]: return False
                if i + 1 < m and (p, (x[i + 1][j], y[i + 1][j])) not in H["Hv"]: return False
                if i == 0 and p not in H["E"]["T"]: return False
                if i == m - 1 and p not in H["E"]["B"]: return False
                if j == 0 and p not in H["E"]["L"]: return False
                if j == n - 1 and p not in H["E"]["R"]: return False
        return True
    cx = {x: 0 for x in XF}; cy = {y: 0 for y in YG}
    for x in XF:
        for y in YG:
            if valid(x, y):
                cx[x] += 1; cy[y] += 1
    return all(v == 1 for v in cx.values()) and all(v == 1 for v in cy.values())


def per_height_exact(H, A, B, m):
    """For a fixed height m, every width: columns of pair letters are the letters. The number of partners of an
    F-array, as a function of the F-array, is an N-rational series over the alphabet of F-columns; it must equal the
    characteristic series of F's column language (and the same for G). Decided by linear algebra."""
    q = len(A)
    P = [(a, b) for a in range(q) for b in range(q)]
    def colvalid(col):  # col: tuple of m pairs, vertical rules and top/bottom edges
        if col[0] not in H["E"]["T"] or col[-1] not in H["E"]["B"]: return False
        return all((col[i], col[i + 1]) in H["Hv"] for i in range(m - 1))
    cols = [c for c in itertools.product(P, repeat=m) if colvalid(c)]
    idx = {c: i for i, c in enumerate(cols)}; n = len(cols)
    def proj(side):
        alph = {}
        for c in cols:
            alph.setdefault(tuple(p[side] for p in c), []).append(c)
        mats = {}
        for a, cs in alph.items():
            Mx = [[0] * (n + 1) for _ in range(n + 1)]
            for c2 in cs:
                if all(p in H["E"]["L"] for p in c2):
                    Mx[n][idx[c2]] += 1
                for c1 in cols:
                    if all((c1[i], c2[i]) in H["Hh"] for i in range(m)):
                        Mx[idx[c1]][idx[c2]] += 1
            mats[a] = Mx
        alpha = [0] * n + [1]
        beta = [1 if all(p in H["E"]["R"] for p in c) else 0 for c in cols] + [0]
        return alpha, mats, beta
    def lang(L):
        Lc = [c for c in itertools.product(range(q), repeat=m) if all(L[c[i]][c[i + 1]] for i in range(m - 1))]
        id2 = {c: i for i, c in enumerate(Lc)}; k = len(Lc)
        mats = {}
        for c2 in Lc:
            Mx = [[0] * (k + 1) for _ in range(k + 1)]
            Mx[k][id2[c2]] = 1
            for c1 in Lc:
                if all(L[c1[i]][c2[i]] for i in range(m)):
                    Mx[id2[c1]][id2[c2]] = 1
            mats[c2] = Mx
        return [0] * k + [1], mats, [1] * k + [0]
    def zero_diff(r1, r2):
        a1, m1, b1 = r1; a2, m2, b2 = r2; n1, n2 = len(a1), len(a2)
        letters = set(m1) | set(m2)
        mats = {}
        for c in letters:
            Mx = [[0] * (n1 + n2) for _ in range(n1 + n2)]
            if c in m1:
                for i in range(n1):
                    for j in range(n1): Mx[i][j] = m1[c][i][j]
            if c in m2:
                for i in range(n2):
                    for j in range(n2): Mx[n1 + i][n1 + j] = m2[c][i][j]
            mats[c] = Mx
        import unamb
        return unamb.series_is_zero(a1 + a2, mats, b1 + [-x for x in b2])
    return zero_diff(proj(0), lang(A)) and zero_diff(proj(1), lang(B))
