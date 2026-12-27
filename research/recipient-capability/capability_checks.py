"""Exact checks for research/recipient-capability/README.md. Standard library only.

    python3 -I research/recipient-capability/capability_checks.py

Small finite instances of the constructions in the README. Asymptotic statements rest on cited theorems
(Blackwell 1953; Raz 2016/2018; Awasthi-Feldman-Kanade 2013), not on these checks.

  R1  Bayesian closure: equal posteriors give equal post-withdrawal trajectories; truthful information never raises
      expected post-withdrawal loss (Blackwell), on random finite environments
  R2  learning rule: a mistake-driven recipient learns nothing from truthful answer-only transformation and learns
      fully from attempt-then-correct, at identical immediate performance; a passive Bayesian learns from both
  R3  representation: an invertible (information-equivalent) truthful re-encoding leaves the recipient at chance after
      withdrawal
  R4  memory: a small-memory learner needs about 2^n random labelled examples; n basis examples or one example with
      n local counterfactual labels suffice (Raz gives the lower bound for every learner with < n^2/25 bits)
  R5  certificate correction: a taught structure lowers per-decision cost with no per-decision certificate, and a false
      teaching survives t post-withdrawal outcomes with probability exactly 2^-t
  R6  performance-equivalent states with different capability (capability is not present performance)
"""
import itertools
import random
from fractions import Fraction as Fr

OUT, FAIL = [], []


def say(*a):
    s = " ".join(str(x) for x in a)
    OUT.append(s)
    print(s)


def check(c, label):
    say(("PASS " if c else "FAIL ") + label)
    if not c:
        FAIL.append(label)


def dot(a, x):
    return sum(i & j for i, j in zip(a, x)) % 2


def vecs(n):
    return list(itertools.product((0, 1), repeat=n))


# ---------------------------------------------------------------- R1 Bayesian closure

def bayes_future_loss(prior, lik, T, rng_obs=None):
    """Expected 0-1 loss of a Bayes predictor at each of T future rounds, starting from `prior` over hypotheses,
    with observations y ~ lik[h] (dict y -> p) i.i.d.; exact by enumerating observation sequences."""
    hs = list(prior)
    ys = sorted({y for h in hs for y in lik[h]})
    losses = []
    for t in range(T):
        tot = Fr(0)
        for seq in itertools.product(ys, repeat=t):
            post = {h: prior[h] * eval_seq(lik[h], seq) for h in hs}
            z = sum(post.values())
            if z == 0:
                continue
            pred = {y: sum(post[h] * lik[h].get(y, 0) for h in hs) for y in ys}
            tot += z * (1 - max(pred.values()) / z)
        losses.append(tot)
    return losses


def eval_seq(l, seq):
    p = Fr(1)
    for y in seq:
        p *= l.get(y, 0)
    return p


def section_R1():
    rng = random.Random(1)
    same = garble_ok = 0
    trials = 300
    for _ in range(trials):
        H = 3
        prior = [Fr(rng.randint(1, 5)) for _ in range(H)]
        s = sum(prior)
        prior = {h: p / s for h, p in enumerate(prior)}
        lik = {}
        for h in range(H):
            q = Fr(rng.randint(1, 9), 10)
            lik[h] = {0: q, 1: 1 - q}
        # a message M about h: channel K[h][m]; posterior after m
        K = {h: {0: Fr(rng.randint(0, 4), 4)} for h in range(H)}
        for h in range(H):
            K[h][1] = 1 - K[h][0]
        # message 1 and message 2 = same channel with relabelled outputs (same information, different form)
        def post_after(Kc, m):
            w = {h: prior[h] * Kc[h][m] for h in range(H)}
            z = sum(w.values())
            return {h: w[h] / z for h in range(H)} if z else None
        K2 = {h: {0: K[h][1], 1: K[h][0]} for h in range(H)}
        traj = []
        for Kc in (K, K2):
            tot = [Fr(0)] * 3
            for m in (0, 1):
                pm = sum(prior[h] * Kc[h][m] for h in range(H))
                if pm == 0:
                    continue
                L = bayes_future_loss(post_after(Kc, m), lik, 3)
                tot = [a + pm * b for a, b in zip(tot, L)]
            traj.append(tot)
        same += traj[0] == traj[1]
        # Blackwell: the uninformative message (constant) is a garbling; its future loss is never lower
        L0 = bayes_future_loss(prior, lik, 3)
        garble_ok += all(a >= b for a, b in zip(L0, traj[0]))
    check(same == trials, "R1 %d random environments: re-encoding a message (same information, other form) leaves the "
          "Bayes recipient's post-withdrawal loss trajectory identical" % trials)
    check(garble_ok == trials, "R1 the same environments: truthful information never raises expected post-withdrawal "
          "loss at any of 3 future rounds (Blackwell)")


# ---------------------------------------------------------------- R2 learning rule

def section_R2():
    n = 5
    C = vecs(n)
    X = [x for x in vecs(n) if any(x)]
    rng = random.Random(2)
    T = 40
    res = {"answer-only": [], "attempt-then-correct": []}
    passive = []
    for a in C:
        stream = [rng.choice(X) for _ in range(T)]
        for policy in res:
            V = list(C)          # conservative halving: version space updated only after its own wrong attempt
            immediate = 0
            for x in stream:
                if policy == "attempt-then-correct":
                    vote = sum(dot(h, x) for h in V) * 2 > len(V)
                    if int(vote) != dot(a, x):
                        V = [h for h in V if dot(h, x) == dot(a, x)]
                immediate += 1   # the transformer's (true) answer is what is acted on, in both policies
            acc = Fr(sum((sum(dot(h, x) for h in V) * 2 > len(V)) == dot(a, x) for x in X), len(X))
            res[policy].append((immediate, acc))
        V = [h for h in C if all(dot(h, x) == dot(a, x) for x in stream)]   # passive Bayesian, answer-only
        passive.append(Fr(sum((sum(dot(h, x) for h in V) * 2 > len(V)) == dot(a, x) for x in X), len(X)))
    imm = {p: sum(i for i, _ in v) for p, v in res.items()}
    acc = {p: sum(a for _, a in v) / len(v) for p, v in res.items()}
    say("R2 parities n=5, all 32 concepts, 40 rounds; immediate correct acts: %s" % imm)
    say("   post-withdrawal accuracy: answer-only %.3f, attempt-then-correct %.3f, passive Bayesian on answers %.3f"
        % (acc["answer-only"], acc["attempt-then-correct"], float(sum(passive) / len(passive))))
    check(imm["answer-only"] == imm["attempt-then-correct"] and acc["attempt-then-correct"] == 1
          and acc["answer-only"] < Fr(3, 5) and sum(passive) / len(passive) == 1,
          "R2 identical immediate performance; a mistake-driven recipient keeps baseline capability under answer-only and "
          "reaches 1.0 with attempt-then-correct; a passive Bayesian learns from answers alone")


# ---------------------------------------------------------------- R3 representation

def invertible(n, rng):
    while True:
        M = [[rng.randint(0, 1) for _ in range(n)] for _ in range(n)]
        # rank over GF(2)
        R = [row[:] for row in M]
        r = 0
        for c in range(n):
            p = next((i for i in range(r, n) if R[i][c]), None)
            if p is None:
                continue
            R[r], R[p] = R[p], R[r]
            for i in range(n):
                if i != r and R[i][c]:
                    R[i] = [u ^ v for u, v in zip(R[i], R[r])]
            r += 1
        if r == n:
            return M


def section_R3():
    n = 4
    rng = random.Random(3)
    X = vecs(n)
    accs = []
    for _ in range(50):
        M = invertible(n, rng)
        enc = lambda x: tuple(sum(M[i][j] & x[j] for j in range(n)) % 2 for i in range(n))  # noqa: E731
        for a in vecs(n):
            if not any(a):
                continue
            # recipient learns b from labelled pairs (enc(x), a.x) for all x: the unique consistent b
            b = next(b for b in vecs(n) if all(dot(b, enc(x)) == dot(a, x) for x in X))
            accs.append(Fr(sum(dot(b, x) == dot(a, x) for x in X), len(X)))   # after withdrawal: raw x
    mean = sum(accs) / len(accs)
    frac_chance = Fr(sum(a == Fr(1, 2) for a in accs), len(accs))
    say("R3 n=4, 50 random invertible encodings x 15 concepts: mean post-withdrawal accuracy %.3f; at exactly 1/2 in "
        "%.3f of cases (exactly 1 when the encoding happens to fix the concept)" % (mean, frac_chance))
    check(abs(mean - Fr(1, 2)) < Fr(1, 10), "R3 an information-equivalent truthful re-encoding leaves a recipient that "
          "learned in the transformer's coordinates near chance after withdrawal")


# ---------------------------------------------------------------- R4 memory

def section_R4():
    rng = random.Random(4)
    n = 10
    sizes = []
    for _ in range(20):
        a = tuple(rng.randint(0, 1) for _ in range(n))
        # small-memory learner: hold one candidate (n bits) and a counter; reject on the first inconsistent example,
        # accept after 3n consecutive agreements (it never consults the true a)
        samples, accepted = 0, None
        for cand in vecs(n):
            agree = 0
            while agree < 3 * n:
                x = tuple(rng.randint(0, 1) for _ in range(n))
                samples += 1
                if dot(cand, x) != dot(a, x):
                    break
                agree += 1
            if agree == 3 * n:
                accepted = cand
                break
        sizes.append(samples)
    basis = n
    local = 1
    say("R4 n=10: candidate-elimination learner with n + O(log n) bits needed %d to %d random labelled examples "
        "(mean %d); n=10 basis examples, or one example with n=10 local counterfactual labels f(x xor e_i), suffice "
        "with n bits" % (min(sizes), max(sizes), sum(sizes) // len(sizes)))
    check(sum(sizes) / len(sizes) > 2 ** (n - 2), "R4 on average the small-memory learner needs more than 2^(n-2) labelled examples, against n for basis or 1 for local "
          "teaching (Raz: every learner with < n^2/25 bits needs exponentially many)")
    # local counterfactual labels reveal a exactly
    a = tuple(rng.randint(0, 1) for _ in range(n))
    x = tuple(rng.randint(0, 1) for _ in range(n))
    rec = tuple(dot(a, x) ^ dot(a, tuple(v ^ (i == j) for j, v in enumerate(x))) for i in range(n))
    check(rec == a, "R4 one example with its n radius-1 counterfactual labels determines the parity exactly")


# ---------------------------------------------------------------- R5 certificate correction

def section_R5():
    n = 5
    X = vecs(n)
    subsets = [S for k in range(1, n + 1) for S in itertools.combinations(range(n), k)]
    par = lambda S, x: sum(x[i] for i in S) % 2  # noqa: E731
    dis = {(S, T): Fr(sum(par(S, x) != par(T, x) for x in X), len(X)) for S in subsets for T in subsets if S != T}
    check(all(v == Fr(1, 2) for v in dis.values()), "R5 any two distinct taught structures (parity sets) disagree on "
          "exactly half of cases: a false teaching survives t independent post-withdrawal outcomes with probability 2^-t "
          "(%d pairs, n=5)" % len(dis))
    say("R5 a taught set S of size k lets the recipient decide each new case by reading k <= B < n bits, with no "
        "per-decision certificate; trust is concentrated in one claim that outcomes test")


# ---------------------------------------------------------------- R6 capability is not present performance

def section_R6():
    # hypotheses: all Boolean functions on a 4-point domain, written as 4-bit tuples
    X = range(4)
    h = (0, 0, 0, 0)
    h2, h3 = (1, 0, 0, 0), (0, 1, 0, 0)      # each differs from h at one point, at different points
    V2 = (h, h2, h3)
    maj = lambda V, x: int(2 * sum(c[x] for c in V) > len(V))  # noqa: E731
    same_now = all(maj(V2, x) == h[x] for x in X)
    say("R6 state A holds {h}; state B holds {h, h2, h3}; both predict h everywhere now: %s" % same_now)
    t = h2   # after withdrawal the task changes to h2; each state learns by eliminating inconsistent hypotheses
    learn = lambda V: [c for c in V if all(c[x] == t[x] for x in X)] == [t]  # noqa: E731
    check(same_now and learn(V2) and not learn((h,)), "R6 identical present performance, different capability: on a "
          "new target, state B identifies it from labels and state A cannot (its hypotheses are exhausted)")


if __name__ == "__main__":
    section_R1()
    section_R2()
    section_R3()
    section_R4()
    section_R5()
    section_R6()
    say("")
    say("FAILED: %s" % FAIL if FAIL else "all checks passed")
    import os
    import sys
    here = os.path.dirname(os.path.abspath(__file__))
    os.makedirs(os.path.join(here, "results"), exist_ok=True)
    with open(os.path.join(here, "results", "capability_checks.txt"), "w") as fh:
        fh.write("\n".join(OUT) + "\n")
    sys.exit(1 if FAIL else 0)
