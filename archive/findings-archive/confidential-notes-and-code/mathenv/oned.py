"""Transfer domain: words (1D) avoiding forbidden letter pairs. Problem: prove two laws have equal numbers of words
of every length. Method family: sequential code y_i = p[x_{i-1},...,x_{i-k}](x_i), absent before the start.
Soundness and surjectivity certificates are exact for words of every length (induction along the word).
Shares no code with the 2D modules."""
import itertools
import numpy as np

PERMS = [tuple(p) for p in itertools.permutations(range(4))]


def allowed(q, mask):
    """Law as a 16-bit mask of forbidden pairs (a,b): bit a*q+b."""
    return np.array([[not (mask >> (a * q + b)) & 1 for b in range(q)] for a in range(q)], dtype=bool)


def counts(A, N):
    v = np.ones(len(A), dtype=object)
    out = [int(v.sum())]
    M = A.astype(object)
    for _ in range(N - 1):
        v = M.T.dot(v)
        out.append(int(sum(v)))
    return tuple(out)


def words(A, n, left=None):
    q = len(A)
    ws = [()]
    for i in range(n):
        ws = [w + (c,) for w in ws for c in range(q) if not w or A[w[-1], c]]
    return ws


def key(ctx, q):
    k = 0
    for v in ctx:
        k = k * (q + 1) + (q if v is None else v)
    return k


def constraints(A, k):
    """(ctx1, x1, ctx2, x2) for every image pair: a valid window of length k+2 (or shorter at the start)."""
    q = len(A)
    cons = set()
    for start in range(k + 1):          # number of letters before the pair that exist (0..k)
        for w in words(A, start + 2):
            pre = list(w[:start]); x1, x2 = w[start], w[start + 1]
            hist1 = ([None] * k + pre)[-k:] if k else []
            hist2 = ([None] * k + pre + [x1])[-k:] if k else []
            cons.add((key(hist1[::-1], q), x1, key(hist2[::-1], q), x2))
    return cons


def solve(A, B, k, node_limit=200000):
    q = len(A)
    cons = constraints(A, k)
    keys = sorted({c[0] for c in cons} | {c[2] for c in cons})
    by = {}
    for (k1, x1, k2, x2) in cons:
        by.setdefault((k1, k2), []).append((x1, x2))
    nodes = [0]
    assign = {}

    def ok(k1, s1, k2, s2):
        return all(B[PERMS[s1][x1], PERMS[s2][x2]] for x1, x2 in by.get((k1, k2), ()))

    def bt(i):
        if i == len(keys):
            return True
        kk = keys[i]
        for s in range(len(PERMS)):
            nodes[0] += 1
            if nodes[0] > node_limit:
                return None
            assign[kk] = s
            if ok(kk, s, kk, s) and all(ok(kk, s, k2, assign[k2]) and ok(k2, assign[k2], kk, s) for k2 in assign if k2 != kk):
                r = bt(i + 1)
                if r:
                    return True
                if r is None:
                    del assign[kk]
                    return None
            del assign[kk]
        return False
    r = bt(0)
    code = {kk: PERMS[s] for kk, s in assign.items()} if r else None
    return code, nodes[0], ("sat" if r else ("capped" if r is None else "unsat"))


def onto(A, B, k, code):
    """Every B-valid word decodes to an A-valid word: induction with state = last k decoded letters."""
    q = len(A)
    inv = {kk: {p[x]: x for x in range(q)} for kk, p in code.items()}
    for start in range(k + 2):          # start = k+1 stands for every longer prefix (only its last k+1 matter)
        for w in words(A, start):
            hist = ([None] * k + list(w))[-k:] if k else []
            # image of the previous letter
            if w:
                h_prev = ([None] * k + list(w[:-1]))[-k:] if k else []
                kp = key(h_prev[::-1], q)
                if kp not in code:
                    return False
                y_prev = code[kp][w[-1]]
            kk = key(hist[::-1], q)
            if kk not in code:
                return False
            for y in range(q):
                if w and not B[y_prev, y]:
                    continue
                x = inv[kk][y]
                if w and not A[w[-1], x]:
                    return False
    return True


def brute(A, B, k, code, N=8):
    q = len(A)
    for n in range(1, N + 1):
        W = words(A, n); imgs = set()
        for w in W:
            y = tuple(code[key((([None] * k + list(w[:i]))[-k:] if k else [])[::-1], q)][w[i]] for i in range(n))
            if not all(B[y[i], y[i + 1]] for i in range(n - 1)):
                return False
            imgs.add(y)
        if len(imgs) != len(W) or len(W) != len(words(B, n)):
            return False
    return True
