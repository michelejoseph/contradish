"""Independent reproduction and checks of the audited package's computations and bounds.

Pure Python 3 (math, itertools, fractions); numpy is used only to run the package's own checks.py, which is executed
unchanged on a scratch copy so the preserved originals in package/ are never written to.

    python3 research/withdrawal-exercisability/independent_checks.py

Sections:
  R   reproduce package checks.py and compare its output with the package's RESULTS.txt
  C7  verify the 355-word file; orbit (382,7) min-max circular distance; binning threshold
  H   enumerate odd quadruples with squares summing to 2396; note the vacuous assert
  G   geometric bound: g concave; g(c) < log2 c + 2 for all c >= 1 (strictly stronger than T2'); inverse form vs
      T2' and vs Massey's 2^(h-2)+1; prefix-free advice is needed
  S   storage: asymmetric false-accept / false-reject bound; external reacquisition and survivor cut-set counts
"""
import hashlib
import itertools
import math
import os
import random
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
PKG = os.path.join(HERE, "package")
OUT = []
FAIL = []


def say(*a):
    s = " ".join(str(x) for x in a)
    OUT.append(s)
    print(s)


def check(cond, label):
    say(("PASS " if cond else "FAIL ") + label)
    if not cond:
        FAIL.append(label)


def log2(x):
    return math.log2(x)


def h2(p):
    return 0.0 if p in (0, 1) else -p * log2(p) - (1 - p) * log2(1 - p)


# ---------------------------------------------------------------- R
def reproduce():
    tmp = tempfile.mkdtemp(prefix="pkgrun_")
    shutil.copy(os.path.join(PKG, "checks.py"), tmp)
    r = subprocess.run([sys.executable, "-I", "checks.py"], cwd=tmp, capture_output=True, text=True, timeout=900)
    got = r.stdout.strip().splitlines()
    want = open(os.path.join(PKG, "RESULTS.txt")).read().strip().splitlines()
    check(r.returncode == 0, "R  package checks.py exits 0")
    check(got == want, "R  package checks.py output identical to RESULTS.txt (%d lines)" % len(want))
    a = open(os.path.join(tmp, "c7_382_7.txt"), "rb").read()
    b = open(os.path.join(PKG, "c7_382_7.txt"), "rb").read()
    check(a == b, "R  regenerated c7_382_7.txt byte-identical to the package's file")
    shutil.rmtree(tmp)


# ---------------------------------------------------------------- C7
def c7():
    words = [tuple(int(x) for x in ln.split()) for ln in open(os.path.join(PKG, "c7_382_7.txt")) if ln.strip()]
    check(len(words) == 355 and len(set(words)) == 355 and all(len(w) == 5 and all(0 <= x < 7 for x in w)
                                                              for w in words),
          "C7 file: 355 distinct words in Z7^5")

    def adjacent(u, v):  # strong product of C7: every coordinate equal or +-1 mod 7, u != v
        return u != v and all((a - b) % 7 in (0, 1, 6) for a, b in zip(u, v))
    bad = sum(adjacent(u, v) for u, v in itertools.combinations(words, 2))
    check(bad == 0, "C7 file: independent in C7^(x5) (%d adjacent pairs among %d)" % (bad, 355 * 354 // 2))

    m, a = 382, 7
    def cd(x):
        x %= m
        return min(x, m - x)
    mm = min(max(cd(t * pow(a, j, m)) for j in range(5)) for t in range(1, m))
    say("C7 orbit (382,7): min over t of max-coordinate circular distance = %d" % mm)
    check(mm == 108, "C7 orbit (382,7) independent in C_{108,382}^5 as Polak-Schrijver state, and not at 109")
    # binning q = floor(7x/m): a coordinate distance d guarantees bins differ by 2..5 iff d >= ceil(2m/7)
    need = math.ceil(2 * m / 7)
    x, y = 0, 2 * m // 7  # distance floor(2m/7) = 109
    qb = lambda z: (7 * (z % m)) // m  # noqa: E731
    check((qb(y) - qb(x)) % 7 in (1, 6), "C7 distance floor(2m/7)=%d can bin to adjacent symbols (0 -> %d): "
          "the sweep's threshold does not guarantee a C7 independent set" % (y, qb(y)))
    ok = all((qb(u) - qb(u + d)) % 7 not in (0, 1, 6) for d in range(need, m - need + 1) for u in range(m))
    check(ok, "C7 distance >= ceil(2m/7)=%d (and <= m-%d) always bins to non-adjacent symbols" % (need, need))
    # sweep's criterion vs PS: how far below floor(2m/7) the best orbit of each m lies
    best = []
    for mm_ in range(350, 401):
        bb = 0
        for aa in range(2, mm_ // 2 + 1):
            v = min(max(min((t * pow(aa, j, mm_)) % mm_, mm_ - (t * pow(aa, j, mm_)) % mm_) for j in range(5))
                    for t in range(1, mm_))
            bb = max(bb, v)
        best.append((mm_, bb, 2 * mm_ // 7))
    passing = [b for b in best if b[1] >= b[2]]
    gaps = sorted(b[2] - b[1] for b in best)
    say("C7 sweep m=350..400: best min-max distance per m vs floor(2m/7): %d m pass; gap min %d, max %d"
        % (len(passing), gaps[0], gaps[-1]))
    say("    at m=382 best=%d, floor(2m/7)=%d, ceil(2m/7)=%d" % (dict((b[0], b[1]) for b in best)[382], 109, need))
    check(len(passing) == 0, "C7 null sweep reproduced independently (0 orbits reach floor(2m/7))")


# ---------------------------------------------------------------- H
def hadamard():
    n = 599
    sols = [q for q in itertools.combinations_with_replacement(range(1, 50, 2), 4) if sum(x * x for x in q) == 4 * n]
    check(len(sols) == 28, "H  28 sorted positive odd quadruples with sum of squares 2396 (independent enumeration)")
    check(all(x <= n for q in sols for x in q), "H  every row sum <= 599 (realisable as a +-1 row sum of length 599)")
    say("    note: checks.py's assert sum(((599-x)//2)**2) >= 0 is vacuous (a sum of squares); it filters nothing")
    return sols


# ---------------------------------------------------------------- G
def g(c):
    # c log2 c - (c-1) log2 (c-1), written stably: log2 c + (c-1) log2(1 + 1/(c-1))
    return 0.0 if c == 1 else log2(c) + (c - 1) * math.log1p(1 / (c - 1)) / math.log(2)


def ginv(h):
    lo, hi = 1.0, 2.0
    while g(hi) < h:
        hi *= 2
    for _ in range(200):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if g(mid) < h else (lo, mid)
    return (lo + hi) / 2


def geometric():
    cs = [1 + 10 ** (e / 50) for e in range(-400, 601)] + [1.0, 1.5, 2.0]  # c - 1 from 1e-8 to 1e12
    gaps = [log2(c) + 2 - g(c) for c in cs]
    check(min(gaps) > 2 - log2(math.e) - 1e-9, "G  log2 c + 2 - g(c) > 2 - log2 e = %.4f on %d points in [1, 1e12]"
          % (2 - log2(math.e), len(cs)))
    d = [(c - 1) * math.log1p(1 / (c - 1)) for c in sorted(cs) if c > 1]
    check(all(x < y + 1e-15 for x, y in zip(d, d[1:])) and d[-1] < 1,
          "G  (c-1) ln(c/(c-1)) increases to 1, so the per-round gap decreases to 2 - log2 e and is never attained")
    check(abs(g(1.0)) < 1e-12 and abs(log2(1.0) + 2 - 2) < 1e-12, "G  at c=1 the gap is exactly 2 bits")
    # second derivative sign, finite differences
    sec = [(g(c + 1e-4) - 2 * g(c) + g(c - 1e-4)) / 1e-8 for c in (1.01, 1.5, 3, 10, 100)]
    check(all(s < 0 for s in sec), "G  g is concave (finite differences at 1.01..100)")
    # constraint-set witness: satisfies T2' but violates the nonlinear bound
    K, c, adv, H = 1, 1.0, 0.0, 1.5
    check(log2(c) + adv >= H - 2 * K and g(c) + adv < H, "G  (K=1,c=1,advice=0,H=1.5) satisfies T2' and violates "
          "the nonlinear bound: the new constraint set is strictly smaller")
    # inverse forms
    hs = [i / 20 for i in range(0, 41 * 20)]
    t2 = all(ginv(h) > 2 ** (h - 2) for h in hs if h > 0)
    check(t2, "G  g^-1(h) > 2^(h-2) for all h in (0, 41]: the nonlinear inverse beats T2' inverted")
    ms = [ginv(h) - (2 ** (h - 2) + 1) for h in hs if h >= 2]
    say("    vs Massey 2^(h-2)+1 (h>=2): min difference %.3e at h=2 (equal: g(2)=2); positive above" % min(ms))
    check(min(ms) > -1e-9 and all(x > 0 for x in ms[1:]), "G  g^-1(h) >= 2^(h-2)+1 for h>=2, equality only at h=2")
    say("    asymptotically g^-1(h) ~ 2^h/e + 1/2 (ratio at h=40: %.6f)" % (ginv(40) / (2 ** 40 / math.e + 0.5)))
    # exactness of the geometric step on random distributions (independent of checks.py)
    rng = random.Random(11)
    worst = 0.0
    for _ in range(4000):
        n = rng.randint(1, 60)
        w = [rng.random() ** rng.choice([1, 3, 8]) for _ in range(n)]
        s = sum(w)
        p = [x / s for x in w]
        H = -sum(x * log2(x) for x in p if x > 0)
        mean = sum((i + 1) * x for i, x in enumerate(p))
        worst = max(worst, H - g(mean))
    check(worst <= 1e-9, "G  H(C) <= g(E C) on 4000 random pmfs on {1..60} (max excess %.2e)" % worst)
    # prefix-free advice is needed: non-prefix code {"", "0", "1"} for 3 equiprobable targets
    Hr, EA = log2(3), (0 + 1 + 1) / 3
    check(g(1) + EA < Hr, "G  without prefix-free advice the bound fails: H=log2 3=%.3f > g(1)+E|A|=%.3f" % (Hr, EA))


# ---------------------------------------------------------------- S
def Ibin(a, b):
    """I(X;Y), X ~ Bern(1/2); false accept a = P(Y=1|X=0), false reject b = P(Y=0|X=1)."""
    return h2((1 + a - b) / 2) - (h2(a) + h2(b)) / 2


def storage():
    check(all(abs(Ibin(e, e) - (1 - h2(e))) < 1e-12 for e in (0.0, 0.01, 0.1, 0.3, 0.5)),
          "S  symmetric case reduces to the package's 1 - h2(e)")
    # convexity in the channel (needed to pass from per-query to average error rates): random midpoint tests
    rng = random.Random(5)
    viol = 0
    for _ in range(20000):
        a1, b1, a2, b2, t = (rng.random() for _ in range(5))
        lhs = Ibin(t * a1 + (1 - t) * a2, t * b1 + (1 - t) * b2)
        rhs = t * Ibin(a1, b1) + (1 - t) * Ibin(a2, b2)
        viol += lhs > rhs + 1e-12
    check(viol == 0, "S  I(alpha,beta) jointly convex on 20000 random chords (mutual information convex in channel)")
    say("    per-query bits needed with no false accepts (alpha=0):")
    for b in (0.0, 0.1, 0.25, 0.5, 0.75, 0.9, 1.0):
        say("      beta=%.2f -> %.4f bits/query" % (b, Ibin(0.0, b)))
    check(abs(Ibin(0.0, 1.0)) < 1e-12 and abs(Ibin(1.0, 0.0)) < 1e-12, "S  always-reject and always-accept need 0 bits")
    check(Ibin(0.0, 0.5) > 0.3, "S  zero false accepts with half the true exits missed still needs 0.311 bits/query")
    # exhaustive small check of the per-query lower bound: every deterministic s-bit summary of N=3 bits
    N = 3
    xs = list(itertools.product([0, 1], repeat=N))
    worst = 0
    for s in (1, 2):
        for enc in itertools.product(range(2 ** s), repeat=len(xs)):
            # optimal decoder per (message, query) for the false-accept-weighted risk: say 1 iff P(X_i=1|M) >= 1/2
            fa = fr = 0.0
            for i in range(N):
                for msg in set(enc):
                    group = [x for x, e in zip(xs, enc) if e == msg]
                    ones = sum(x[i] for x in group)
                    say1 = ones * 2 >= len(group)
                    fa += (len(group) - ones) * say1
                    fr += ones * (not say1)
            a = fa / (N * len(xs) / 2)
            b = fr / (N * len(xs) / 2)
            worst = max(worst, N * Ibin(a, b) - s)
    check(worst <= 1e-9, "S  exhaustive N=3, s in {1,2}: N*I(alpha,beta) <= s for every deterministic encoder "
          "(max excess %.2e)" % worst)
    say("    external reacquisition (exactly-k queries, store on domain set D*, |D*|=r): memory must answer the")
    say("    C(m-r, k-r) queries whose failure set contains every replica; examples:")
    for m, k, r in ((10, 3, 1), (10, 3, 2), (10, 3, 3), (10, 3, 4), (20, 5, 1)):
        say("      m=%d k=%d r=%d: %d of %d queries (%.3f)" % (m, k, r, math.comb(m - r, k - r) if r <= k else 0,
                                                             math.comb(m, k),
                                                             (math.comb(m - r, k - r) if r <= k else 0) / math.comb(m, k)))
    # exhaustive check of the survivor cut-set statement on a tiny instance: queries containing domain d have
    # arbitrary answers (the layer construction restricts to them), so no storage outside {d}... is avoidable
    m, k = 5, 2
    layer = [frozenset(F) for F in itertools.combinations(range(m), k)]
    cont0 = [F for F in layer if 0 in F]
    realised = set()
    for mask in range(1 << len(cont0)):
        plans = [frozenset(range(m)) - F for j, F in enumerate(cont0) if mask >> j & 1]
        prof = tuple(any(not (P & F) for P in plans) for F in cont0)
        realised.add(prof)
    check(len(realised) == 2 ** len(cont0), "S  m=5,k=2: all 2^%d answer vectors on queries containing domain 0 are "
          "realisable, so a store on domain 0 cannot replace %d bits held elsewhere" % (len(cont0), len(cont0)))


def sha(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


if __name__ == "__main__":
    say("package file hashes (sha256):")
    for f in sorted(os.listdir(PKG)):
        say("  %s  %s" % (sha(os.path.join(PKG, f)), f))
    reproduce()
    c7()
    hadamard()
    geometric()
    storage()
    say("")
    say("FAILED: %s" % FAIL if FAIL else "all checks passed")
    os.makedirs(os.path.join(HERE, "results"), exist_ok=True)
    with open(os.path.join(HERE, "results", "independent_checks.txt"), "w") as f:
        f.write("\n".join(OUT) + "\n")
    sys.exit(1 if FAIL else 0)
