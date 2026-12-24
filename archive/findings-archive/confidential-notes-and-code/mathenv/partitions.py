"""Second transfer domain, not built on words: integer partitions. Problem: two classes of partitions with equal
counts for every n (here: Euler's distinct parts vs odd parts, and partitions with no part repeated more than
d-1 times vs partitions with no part divisible by d). Elementary operations on multisets of parts:
  merge(k): replace k equal parts p by one part k*p;   split(k): replace a part divisible by k by k parts p/k;
  fix(op): apply op until it no longer applies (always in a fixed canonical order: smallest part first).
Programs are fix(op) or compositions of two. Derived step (same as before): each operation has a signature, here
how it changes the number of parts and the sum; the sum must be preserved (derived equation), and if the two
classes have different distributions of the number of parts, every program that preserves the number of parts is
ruled out before search. Verification: bounded only (n <= N) here; no exact all-n certificate is produced in this
domain."""
import collections


def partitions(n, maxp=None):
    if maxp is None: maxp = n
    if n == 0:
        return [()]
    out = []
    for p in range(min(n, maxp), 0, -1):
        for r in partitions(n - p, p):
            out.append((p,) + r)
    return out


def classes(d):
    A = lambda lam: all(v < d for v in collections.Counter(lam).values())      # no part repeated d times
    B = lambda lam: all(p % d for p in lam)                                      # no part divisible by d
    return A, B


def op_merge(k):
    def f(lam):
        c = collections.Counter(lam)
        for p in sorted(c):
            if c[p] >= k:
                c[p] -= k; c[k * p] += 1
                return tuple(sorted(c.elements(), reverse=True)), True
        return lam, False
    f.sig = dict(parts_change=-(k - 1), sum_change=0, name=f"merge{k}")
    return f


def op_split(k):
    def f(lam):
        for i, p in sorted(enumerate(lam), key=lambda t: t[1]):
            if p % k == 0:
                rest = list(lam[:i]) + list(lam[i + 1:]) + [p // k] * k
                return tuple(sorted(rest, reverse=True)), True
        return lam, False
    f.sig = dict(parts_change=+(k - 1), sum_change=0, name=f"split{k}")
    return f


def op_perm():
    def f(lam):
        return lam, False
    f.sig = dict(parts_change=0, sum_change=0, name="identity")
    return f


def fix(op, limit=10000):
    def g(lam):
        for _ in range(limit):
            lam, ch = op(lam)
            if not ch:
                return lam
        return None
    g.sig = dict(op.sig); g.sig["name"] = "fix(" + op.sig["name"] + ")"
    return g


def derived_prune(prog_sig, A, B, N=14):
    """Necessary condition from signatures: if every operation preserves the number of parts, the two classes must
    have the same distribution of the number of parts for every n."""
    if all(s["parts_change"] == 0 for s in prog_sig):
        for n in range(1, N + 1):
            P = partitions(n)
            da = collections.Counter(len(l) for l in P if A(l)); db = collections.Counter(len(l) for l in P if B(l))
            if da != db:
                return False
    return True


def check(prog, A, B, N):
    for n in range(1, N + 1):
        P = partitions(n); SA = [l for l in P if A(l)]; SB = set(l for l in P if B(l))
        imgs = []
        for l in SA:
            x = l
            for f in prog:
                x = f(x)
                if x is None:
                    return False
            imgs.append(x)
        if len(set(imgs)) != len(SA) or set(imgs) != SB:
            return False
    return True


def search(d, derived=True, N=30):
    import time
    t0 = time.perf_counter()
    A, B = classes(d)
    ops = [op_perm()] + [fix(op_merge(k)) for k in (2, 3, 4)] + [fix(op_split(k)) for k in (2, 3, 4)]
    progs = [[o] for o in ops] + [[o1, o2] for o1 in ops for o2 in ops]
    tried = 0; pruned = 0
    for dirn, (X, Y) in (("A->B", (A, B)), ("B->A", (B, A))):
        for prog in progs:
            if derived and not derived_prune([f.sig for f in prog], X, Y):
                pruned += 1; continue
            tried += 1
            if check(prog, X, Y, N):
                return dict(result="found", direction=dirn, program=[f.sig["name"] for f in prog], tried=tried, pruned=pruned, t=time.perf_counter() - t0, verified_up_to=N)
    return dict(result="none", tried=tried, pruned=pruned, t=time.perf_counter() - t0)
