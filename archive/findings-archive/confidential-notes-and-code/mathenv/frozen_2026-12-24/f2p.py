"""Failure-to-principle: generate explanatory principles from unexplained equivalences (confidential; offline).

Inputs: a pair of laws with equal counts that the current explanation ladder cannot explain, plus what failed
(torus counts, small patterns). The mechanism does not receive the form of any principle. It
  1. aligns the pair (letter permutation, reversal) to the minimal difference of their allowed matrices;
  2. reads the locus of the difference: the letters the changed arcs point into (or out of), and the lattice
     directions those arcs come from;
  3. proposes a transformation class from what the failure data say:
       equal torus counts  -> a shift-commuting local bijection (a conjugacy): relabel the letters of the locus
                              depending on the cell's context in the directions the changed arcs come from;
       unequal torus counts -> a boundary-anchored code: permute each cell's letter depending on the original
                              letter of its neighbour in one direction (invertible only by decoding from an edge);
  4. derives the conditions under which the proposed transformation preserves counts, checks them on finite
     windows, and returns a certificate valid for every size, or the reason it fails.
"""
import collections
import itertools

import numpy as np

DIRS = ("left", "up")


def align(Q, F, G):
    """The letter permutation and orientation of G nearest to F in allowed arcs; returns (G', diff arcs, how)."""
    A = Q.allowed(F)
    best = None
    for rev in (False, True):
        Gr = Q.rev(G) if rev else G
        for s in Q.PERMS:
            B = Q.allowed(Q.perm(Gr, s))
            d = int((A != B).sum())
            if best is None or d < best[0]:
                best = (d, Q.perm(Gr, s), rev, s)
    d, G2, rev, s = best
    A, B = Q.allowed(F), Q.allowed(G2)
    diff = [(a, b) for a in range(Q.q) for b in range(Q.q) if A[a, b] != B[a, b]]
    return G2, diff, {"distance": d, "reversed": rev, "perm": s}


# ------------------------------------------------------------------------------- shift-commuting: context relabeling
_WIN = {}


def window_configs(Q, F, shape):
    """All F-valid configurations of a small rectangle (as an int array, one configuration per row block), cached."""
    key = (Q.q, Q.mask(F), shape)
    if key in _WIN:
        return _WIN[key]
    m, n = shape
    A = Q.allowed(F)
    X = np.array(list(itertools.product(range(Q.q), repeat=m * n)), dtype=np.int8).reshape(-1, m, n)
    ok = np.ones(len(X), dtype=bool)
    for i in range(m):
        for j in range(n - 1):
            ok &= A[X[:, i, j], X[:, i, j + 1]]
    for i in range(m - 1):
        for j in range(n):
            ok &= A[X[:, i, j], X[:, i + 1, j]]
    _WIN[key] = X[ok]
    return _WIN[key]


def context_relabeling(Q, F, G, S, side):
    """Proposal: letters in S may be exchanged for one another, cell by cell, depending on the merged letters of the
    cell's predecessors (side 'in': left and up) or successors (side 'out': right and down). It is a bijection for
    every size iff
      (a) independence: the S-identity of a cell affects no arc outside the context side, i.e. the S letters are twins
          on the other side, in both laws;
      (b) everything not involving S-identities is identical in F and G;
      (c) for every context that some valid configuration realises, the number of S letters allowed is the same in F
          and in G (then any fixed bijection per context gives the map, and its inverse is of the same kind).
    Contexts are read from valid 3x3 windows of F and of G (a superset of what larger configurations realise).
    Returns a certificate dict or a failure reason."""
    q = Q.q
    A, B = Q.allowed(F), Q.allowed(G)
    S = sorted(S)
    others = [x for x in range(q) if x not in S]
    # (a) independence on the non-context side
    for X in (A, B):
        if side == "in" and not all(np.array_equal(X[S[0]], X[s]) for s in S):
            return None, "S letters are not twins on the successor side"
        if side == "out" and not all(np.array_equal(X[:, S[0]], X[:, s]) for s in S):
            return None, "S letters are not twins on the predecessor side"
    # (b) identical outside S-identity
    if not all(A[x, y] == B[x, y] for x in others for y in others):
        return None, "laws differ on arcs not touching S"
    if side == "in" and not np.array_equal(A[S[0]], B[S[0]]):
        return None, "successor rows of S differ between the laws"
    if side == "out" and not np.array_equal(A[:, S[0]], B[:, S[0]]):
        return None, "predecessor columns of S differ between the laws"
    # (c) count allowed S letters per realisable context
    merge = lambda v: -1 if v in S else int(v)

    def allowed_set(X, ctx):
        res = []
        for s in S:
            ok = True
            for nb in ctx:
                if nb is None:
                    continue
                v = S[0] if nb == -1 else nb
                if side == "in" and not X[v, s]:
                    ok = False
                if side == "out" and not X[s, v]:
                    ok = False
            if ok:
                res.append(s)
        return res

    contexts = set()
    Sset = np.isin(np.arange(q), S)
    for law in (F, G):
        W = window_configs(Q, law, (3, 3)).astype(int)
        M = np.where(Sset[W], -1, W)
        for (i, j) in ((1, 1), (0, 1), (1, 0), (0, 0), (2, 2), (2, 1), (1, 2)):
            sel = Sset[W[:, i, j]]
            if not sel.any():
                continue
            if side == "in":
                c1 = M[sel, i, j - 1] if j > 0 else np.full(sel.sum(), 99)
                c2 = M[sel, i - 1, j] if i > 0 else np.full(sel.sum(), 99)
            else:
                c1 = M[sel, i, j + 1] if j < 2 else np.full(sel.sum(), 99)
                c2 = M[sel, i + 1, j] if i < 2 else np.full(sel.sum(), 99)
            for u, v in set(zip(c1.tolist(), c2.tolist())):
                contexts.add((None if u == 99 else u, None if v == 99 else v))
    # cells on the window's far edge also stand for boundary cells of larger arrays; include every partial context
    bad = []
    table = {}
    for ctx in sorted(contexts, key=str):
        a, b = allowed_set(A, ctx), allowed_set(B, ctx)
        table[str(ctx)] = (a, b)
        if len(a) != len(b):
            bad.append(ctx)
    if bad:
        return None, f"{len(bad)} realisable contexts with different numbers of allowed S letters"
    return {"S": S, "side": side, "contexts": table}, "ok"


def verify_bijection_torus(Q, F, G, cert, m=3, n=3):
    """Independent check: build the context relabeling on the m x n torus and confirm it is a bijection from
    F-valid tori onto G-valid tori."""
    S, side = cert["S"], cert["side"]
    A, B = Q.allowed(F), Q.allowed(G)
    tabs = {k: v for k, v in cert["contexts"].items()}

    def ok(X, M):
        return all(M[X[i, j], X[i, (j + 1) % n]] and M[X[i, j], X[(i + 1) % m, j]] for i in range(m) for j in range(n))
    imgs = set()
    nF = 0
    for X in itertools.product(range(Q.q), repeat=m * n):
        X = np.array(X).reshape(m, n)
        if not ok(X, A):
            continue
        nF += 1
        Y = X.copy()
        for i in range(m):
            for j in range(n):
                if X[i, j] in S:
                    if side == "in":
                        nb = (X[i, (j - 1) % n], X[(i - 1) % m, j])
                    else:
                        nb = (X[i, (j + 1) % n], X[(i + 1) % m, j])
                    ctx = str(tuple(-1 if v in S else int(v) for v in nb))
                    a, b = tabs[ctx]
                    Y[i, j] = b[a.index(X[i, j])]
        if not ok(Y, B):
            return False, "an image is not G-valid"
        imgs.add(Y.tobytes())
    nG = sum(1 for X in itertools.product(range(Q.q), repeat=m * n) if ok(np.array(X).reshape(m, n), B))
    return len(imgs) == nF == nG, f"F {nF}, images {len(imgs)}, G {nG}"


# ------------------------------------------------------------------------------- boundary-anchored codes
def anchored_code(Q, F, G, max_solutions=1):
    """Proposal for equalities that hold on rectangles but not tori: y(i,j) = p[x(i,j-1)](x(i,j)), with p[None] at
    the left edge, a permutation of the letters for each left-neighbour context. On any rectangle it is a bijection
    of all arrays (decode left to right). If every F-valid array maps to a G-valid one, then #F <= #G for every
    size; a second code from G to F gives equality. The forward condition is checked on F-valid 1x3 rows and 2x3
    blocks, which contain every pair of y-cells that share an arc: a certificate for every size."""
    q = Q.q
    A, B = Q.allowed(F), Q.allowed(G)
    ctxs = [None] + list(range(q))
    horiz = []          # (ctx of left y-cell, its x, ctx of right y-cell = left x, right x) must be G-valid
    for a, b, c in itertools.product([None] + list(range(q)), range(q), range(q)):
        if (a is None or A[a, b]) and A[b, c]:
            horiz.append((a, b, b, c))
    vert = []           # [[a, b], [c, d]]: y(up) = p[a](b), y(down) = p[c](d) must be G-valid vertically
    for a, b, c, d in itertools.product([None] + list(range(q)), range(q), [None] + list(range(q)), range(q)):
        if (a is None) != (c is None):
            continue
        if a is not None and not (A[a, b] and A[c, d] and A[a, c]):
            continue
        if A[b, d]:
            vert.append((a, b, c, d))
    perms = Q.PERMS
    order = ctxs
    sols = []

    def consistent(p):
        for (ca, xa, cb, xb) in horiz:
            if ca in p and cb in p and not B[p[ca][xa], p[cb][xb]]:
                return False
        for (a, b, c, d) in vert:
            if a in p and c in p and not B[p[a][b], p[c][d]]:
                return False
        return True

    def bt(k, p):
        if k == len(order):
            sols.append(dict(p))
            return len(sols) >= max_solutions
        for s in perms:
            p[order[k]] = s
            if consistent(p) and bt(k + 1, p):
                return True
            del p[order[k]]
        return False

    bt(0, {})
    return sols[0] if sols else None


def anchored_both_ways(Q, F, G):
    """Equality for every rectangle if codes exist in both directions (in either orientation of G)."""
    out = {}
    for tag, G2 in (("as is", G), ("G rotated 180", Q.rev(G))):
        f = anchored_code(Q, F, G2)
        g = anchored_code(Q, G2, F) if f else None
        out[tag] = (f is not None, g is not None)
        if f and g:
            return {"orientation": tag, "F_to_G": f, "G_to_F": g}, out
    return None, out


def anchored_code2(Q, F, G, node_limit=2_000_000):
    """Boundary-anchored code with context (left, up) original letters: y(i,j) = p[(x(i,j-1), x(i-1,j))](x(i,j)),
    None outside the array. On any rectangle it is a bijection of all arrays (decode in raster order). Certificate
    for every size: every F-valid 3x3 array maps to a G-valid array (each arc of y, with its contexts, appears in some
    3x3 array at the same boundary status). Equality needs a code each way. Returns (code, nodes) or (None, nodes)."""
    q = Q.q
    B = Q.allowed(G)
    W = window_configs(Q, F, (3, 3)).astype(int)
    N = q  # None encoded as q
    def ctx(Wa, i, j):
        l = Wa[:, i, j - 1] if j > 0 else np.full(len(Wa), N)
        u = Wa[:, i - 1, j] if i > 0 else np.full(len(Wa), N)
        return l * (q + 1) + u
    cons = set()
    for i in range(3):
        for j in range(3):
            c = ctx(W, i, j)
            x = W[:, i, j]
            if j < 2:
                c2 = ctx(W, i, j + 1); x2 = W[:, i, j + 1]
                cons |= set(zip(c.tolist(), x.tolist(), c2.tolist(), x2.tolist()))
            if i < 2:
                c2 = ctx(W, i + 1, j); x2 = W[:, i + 1, j]
                cons |= set(zip(c.tolist(), x.tolist(), c2.tolist(), x2.tolist()))
    used = sorted({c for c, _, _, _ in cons} | {c for _, _, c, _ in cons})
    # order: boundary contexts first, then by frequency
    freq = collections.Counter([c for c, _, _, _ in cons] + [c for _, _, c, _ in cons])
    order = sorted(used, key=lambda c: (0 if (c // (q + 1) == N or c % (q + 1) == N) else 1, -freq[c]))
    pos = {c: k for k, c in enumerate(order)}
    bylast = collections.defaultdict(list)
    for (c1, x1, c2, x2) in cons:
        bylast[max(pos[c1], pos[c2])].append((c1, x1, c2, x2))
    p = {}
    nodes = [0]

    def bt(k):
        if k == len(order):
            return True
        c = order[k]
        for s in Q.PERMS:
            nodes[0] += 1
            if nodes[0] > node_limit:
                return False
            p[c] = s
            if all(B[p[c1][x1], p[c2][x2]] for (c1, x1, c2, x2) in bylast[k]) and bt(k + 1):
                return True
            del p[c]
        return False

    ok = bt(0)
    return (dict(p) if ok else None), nodes[0]


def verify_anchored(Q, F, G, code, m, n):
    """Independent check on m x n rectangles: the code is injective on F-valid arrays and lands in G-valid ones."""
    q = Q.q
    A, B = Q.allowed(F), Q.allowed(G)
    imgs = set()
    cnt = 0
    for X in itertools.product(range(q), repeat=m * n):
        X = np.array(X).reshape(m, n)
        if not (all(A[X[i, j], X[i, j + 1]] for i in range(m) for j in range(n - 1)) and
                all(A[X[i, j], X[i + 1, j]] for i in range(m - 1) for j in range(n))):
            continue
        cnt += 1
        Y = np.zeros_like(X)
        for i in range(m):
            for j in range(n):
                l = X[i, j - 1] if j > 0 else q
                u = X[i - 1, j] if i > 0 else q
                Y[i, j] = code[l * (q + 1) + u][X[i, j]]
        if not (all(B[Y[i, j], Y[i, j + 1]] for i in range(m) for j in range(n - 1)) and
                all(B[Y[i, j], Y[i + 1, j]] for i in range(m - 1) for j in range(n))):
            return False, cnt
        imgs.add(Y.tobytes())
    return len(imgs) == cnt, cnt


def surjectivity_certificate(Q, F, G, code, k=2):
    """Sound check that raster decoding of the left/up anchored code maps every G-valid array of every size to an
    F-valid one (so the code is a bijection F -> G on every rectangle). Induction over raster order: at cell (i,j),
    all x-edges among earlier cells are valid (hypothesis); within a window of earlier cells (rows i-k..i, columns
    j-k..j+k) we require y G-valid, x F-valid on earlier edges, and y = code(context)(x) wherever the context lies in
    the window or outside the array. If no such window configuration makes an edge from (i,j) to its left or upper
    neighbour F-invalid, the induction step holds for every size. Returns (True, None) or (False, counterexample)."""
    q = Q.q
    A, B = Q.allowed(F), Q.allowed(G)
    inv = {c: {p[x]: x for x in range(q)} for c, p in code.items()}

    def key(l, u):
        return (q if l is None else l) * (q + 1) + (q if u is None else u)

    for a in range(k + 1):          # rows of the array above row i inside the window
        for b in range(k + 1):      # columns left of j inside the array (capped by window)
            for c in range(k + 1):  # columns right of j inside the array (capped by window)
                cells = [(r, s) for r in range(-a, 1) for s in range(-b, c + 1) if (r < 0 or s <= 0)]
                order = sorted(cells)  # raster order; (0,0) last
                inarr = lambda r, s: -a <= r and -b <= s <= c and (r < 0 or s <= 0) or (r <= 0 and -b <= s <= c and r >= -a)
                # whether a cell position exists in the array (all window positions with r>=-a, -b<=s<=c exist)
                def exists(r, s):
                    if r < -a:
                        return a == k and False or (a == k)  # above the window: exists only if window was cut by size k
                    if s < -b:
                        return b == k
                    if s > c:
                        return c == k
                    return True
                X, Y = {}, {}
                found = [None]

                def ctx_ok(r, s):
                    # context of (r,s): left (r,s-1), up (r-1,s); None if outside the array, unknown if outside window
                    l, u = (r, s - 1), (r - 1, s)
                    def val(p):
                        if p in X:
                            return X[p]
                        return "unk" if exists(*p) else None
                    lv, uv = val(l), val(u)
                    x0, y0 = X[(r, s)], Y[(r, s)]
                    # an unknown neighbour is some letter that may precede x0 (hypothesis: earlier edges valid)
                    Ls = [v for v in range(q) if A[v, x0]] if lv == "unk" else [lv]
                    Us = [v for v in range(q) if A[v, x0]] if uv == "unk" else [uv]
                    return any(key(l1, u1) in code and code[key(l1, u1)][x0] == y0 for l1 in Ls for u1 in Us)

                def consistent(p):
                    r, s = p
                    for nb in ((r, s - 1), (r - 1, s)):
                        if nb in Y:
                            if not B[Y[nb], Y[p]]:
                                return False
                    for nb in ((r, s + 1),):  # a later-placed right neighbour is checked when it is placed
                        pass
                    # x edges among earlier cells (hypothesis), but not the new cell's own edges
                    if p != (0, 0):
                        for nb in ((r, s - 1), (r - 1, s)):
                            if nb in X and not A[X[nb], X[p]]:
                                return False
                    # y edge to the up-right cell placed earlier? up neighbour of (r,s+1) is handled when (r,s+1) placed
                    return ctx_ok(r, s)

                def bt(t):
                    if found[0] is not None:
                        return
                    if t == len(order):
                        x0 = X[(0, 0)]
                        bad = [nb for nb in ((0, -1), (-1, 0)) if nb in X and not A[X[nb], x0]]
                        if bad:
                            found[0] = dict(window=(a, b, c), X=dict(X), Y=dict(Y), bad=bad)
                        return
                    p = order[t]
                    for xv in range(q):
                        for yv in range(q):
                            X[p], Y[p] = xv, yv
                            if consistent(p):
                                # also the y-edge from p's up-right? (r-1,s+1) is not adjacent; nothing to add
                                bt(t + 1)
                            del X[p], Y[p]

                bt(0)
                if found[0] is not None:
                    return False, found[0]
    return True, None


def anchored_code_ctx(Q, F, G, offsets, node_limit=2_000_000, win=(3, 4)):
    """Generalised raster-decodable code: y(i,j) = p[context](x(i,j)), the context being x at the given earlier
    offsets (None outside the array). Constraints from all F-valid windows of size `win`; a hit is only a candidate
    and must be checked by verify_ctx on rectangles (the window argument here is not by itself a proof)."""
    q = Q.q
    B = Q.allowed(G)
    W = window_configs(Q, F, win).astype(int)
    m, n = win
    def ctxs(i, j):
        cols = []
        for di, dj in offsets:
            a, b = i + di, j + dj
            cols.append(W[:, a, b] if (0 <= a < m and 0 <= b < n) else np.full(len(W), q))
        out = np.zeros(len(W), dtype=np.int64)
        for c in cols:
            out = out * (q + 1) + c
        return out
    # only use cells whose context lies inside the window or outside the array on the top/left
    def usable(i, j):
        for di, dj in offsets:
            a, b = i + di, j + dj
            if b >= n:
                return False
            if (a >= 0 and b >= 0) is False and not (a < 0 or b < 0):
                return False
        return True
    cons = set()
    for i in range(m):
        for j in range(n):
            if not usable(i, j):
                continue
            c, x = ctxs(i, j), W[:, i, j]
            for (i2, j2) in ((i, j + 1), (i + 1, j)):
                if i2 < m and j2 < n and usable(i2, j2):
                    c2, x2 = ctxs(i2, j2), W[:, i2, j2]
                    cons |= set(zip(c.tolist(), x.tolist(), c2.tolist(), x2.tolist()))
    freq = collections.Counter([c for c, _, _, _ in cons] + [c for _, _, c, _ in cons])
    order = sorted(freq, key=lambda c: -freq[c])
    pos = {c: k for k, c in enumerate(order)}
    bylast = collections.defaultdict(list)
    for t in cons:
        bylast[max(pos[t[0]], pos[t[2]])].append(t)
    p, nodes = {}, [0]
    def bt(k):
        if k == len(order):
            return True
        c = order[k]
        for s in Q.PERMS:
            nodes[0] += 1
            if nodes[0] > node_limit:
                return False
            p[c] = s
            if all(B[p[c1][x1], p[c2][x2]] for (c1, x1, c2, x2) in bylast[k]) and bt(k + 1):
                return True
            del p[c]
        return False
    ok = bt(0)
    return (dict(p) if ok else None), nodes[0]
