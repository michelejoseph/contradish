"""An open-ended discovery environment (confidential; offline; no model calls).

Objects: words over {0,1,2} and m x n arrays over {0,1,2}. A law is any set F of forbidden ordered pairs (a, b):
in a word, no letter a is followed by b; in an array, no cell a has b to its right or below it. All 2^9 = 512
laws are enumerated: nobody chose a target law, theorem or abstraction.

The environment computes the counts each law gives, finds laws with equal counts that no symmetry explains, tries to
explain each coincidence by a growing set of mechanisms, and keeps checkable certificates.
"""
import itertools

import numpy as np

L = (0, 1, 2)
PAIRS = [(a, b) for a in L for b in L]
PERMS = list(itertools.permutations(L))


def law(mask):
    return frozenset(p for i, p in enumerate(PAIRS) if mask >> i & 1)


def mask_of(F):
    return sum(1 << PAIRS.index(p) for p in F)


def adj(F):
    return np.array([[0 if (a, b) in F else 1 for b in L] for a in L], dtype=object)


def apply_perm(F, s):
    return frozenset((s[a], s[b]) for a, b in F)


def reverse(F):
    return frozenset((b, a) for a, b in F)


def orbit_key(F):
    """Canonical representative under letter permutations and reversal of direction (180-degree rotation)."""
    return min(mask_of(g(apply_perm(F, s))) for s in PERMS for g in (lambda X: X, reverse))


# ---------------------------------------------------------------------------------------------- counting
def words(F, N):
    """a(n) for n = 0..N: words of length n with no forbidden adjacent pair."""
    A = adj(F)
    v = np.ones(3, dtype=object)
    out = [1, 3]
    for _ in range(2, N + 1):
        v = A.dot(v)
        out.append(int(sum(v)))
    return out[: N + 1]


def columns(F, m):
    """Valid columns of height m (no forbidden vertical pair, read top to bottom)."""
    return [c for c in itertools.product(L, repeat=m) if all((c[i], c[i + 1]) not in F for i in range(m - 1))]


def column_matrix(F, m):
    cols = columns(F, m)
    T = np.array([[1 if all((s[r], t[r]) not in F for r in range(m)) else 0 for t in cols] for s in cols],
                 dtype=object)
    return cols, T


def arrays(F, m, N, mod=None):
    """c(m, n) for n = 1..N: m x n arrays with no forbidden horizontal (left-right) or vertical (top-bottom) pair."""
    cols, T = column_matrix(F, m)
    if not cols:
        return [0] * N
    if mod:
        T = (T % mod).astype(np.int64)
        v = np.ones(len(cols), dtype=np.int64)
    else:
        v = np.ones(len(cols), dtype=object)
    out = [int(v.sum() % mod) if mod else int(sum(v))]
    for _ in range(N - 1):
        v = T.dot(v) % mod if mod else T.dot(v)
        out.append(int(v.sum() % mod) if mod else int(sum(v)))
    return out


def equal_for_all_n(seq_fn_a, seq_fn_b, order_a, order_b):
    """Two sequences that each satisfy a linear recurrence of order at most d (the size of their transfer matrix,
    by Cayley-Hamilton) are equal for every n if their first d_a + d_b + 1 terms are equal. Exact integers."""
    N = order_a + order_b + 2
    return seq_fn_a(N) == seq_fn_b(N), N


# ---------------------------------------------------------------------------------------------- explanations
def isomorphic_digraphs(F, G):
    """The allowed-pair digraphs (with loops) are isomorphic: then every word count agrees (1D)."""
    A, B = adj(F), adj(G)
    return any(all(A[a][b] == B[s[a]][s[b]] for a in L for b in L) for s in PERMS)


def periodic_relabeling(F, G, period=2):
    """A position-dependent letter map x(i,j) -> s[(i mod p, j mod p)](x(i,j)) that sends every array avoiding F to
    one avoiding G, bijectively: for every phase, a horizontal pair is forbidden in F iff its image is forbidden in G,
    and likewise vertically. If one exists, the counts agree for every m and n (a local bijection: a proof)."""
    cells = list(itertools.product(range(period), repeat=2))
    for choice in itertools.product(PERMS, repeat=len(cells)):
        s = dict(zip(cells, choice))
        ok = True
        for (i, j) in cells:
            right, down = (i, (j + 1) % period), ((i + 1) % period, j)
            for a, b in PAIRS:
                if ((a, b) in F) != ((s[(i, j)][a], s[right][b]) in G):
                    ok = False
                    break
                if ((a, b) in F) != ((s[(i, j)][a], s[down][b]) in G):
                    ok = False
                    break
            if not ok:
                break
        if ok:
            return s
    return None


def walk_data(F):
    """Main eigenvalues and main angles determine walk counts (Cvetkovic): here, the walk generating function
    1^T (I - xA)^-1 1 as a reduced rational function, computed exactly."""
    import sympy as sp
    x = sp.symbols("x")
    A = sp.Matrix(adj(F).tolist())
    one = sp.ones(3, 1)
    gf = sp.simplify((one.T * (sp.eye(3) - x * A).inv() * one)[0])
    return sp.factor(gf)


def periodic_relabeling_csp(F, G, period=3):
    """The same test as periodic_relabeling, for any period, by backtracking over the p x p phases (a torus of
    phases: right of column p-1 is column 0). Returns the map or None."""
    cells = list(itertools.product(range(period), repeat=2))

    def consistent(s, c):
        i, j = c
        for (di, dj) in ((0, 1), (1, 0)):
            nb = ((i + di) % period, (j + dj) % period)
            if nb in s:
                for a, b in PAIRS:
                    if ((a, b) in F) != ((s[c][a], s[nb][b]) in G):
                        return False
        for (di, dj) in ((0, -1), (-1, 0)):
            pv = ((i + di) % period, (j + dj) % period)
            if pv in s and pv != c:
                for a, b in PAIRS:
                    if ((a, b) in F) != ((s[pv][a], s[c][b]) in G):
                        return False
        return True

    def bt(k, s):
        if k == len(cells):
            return dict(s)
        c = cells[k]
        for p in PERMS:
            s[c] = p
            if consistent(s, c):
                r = bt(k + 1, s)
                if r:
                    return r
            del s[c]
        return None

    return bt(0, {})


def explain(F, G, max_period=3):
    """The smallest mechanism found that maps F-arrays bijectively onto G-arrays, for every size."""
    for target, how in ((G, ""), (reverse(G), " then a 180-degree rotation")):
        if F == target:
            return "identical" + how
        for s in PERMS:
            if apply_perm(F, s) == target:
                return "letter permutation" + how
        for p in range(2, max_period + 1):
            if periodic_relabeling_csp(F, target, p):
                return f"periodic relabeling, period {p}" + how
    return None
