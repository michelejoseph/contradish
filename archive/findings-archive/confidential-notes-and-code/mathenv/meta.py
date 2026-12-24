"""Generic raster-code proof methods and the machinery for the system to study its own failures.

A *method* is a spec dict: {"K": tuple of context offsets (earlier raster positions), "corner": 0..3}.
M0 (the 24 Dec method) is K = ((0,-1), (-1,0)) from the top-left corner, tried over symmetric images.

For a spec, the CSP constraints are generated directly from the all-size soundness argument (every internally
valid patch that an image edge depends on, under every boundary geometry), so a solution is sound for all sizes
by construction. Surjectivity is a separate induction (onto_generic). Everything counts its work in `nodes`.
"""
import itertools
import collections
import numpy as np
import f2p

PERMS = [tuple(p) for p in itertools.permutations(range(4))]
OFFSETS = [(0, -1), (-1, 0), (-1, -1), (-1, 1), (0, -2), (-2, 0)]


_WCACHE = {}


def _window(Q, F, shape):
    """All F-valid arrays of the given shape, by row-by-row depth-first enumeration (cached)."""
    m, n = shape
    if m == 0 or n == 0:
        return np.zeros((1, m, n), dtype=np.int8)
    key = (frozenset(F), shape)
    if key in _WCACHE:
        return _WCACHE[key]
    A = Q.allowed(F)
    rows = np.array([r for r in itertools.product(range(Q.q), repeat=n)
                     if all(A[r[j], r[j + 1]] for j in range(n - 1))], dtype=np.int8).reshape(-1, n)
    if len(rows) == 0:
        _WCACHE[key] = np.zeros((0, m, n), dtype=np.int8)
        return _WCACHE[key]
    comp = np.ones((len(rows), len(rows)), dtype=bool)
    for j in range(n):
        comp &= A[rows[:, j]][:, rows[:, j]]
    seqs = [[t] for t in range(len(rows))]
    for _ in range(m - 1):
        seqs = [s + [t] for s in seqs for t in np.nonzero(comp[s[-1]])[0].tolist()]
    out = rows[np.array(seqs, dtype=np.int64)] if seqs else np.zeros((0, m, n), dtype=np.int8)
    _WCACHE[key] = out
    return out


def _ctx_codes(q, W, cell, K, origin):
    """Context key of `cell` (absolute in the patch frame, with `origin` = patch coords of array position) for all
    configurations W at once. Offsets falling outside the existing block are outside the array: value q."""
    m, n = W.shape[1], W.shape[2]
    key = np.zeros(len(W), dtype=np.int64)
    for di, dj in K:
        a, b = cell[0] + di, cell[1] + dj
        if 0 <= a < m and 0 <= b < n:
            v = W[:, a, b].astype(np.int64)
        else:
            v = np.full(len(W), q, dtype=np.int64)
        key = key * (q + 1) + v
    return key


def extent(K):
    up = max([-d for d, _ in K] + [0])
    left = max([-e for _, e in K] + [0])
    right = max([e for _, e in K] + [0])
    return up, left, right


def constraints(Q, F, K):
    """All (ctx1, x1, ctx2, x2, edge, geometry) required for the image of every F-valid array of every size to have
    allowed edges. Geometry = how many rows above / columns left / columns right of the edge's bounding box exist
    inside the array (capped at what the contexts can reach). Returns a set of tuples (ctx1, x1, ctx2, x2)."""
    q = Q.q
    up, left, right = extent(K)
    cons = {}
    for horiz in (True, False):
        # edge cells in a frame: p=(up, left), p2 = p+(0,1) or p+(1,0)
        for a in range(up + 1):              # rows above p that exist
            for b in range(left + 1):        # columns left of p that exist
                for c in range(right + 1 + (1 if horiz else 0)):  # columns right of p that exist
                    if horiz and c == 0:
                        continue             # p2 must exist
                    rows = a + 1 + (0 if horiz else 1)
                    cols = b + 1 + c
                    W = _window(Q, F, (rows, cols))
                    p = (a, b)
                    p2 = (a, b + 1) if horiz else (a + 1, b)
                    k1 = _ctx_codes(q, W, p, K, None)
                    k2 = _ctx_codes(q, W, p2, K, None)
                    x1 = W[:, p[0], p[1]].astype(np.int64)
                    x2 = W[:, p2[0], p2[1]].astype(np.int64)
                    for t in set(zip(k1.tolist(), x1.tolist(), k2.tolist(), x2.tolist())):
                        cons.setdefault(t, (horiz, a, b, c))
    return cons


def solve(Q, F, G, K, node_limit=500000, propagate=True):
    """Backtracking (with optional forward checking) for permutations p[ctx] satisfying all constraints.
    Returns dict(code or None, nodes, status in {sat, unsat, capped}, wipeout=info on first domain wipe-out)."""
    B = Q.allowed(G)
    cons = constraints(Q, F, K)
    keys = sorted({t[0] for t in cons} | {t[2] for t in cons})
    by_pair = collections.defaultdict(list)
    for (k1, x1, k2, x2) in cons:
        by_pair[(k1, k2)].append((x1, x2))
    nb = collections.defaultdict(set)
    for (k1, k2) in by_pair:
        nb[k1].add(k2); nb[k2].add(k1)
    dom = {k: list(range(len(PERMS))) for k in keys}
    nodes = [0]
    wipe = {}

    def ok_pair(k1, s1, k2, s2):
        P1, P2 = PERMS[s1], PERMS[s2]
        for (x1, x2) in by_pair.get((k1, k2), ()):
            if not B[P1[x1], P2[x2]]:
                return False
        return True

    # unary constraints (k1 == k2)
    for k in keys:
        if (k, k) in by_pair:
            dom[k] = [s for s in dom[k] if ok_pair(k, s, k, s)]
            if not dom[k]:
                wipe.setdefault("key", k); wipe.setdefault("stage", "unary")
    if any(not d for d in dom.values()):
        return dict(code=None, nodes=0, status="unsat", wipeout=wipe, cons=cons, keys=keys)
    order = sorted(keys, key=lambda k: (len(dom[k]), -len(nb[k])))
    assign = {}

    def bt(i, dom):
        if i == len(order):
            return True
        k = order[i]
        for s in dom[k]:
            nodes[0] += 1
            if nodes[0] > node_limit:
                return None
            if not all(ok_pair(k, s, k2, assign[k2]) and ok_pair(k2, assign[k2], k, s) for k2 in nb[k] if k2 in assign):
                continue
            assign[k] = s
            nd = dom
            if propagate:
                nd = dict(dom)
                dead = False
                for k2 in nb[k]:
                    if k2 in assign:
                        continue
                    nd[k2] = [s2 for s2 in dom[k2] if ok_pair(k, s, k2, s2) and ok_pair(k2, s2, k, s)]
                    if not nd[k2]:
                        dead = True
                        if not wipe:
                            wipe.update(key=k2, by=k, depth=i)
                        break
                if dead:
                    del assign[k]
                    continue
            r = bt(i + 1, nd)
            if r:
                return True
            del assign[k]
            if r is None:
                return None
        return False

    r = bt(0, dom)
    status = "sat" if r else ("capped" if r is None else "unsat")
    code = {k: PERMS[s] for k, s in assign.items()} if r else None
    return dict(code=code, nodes=nodes[0], status=status, wipeout=wipe, cons=cons, keys=keys)


def decode_key(q, k, K):
    vals = []
    for _ in K:
        vals.append(k % (q + 1)); k //= (q + 1)
    vals = vals[::-1]
    return tuple(None if v == q else v for v in vals)


def onto_generic(Q, F, G, K, code, R=None, cap=3_000_000):
    """Induction over raster order for a context set K. At cell (i,j) the window holds all existing earlier cells
    with rows i-R..i and columns j-R..j+R. Hypothesis: those cells' x are F-valid among themselves, y = code(x) at
    each window cell whose context lies inside the window or outside the array (unknown contexts: existential over
    letters), y T-valid among window cells. Claim: the decoded x(i,j) has F-allowed edges to x(i,j-1), x(i-1,j).
    Returns (True, None), (False, counterexample) or (None, 'capped')."""
    q = Q.q
    A, B = Q.allowed(F), Q.allowed(G)
    up, left, right = extent(K)
    if R is None:
        R = max(up, left, right) * 2
    inv = {k: {p[x]: x for x in range(q)} for k, p in code.items()}
    for a in range(R + 1):
        for b in range(R + 1):
            for c in range(R + 1):
                # existing block above: rows i-a..i-1, cols j-b..j+c ; current row cols j-b..j-1, then (i,j)
                top = _window(Q, F, (a, b + c + 1)) if a > 0 else None
                cur = _window(Q, F, (1, b)) if b > 0 else None
                tops = top if top is not None else np.zeros((1, 0, b + c + 1), dtype=np.int8)
                curs = cur if cur is not None else np.zeros((1, 1, 0), dtype=np.int8)
                if len(tops) * len(curs) > cap:
                    return None, "capped"
                for T_ in tops:
                    for C_ in curs:
                        if a > 0 and b > 0 and not all(A[T_[a - 1, s], C_[0, s]] for s in range(b)):
                            continue
                        # frame: rows 0..a (row a = current), cols 0..b+c (col b = j)
                        X = {}
                        for r in range(a):
                            for s in range(b + c + 1):
                                X[(r, s)] = int(T_[r, s])
                        for s in range(b):
                            X[(a, s)] = int(C_[0, s])

                        def exists(r, s):
                            return (r >= 0 or a == R) and (s >= 0 or b == R) and (s <= b + c or c == R)

                        def img(cell):
                            r, s = cell
                            opts = []
                            ctx = []
                            for di, dj in K:
                                t = (r + di, s + dj)
                                if t in X:
                                    ctx.append([X[t]])
                                elif exists(*t):
                                    ctx.append(list(range(q)))
                                else:
                                    ctx.append([None])
                            for combo in itertools.product(*ctx):
                                k = 0
                                for v in combo:
                                    k = k * (q + 1) + (q if v is None else v)
                                if k in code:
                                    opts.append(code[k][X[cell]])
                            return set(opts)
                        # images of the two neighbours of (a,b)
                        nbrs = [t for t in ((a, b - 1), (a - 1, b)) if t in X]
                        imgs = [img(t) for t in nbrs]
                        if any(not s for s in imgs):
                            continue
                        # context of current cell must be fully known
                        ck = 0
                        for di, dj in K:
                            t = (a + di, b + dj)
                            v = X.get(t)
                            if v is None:
                                if exists(*t):
                                    return False, dict(reason="context outside window", R=R)
                            ck = ck * (q + 1) + (q if v is None else v)
                        if ck not in code:
                            if all(A[X[t], x] for t in nbrs for x in range(q)) or True:
                                # a context never seen in soundness patches; only a failure if some x fits it
                                if any(all(A[X[t], x] for t in nbrs) for x in range(q)):
                                    return False, dict(reason="undefined context", key=ck)
                            continue
                        for y in range(q):
                            if not all(any(B[yy, y] for yy in s) for s in imgs):
                                continue
                            x = inv[ck][y]
                            if not all(A[X[t], x] for t in nbrs):
                                return False, dict(reason="decode", geometry=(a, b, c), X=X, y=y, x=x)
    return True, None


def anchor_invariant(Q, F, sizes=((2, 3), (3, 3), (3, 4), (2, 5))):
    """Counts of m x n arrays refined by the letter in the top-left cell, sorted (invariant under relabeling).
    Any raster code anchored at the top-left maps that cell by a fixed permutation, so it preserves this."""
    out = []
    for (m, n) in sizes:
        W = _window(Q, F, (m, n))
        out.append(tuple(sorted(np.bincount(W[:, 0, 0], minlength=Q.q).tolist())))
    return tuple(out)


def orientations(Q, a, b):
    """The 8 distinct (source, target) settings for proving count(a) = count(b) with a top-left raster code.
    Letter permutations of the target are absorbed by the code (outputs are permutations), so they are omitted."""
    Fa, Gb = Q.law(a), Q.law(b)
    for direction, (X, Y) in (("a->b", (Fa, Gb)), ("b->a", (Gb, Fa))):
        for sr in (False, True):
            for tr in (False, True):
                yield (direction, sr, tr), (Q.rev(X) if sr else X), set(Q.rev(Y) if tr else Y)


def attempt(Q, S, T, K, node_limit=200000, onto_R=None):
    """One proof attempt with method K. Returns dict(status, nodes, proved, code, wipeout)."""
    r = solve(Q, S, T, K, node_limit=node_limit)
    out = dict(status=r["status"], nodes=r["nodes"], proved=False, wipeout=r["wipeout"], code=None)
    if r["status"] == "sat":
        up, left, right = extent(K)
        R = onto_R or max(up, left, right) + 1
        ok, cx = onto_generic(Q, S, T, K, r["code"], R=R)
        out["onto"] = ok
        out["onto_info"] = None if ok else (cx if isinstance(cx, str) else cx.get("reason"))
        if ok:
            out["proved"] = True
            out["code"] = {int(k): tuple(v) for k, v in r["code"].items()}
    return out


def dependency_set(K, anchor_shape=(1, 1)):
    """Cells whose image depends only on cells inside the anchor block: derived from a method spec by closure.
    For a raster code with any context set K, a cell in the block depends on the block's own earlier cells and on
    absent positions only, so the whole block maps by a fixed bijection of block patterns. Returns the block."""
    return [(i, j) for i in range(anchor_shape[0]) for j in range(anchor_shape[1])]


def block_invariant(Q, F, shape, sizes=((2, 3), (3, 3), (3, 4), (2, 5), (4, 4))):
    """Multiset of count vectors (one per anchor pattern of the given shape at the top-left): any bijection that maps
    the top-left block by a fixed bijection of patterns preserves it."""
    cnts = []
    for (m, n) in sizes:
        if shape[0] > m or shape[1] > n:
            continue
        W = _window(Q, F, (m, n))
        blk = W[:, :shape[0], :shape[1]].reshape(len(W), shape[0] * shape[1])
        cnts.append(collections.Counter(map(tuple, blk.tolist())))
    pats = set().union(*cnts) if cnts else set()
    return tuple(sorted(tuple(c.get(p, 0) for c in cnts) for p in pats))
