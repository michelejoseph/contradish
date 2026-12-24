"""Independent checker for anchored-code certificates. Shares no code with envq, f2p or prover: laws are lists of
forbidden ordered pairs over letters 0..q-1, applied to right-neighbour and down-neighbour pairs.

A certificate (S, T, code) claims: the map  y(i,j) = code[c(x(i,j-1), x(i-1,j))][x(i,j)]  (absent neighbour = q)
is a bijection from S-valid to T-valid m x n arrays for every m, n >= 1, where c(l,u) = l*(q+1)+u.

Checks, each proved for all sizes by a different argument from f2p's:
  sound_all_sizes   every image edge is T-allowed: enumerate the cells an edge depends on (five cells and, when
                    present, the corner that the array must then contain), requiring only S-edges among them.
  onto_all_sizes    raster decoding of any T-valid array yields an S-valid array: induction on raster order with
                    the state (x(i,j-2), x(i-1,j-1), x(i-2,j), x(i,j-1), x(i-1,j)) and the images of the last two.
  injective         decoding is a function (each code entry is a permutation).
Plus finite checks: exact transfer-matrix counts, and brute-force bijection on small sizes.
"""
import itertools

ABS = None


def allowed(q, forb):
    fb = set(map(tuple, forb))
    return [[(a, b) not in fb for b in range(q)] for a in range(q)]


def _ok(A, a, b):
    return a is ABS or b is ABS or A[a][b]


def key(q, l, u):
    return (q if l is ABS else l) * (q + 1) + (q if u is ABS else u)


def is_perm(p, q):
    return sorted(p) == list(range(q))


def sound_all_sizes(q, S, T, code):
    """Horizontal edge (i,j)-(i,j+1). Depends on x at L=(i,j-1), U1=(i-1,j), U2=(i-1,j+1), X1=(i,j), X2=(i,j+1).
    Geometry: either row i-1 exists (U1,U2 present) or not; either column j-1 exists (L present) or not; when both,
    the corner C=(i-1,j-1) exists and must be S-compatible with L and U1. The vertical edge is checked separately."""
    A, B = allowed(q, S), allowed(q, T)
    letters = range(q)
    fails = []
    for has_up in (False, True):
        for has_left in (False, True):
            for X1, X2 in itertools.product(letters, repeat=2):
                if not A[X1][X2]:
                    continue
                for L in (letters if has_left else [ABS]):
                    if not _ok(A, L, X1):
                        continue
                    ups = itertools.product(letters, repeat=2) if has_up else [(ABS, ABS)]
                    for U1, U2 in ups:
                        if not (_ok(A, U1, X1) and _ok(A, U2, X2) and _ok(A, U1, U2)):
                            continue
                        if has_up and has_left and not any(A[C][L] and A[C][U1] for C in letters):
                            continue
                        k1, k2 = key(q, L, U1), key(q, X1, U2)
                        if k1 not in code or k2 not in code:
                            fails.append(("h-undefined", L, U1, U2, X1, X2)); continue
                        if not B[code[k1][X1]][code[k2][X2]]:
                            fails.append(("h", L, U1, U2, X1, X2))
            # vertical edge (i,j)-(i+1,j): U=(i-1,j), L1=(i,j-1), L2=(i+1,j-1)
            for X1, X2 in itertools.product(letters, repeat=2):
                if not A[X1][X2]:
                    continue
                for U in (letters if has_up else [ABS]):
                    if not _ok(A, U, X1):
                        continue
                    lefts = itertools.product(letters, repeat=2) if has_left else [(ABS, ABS)]
                    for L1, L2 in lefts:
                        if not (_ok(A, L1, X1) and _ok(A, L2, X2) and _ok(A, L1, L2)):
                            continue
                        if has_up and has_left and not any(A[C][L1] and A[C][U] for C in letters):
                            continue
                        k1, k2 = key(q, L1, U), key(q, L2, X1)
                        if k1 not in code or k2 not in code:
                            fails.append(("v-undefined", U, L1, L2, X1, X2)); continue
                        if not B[code[k1][X1]][code[k2][X2]]:
                            fails.append(("v", U, L1, L2, X1, X2))
    return fails


def onto_all_sizes(q, S, T, code):
    """Induction on raster order. Hypothesis at (i,j): decoded x is S-valid on all earlier edges and y = code(...)(x)
    everywhere earlier. State: P=x(i,j-2), C=x(i-1,j-1), V=x(i-2,j), L=x(i,j-1), U=x(i-1,j); y(i,j-1) and
    y(i-1,j) are determined by them. Any T-allowed y(i,j) next to those images must decode to an x with S-edges to
    L and U. Cells absent by geometry: L absent iff j=0 (then P, C absent); U absent iff i=0 (then C, V absent);
    P absent iff j<=1; V absent iff i<=1. Context entries that are undefined in the code are a failure."""
    A, B = allowed(q, S), allowed(q, T)
    letters = list(range(q))
    inv = {k: {p[x]: x for x in range(q)} for k, p in code.items()}
    fails = []
    for jcase in ("j0", "j1", "j2+"):
        for icase in ("i0", "i1", "i2+"):
            Ls = [ABS] if jcase == "j0" else letters
            Ps = letters if jcase == "j2+" else [ABS]
            Us = [ABS] if icase == "i0" else letters
            Vs = letters if icase == "i2+" else [ABS]
            Cs = letters if (jcase != "j0" and icase != "i0") else [ABS]
            for L, U, P, V, C in itertools.product(Ls, Us, Ps, Vs, Cs):
                if not (_ok(A, P, L) and _ok(A, C, L) and _ok(A, C, U) and _ok(A, V, U)):
                    continue
                yL = yU = ABS
                if L is not ABS:
                    k = key(q, P, C)
                    if k not in code:
                        fails.append(("undefined", P, C)); continue
                    yL = code[k][L]
                if U is not ABS:
                    k = key(q, C, V)
                    if k not in code:
                        fails.append(("undefined", C, V)); continue
                    yU = code[k][U]
                k = key(q, L, U)
                if k not in code:
                    if any(_ok(A, L, x) and _ok(A, U, x) for x in letters):
                        fails.append(("undefined-here", L, U))
                    continue
                for y in letters:
                    if not (_ok(B, yL, y) and _ok(B, yU, y)):
                        continue
                    x = inv[k][y]
                    if not (_ok(A, L, x) and _ok(A, U, x)):
                        fails.append(("decode", jcase, icase, P, C, V, L, U, y, x))
    return fails


def apply(q, code, X):
    m, n = len(X), len(X[0])
    return tuple(tuple(code[key(q, X[i][j - 1] if j else ABS, X[i - 1][j] if i else ABS)][X[i][j]] for j in range(n))
                 for i in range(m))


def arrays(q, F, m, n):
    A = allowed(q, F)
    rows = [r for r in itertools.product(range(q), repeat=n) if all(A[r[j]][r[j + 1]] for j in range(n - 1))]
    def rec(acc):
        if len(acc) == m:
            yield tuple(acc); return
        for r in rows:
            if not acc or all(A[acc[-1][j]][r[j]] for j in range(n)):
                yield from rec(acc + [r])
    yield from rec([])


def count_rect(q, F, m, n):
    """Exact count by row transfer (Python integers)."""
    A = allowed(q, F)
    rows = [r for r in itertools.product(range(q), repeat=m) if all(A[r[j]][r[j + 1]] for j in range(m - 1))]
    idx = {r: t for t, r in enumerate(rows)}
    nxt = [[idx[s] for s in rows if all(A[r[j]][s[j]] for j in range(m))] for r in rows]
    v = [1] * len(rows)
    for _ in range(n - 1):
        w = [0] * len(rows)
        for t, c in enumerate(v):
            if c:
                for s in nxt[t]:
                    w[s] += c
        v = w
    return sum(v)


def count_torus(q, F, m, n):
    """Exact count of m x n arrays valid with wrap-around in both directions."""
    A = allowed(q, F)
    rows = [r for r in itertools.product(range(q), repeat=m)
            if all(A[r[j]][r[(j + 1) % m]] for j in range(m))]
    comp = {r: [s for s in rows if all(A[r[j]][s[j]] for j in range(m))] for r in rows}
    total = 0
    for r0 in rows:
        v = {r0: 1}
        for _ in range(n - 1):
            w = {}
            for r, c in v.items():
                for s in comp[r]:
                    w[s] = w.get(s, 0) + c
            v = w
        total += sum(c for r, c in v.items() if r0 in comp[r])
    return total


def torus_arrays(q, F, m, n):
    A = allowed(q, F)
    rows = [r for r in itertools.product(range(q), repeat=n) if all(A[r[j]][r[(j + 1) % n]] for j in range(n))]
    def rec(acc):
        if len(acc) == m:
            if all(A[acc[-1][j]][acc[0][j]] for j in range(n)):
                yield tuple(acc)
            return
        for r in rows:
            if not acc or all(A[acc[-1][j]][r[j]] for j in range(n)):
                yield from rec(acc + [r])
    yield from rec([])


def periodic_extension(q, S, T, code, m, n):
    """Apply the code on the m x n torus with wrap-around contexts (never absent). Returns
    'bijection', 'undefined' (a needed context entry is missing), 'invalid' (an image breaks T), or 'not injective'."""
    B = allowed(q, T)
    seen = set()
    cnt = 0
    for X in torus_arrays(q, S, m, n):
        cnt += 1
        Y = []
        for i in range(m):
            row = []
            for j in range(n):
                k = key(q, X[i][(j - 1) % n], X[(i - 1) % m][j])
                if k not in code:
                    return "undefined"
                row.append(code[k][X[i][j]])
            Y.append(tuple(row))
        if not (all(B[Y[i][j]][Y[i][(j + 1) % n]] for i in range(m) for j in range(n)) and
                all(B[Y[i][j]][Y[(i + 1) % m][j]] for i in range(m) for j in range(n))):
            return "invalid"
        Y = tuple(Y)
        if Y in seen:
            return "not injective"
        seen.add(Y)
    return "bijection"


def onto_all_sizes2(q, S, T, code):
    """As onto_all_sizes, with a larger induction state: also E=x(i-1,j+1) and Wc=x(i-2,j+1) when they exist, with
    their S-edges (U-E, V-Wc, Wc-E) and the T-edge between the images of U and E. The image of E needs its context
    (U, Wc); when Wc is absent by geometry it is None. Still sound for all sizes: all added facts hold for the
    decoded prefix of any T-valid array under the induction hypothesis."""
    A, B = allowed(q, S), allowed(q, T)
    letters = list(range(q))
    inv = {k: {p[x]: x for x in range(q)} for k, p in code.items()}
    fails = []
    for jcase in ("j0", "j1", "j2+"):
        for icase in ("i0", "i1", "i2+"):
            for has_right in (False, True):
                Ls = [ABS] if jcase == "j0" else letters
                Ps = letters if jcase == "j2+" else [ABS]
                Us = [ABS] if icase == "i0" else letters
                Vs = letters if icase == "i2+" else [ABS]
                Cs = letters if (jcase != "j0" and icase != "i0") else [ABS]
                Es = letters if (has_right and icase != "i0") else [ABS]
                Ws = letters if (has_right and icase == "i2+") else [ABS]
                for L, U, P, V, C, E, Wc in itertools.product(Ls, Us, Ps, Vs, Cs, Es, Ws):
                    if not (_ok(A, P, L) and _ok(A, C, L) and _ok(A, C, U) and _ok(A, V, U)
                            and _ok(A, U, E) and _ok(A, V, Wc) and _ok(A, Wc, E)):
                        continue
                    # diagonal pairs (P,C) and (C,V) need a common corner cell when both exist
                    if P is not ABS and C is not ABS and not any(A[D][P] and A[D][C] for D in letters):
                        continue
                    if C is not ABS and V is not ABS and not any(A[D][C] and A[D][V] for D in letters):
                        continue
                    def img(cell_x, l, u):
                        if cell_x is ABS:
                            return ABS
                        k = key(q, l, u)
                        return code[k][cell_x] if k in code else "undef"
                    yL, yU, yE = img(L, P, C), img(U, C, V), img(E, U, Wc)
                    if "undef" in (yL, yU, yE):
                        fails.append(("undefined",)); continue
                    if not _ok(B, yU, yE):
                        continue
                    k = key(q, L, U)
                    if k not in code:
                        if any(_ok(A, L, x) and _ok(A, U, x) for x in letters):
                            fails.append(("undefined-here", L, U))
                        continue
                    for y in letters:
                        if not (_ok(B, yL, y) and _ok(B, yU, y)):
                            continue
                        x = inv[k][y]
                        if not (_ok(A, L, x) and _ok(A, U, x)):
                            fails.append(("decode", jcase, icase, has_right, P, C, V, L, U, E, Wc, y, x))
    return fails
