"""2D unambiguous correspondences defined by allowed 2x2 windows of pair letters on the border-padded array.
Border symbol '#' pads every side, so boundary behaviour is part of the window set. Contains every raster code
whose context lies in {left, up, up-left}, every composition-free nondeterministic local correspondence of that
radius, and the 1D unambiguous transducers with one-letter memory (as height-1 arrays)."""
import itertools
import pairlaw as PL

BORD = ("#", "#")


def padded(x, y, m, n):
    G = [[BORD] * (n + 2) for _ in range(m + 2)]
    for i in range(m):
        for j in range(n):
            G[i + 1][j + 1] = (x[i][j], y[i][j])
    return G


def windows(G):
    m2, n2 = len(G), len(G[0])
    return [(G[i][j], G[i][j + 1], G[i + 1][j], G[i + 1][j + 1]) for i in range(m2 - 1) for j in range(n2 - 1)]


def synth(A, B, sizes, timeout_ms=300000, max_pairs=60000):
    import z3, time
    t0 = time.perf_counter()
    pairs = []
    for (m, n) in sizes:
        XF, YG = PL.arrays(A, m, n), PL.arrays(B, m, n)
        if len(XF) * len(YG) > max_pairs:
            continue
        pairs.append((m, n, XF, YG))
    Wv = {}
    def var(w):
        if w not in Wv:
            Wv[w] = z3.Bool("w%d" % len(Wv))
        return Wv[w]
    s = z3.Solver(); s.set("timeout", timeout_ms)
    used = []
    for (m, n, XF, YG) in pairs:
        used.append((m, n))
        V = {}
        for x in XF:
            for y in YG:
                V[(x, y)] = z3.And([var(w) for w in set(windows(padded(x, y, m, n)))])
        for x in XF:
            s.add(z3.PbEq([(V[(x, y)], 1) for y in YG], 1))
        for y in YG:
            s.add(z3.PbEq([(V[(x, y)], 1) for x in XF], 1))
    r = s.check()
    out = dict(result=str(r), t=time.perf_counter() - t0, sizes=used, n_windows=len(Wv))
    if r == z3.sat:
        mdl = s.model()
        out["W"] = {w for w, v in Wv.items() if z3.is_true(mdl.eval(v, model_completion=True))}
    return out


def check_size(W, A, B, m, n):
    XF, YG = PL.arrays(A, m, n), PL.arrays(B, m, n)
    cx = {x: 0 for x in XF}; cy = {y: 0 for y in YG}
    for x in XF:
        for y in YG:
            if all(w in W for w in windows(padded(x, y, m, n))):
                cx[x] += 1; cy[y] += 1
    return all(v == 1 for v in cx.values()) and all(v == 1 for v in cy.values())


def per_height_exact(W, A, B, m):
    """Exact for every width at height m: columns of pair letters are letters; consecutive columns must make every
    2x2 window (with the padding rows) allowed; first/last columns must fit the padding column. The number of
    partners as a function of the F-array (resp. G-array) must be the characteristic series of the column
    language: decided by linear algebra (series_is_zero)."""
    import unamb
    q = len(A)
    P = [(a, b) for a in range(q) for b in range(q)]
    def colwin(c1, c2):
        # c1, c2: padded columns (length m+2) of pair letters
        return all((c1[i], c2[i], c1[i + 1], c2[i + 1]) in W for i in range(m + 1))
    pad = tuple([BORD] * (m + 2))
    cols = []
    # only pair columns whose vertical windows are all allowed can occur (W holds no window with an invalid
    # vertical pair), so restricting to F-valid x-columns and G-valid y-columns loses nothing
    Fc = [c for c in itertools.product(range(q), repeat=m) if all(A[c[i]][c[i + 1]] for i in range(m - 1))]
    Gc = [c for c in itertools.product(range(q), repeat=m) if all(B[c[i]][c[i + 1]] for i in range(m - 1))]
    for cx in Fc:
        for cy in Gc:
            cols.append((BORD,) + tuple(zip(cx, cy)) + (BORD,))
    # keep only columns usable somewhere (internal vertical windows are checked within colwin of neighbours)
    n = len(cols); idx = {c: i for i, c in enumerate(cols)}
    left_ok = [colwin(pad, c) for c in cols]; right_ok = [colwin(c, pad) for c in cols]
    adj = {}
    for i, c1 in enumerate(cols):
        for j, c2 in enumerate(cols):
            if colwin(c1, c2):
                adj.setdefault(i, []).append(j)
    def proj(side):
        mats = {}
        def letter(c):
            return tuple(p[side] for p in c[1:-1])
        for j, c2 in enumerate(cols):
            a = letter(c2)
            Mx = mats.setdefault(a, [[0] * (n + 1) for _ in range(n + 1)])
            if left_ok[j]:
                Mx[n][j] += 1
        for i, js in adj.items():
            for j in js:
                mats[letter(cols[j])][i][j] += 1
        return [0] * n + [1], mats, [1 if r else 0 for r in right_ok] + [0]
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
        mats = {}
        for c in set(m1) | set(m2):
            Mx = [[0] * (n1 + n2) for _ in range(n1 + n2)]
            if c in m1:
                for i in range(n1):
                    for j in range(n1): Mx[i][j] = m1[c][i][j]
            if c in m2:
                for i in range(n2):
                    for j in range(n2): Mx[n1 + i][n1 + j] = m2[c][i][j]
            mats[c] = Mx
        return unamb.series_is_zero(a1 + a2, mats, b1 + [-x for x in b2])
    return zero_diff(proj(0), lang(A)) and zero_diff(proj(1), lang(B))
