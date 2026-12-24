"""Second independent checker, for raster codes with an arbitrary set K of earlier context offsets.
Written separately from meta.py: patches are produced by a plain recursive enumerator over cells in raster order,
geometry is handled by explicit 'exists' predicates, and the surjectivity induction keeps a different state
(all existing cells in rows i-R..i-1 over columns j-R..j+R, plus the current row up to j-1)."""
import itertools

NONE = None


def allowed(q, forb):
    fb = set(map(tuple, forb))
    return [[(a, b) not in fb for b in range(q)] for a in range(q)]


def enum(q, A, cells):
    """All assignments to `cells` (list of (r,c), any order) valid on every adjacent pair inside the set."""
    cells = sorted(cells)
    cs = set(cells)
    out = []
    val = {}
    def rec(t):
        if t == len(cells):
            out.append(dict(val)); return
        r, c = cells[t]
        for x in range(q):
            if (r, c - 1) in val and not A[val[(r, c - 1)]][x]: continue
            if (r - 1, c) in val and not A[val[(r - 1, c)]][x]: continue
            val[(r, c)] = x
            rec(t + 1)
            del val[(r, c)]
    rec(0)
    return out


def kcode(q, vals):
    k = 0
    for v in vals:
        k = k * (q + 1) + (q if v is NONE else v)
    return k


def sound(q, S, T, K, code):
    A, B = allowed(q, S), allowed(q, T)
    up = max([-a for a, _ in K] + [0]); lf = max([-b for _, b in K] + [0]); rt = max([b for _, b in K] + [0])
    fails = 0
    for horiz in (True, False):
        e2 = (0, 1) if horiz else (1, 0)
        for top in range(up + 1):
            for left in range(lf + 1):
                for right in range(rt + 2):
                    # frame origin: edge cell p = (top, left); array covers rows >= 0, cols 0 .. left+right+?
                    ncols = left + 1 + right + (1 if horiz else 0)
                    nrows = top + 1 + (0 if horiz else 1)
                    cells = [(r, c) for r in range(nrows) for c in range(ncols)]
                    p = (top, left); p2 = (top + e2[0], left + e2[1])
                    for v in enum(q, A, cells):
                        def ctx(cell):
                            return kcode(q, [v.get((cell[0] + a, cell[1] + b), NONE)
                                             if 0 <= cell[0] + a < nrows and 0 <= cell[1] + b < ncols else NONE for a, b in K])
                        k1, k2 = ctx(p), ctx(p2)
                        if k1 not in code or k2 not in code:
                            fails += 1; continue
                        if not B[code[k1][v[p]]][code[k2][v[p2]]]:
                            fails += 1
    return fails


def onto(q, S, T, K, code, R=2, right=0):
    """Raster induction. Window (frame coords): rows 0..a-1 above the current row a, columns 0..b+right, current
    cell (a,b). a<R / b<R mean the array's top / left edge lies at the window edge. Cells outside the window that
    exist make an image existential (any letter)."""
    A, B = allowed(q, S), allowed(q, T)
    inv = {k: {p[x]: x for x in range(q)} for k, p in code.items()}
    bad = 0
    for a in range(R + 1):
        for b in range(R + 1):
            cells = [(r, c) for r in range(a) for c in range(b + right + 1)] + [(a, c) for c in range(b)]
            def exists(r, c):
                return (r >= 0 or a == R) and (c >= 0 or b == R)   # columns to the right always exist
            for v in enum(q, A, cells):
                def images(cell):
                    opts = [[]]
                    for da, db in K:
                        t = (cell[0] + da, cell[1] + db)
                        if t in v: choices = [v[t]]
                        elif exists(*t): choices = list(range(q))
                        else: choices = [NONE]
                        opts = [o + [ch] for o in opts for ch in choices]
                    return {code[kcode(q, o)][v[cell]] for o in opts if kcode(q, o) in code}
                nb = [t for t in ((a, b - 1), (a - 1, b)) if t in v]
                ims = [images(t) for t in nb]
                if any(not s for s in ims):
                    continue
                ctx = []
                for da, db in K:
                    t = (a + da, b + db)
                    if t in v: ctx.append(v[t])
                    elif exists(*t): return -1          # window too small for this K
                    else: ctx.append(NONE)
                k = kcode(q, ctx)
                if k not in code:
                    if any(all(A[v[t]][x] for t in nb) for x in range(q)):
                        bad += 1
                    continue
                for y in range(q):
                    if not all(any(B[w][y] for w in s) for s in ims):
                        continue
                    x = inv[k][y]
                    if not all(A[v[t]][x] for t in nb):
                        bad += 1
    return bad
