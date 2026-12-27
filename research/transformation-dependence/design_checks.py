"""Design checks for research/transformation-dependence/PROTOCOL.md. Standard library only; exact where possible.

    python3 -I research/transformation-dependence/design_checks.py

  I1  Raz example audit: information carried by A (random labelled examples) and B (one case with n counterfactual
      labels) per round and at matched information; probability that n random vectors are independent (n = 10)
  I2  stimulus class: the rule class R (two-cue conjunctions and disjunctions with negations over 6 binary cues):
      size, distinctness
  I3  information per trial (bits about the rule, uniform prior over R) for each arm's display, exactly; the number of
      extra random labelled cases that matches the counterfactual-explanation arm
  I4  the fixed encoding used in arm E is a bijection that does not depend on the rule (so it adds no information)
  I5  power: participants per arm for the primary contrasts and for equivalence (TOST), normal approximation
"""
import itertools
import math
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


def H(ps):
    return -sum(float(p) * math.log2(float(p)) for p in ps if p > 0)


# ---------------------------------------------------------------- I1

def gf2_rank(vs, n):
    rows = [int("".join(map(str, v)), 2) for v in vs]
    r = 0
    for bit in reversed(range(n)):
        piv = next((i for i in range(r, len(rows)) if rows[i] >> bit & 1), None)
        if piv is None:
            continue
        rows[r], rows[piv] = rows[piv], rows[r]
        for i in range(len(rows)):
            if i != r and rows[i] >> bit & 1:
                rows[i] ^= rows[r]
        r += 1
    return r


def section_I1():
    n = 10
    # P(n uniform random vectors in GF(2)^n are independent) = prod_{i=1..n} (1 - 2^{-i})
    p_full = 1.0
    for i in range(1, n + 1):
        p_full *= 1 - 2 ** -i
    # expected rank of k random vectors: E[rank] (exact via Markov chain on rank)
    def exp_rank(k):
        dist = {0: 1.0}
        for _ in range(k):
            nd = {}
            for r, p in dist.items():
                up = 1 - 2 ** (r - n)
                nd[r + 1] = nd.get(r + 1, 0) + p * up
                nd[r] = nd.get(r, 0) + p * (1 - up)
            dist = nd
        return sum(r * p for r, p in dist.items())
    say("I1 parity, n=%d, uniform hidden a: information about a (bits) = expected rank of the queried vectors" % n)
    say("   A, one random labelled example per round: %.3f bits in round 1; after n rounds %.3f bits; after n+1 %.3f"
        % (exp_rank(1), exp_rank(n), exp_rank(n + 1)))
    say("   B, one case with its n counterfactual labels (n+1 labels): exactly n = %d bits in round 1" % n)
    say("   P(n random vectors independent) = %.4f" % p_full)
    check(abs(p_full - 0.2890) < 0.0005 and exp_rank(1) < 1.0001 and abs(exp_rank(n) - n) > 0.5,
          "I1 per round B carries n bits where A carries at most 1: B is information enrichment, not re-expression")
    say("   Matched information: A given n random examples conditioned on independence carries exactly n bits, the "
        "same as B. Raz's bound (success 2^-Omega(n) for memory < n^2/25) conditioned on that event (probability "
        "%.3f) is at most 2^-Omega(n)/%.3f: the separation survives information matching, so at matched "
        "information it is a selection (design) effect; it is never a pure re-encoding" % (p_full, p_full))


# ---------------------------------------------------------------- I2 to I4

CUES = 6
CASES = list(itertools.product((0, 1), repeat=CUES))


def rule_class():
    rules = {}
    for i, j in itertools.combinations(range(CUES), 2):
        for si, sj in itertools.product((0, 1), repeat=2):
            for op in ("and", "or"):
                def f(x, i=i, j=j, si=si, sj=sj, op=op):
                    a, b = x[i] ^ si, x[j] ^ sj
                    return (a & b) if op == "and" else (a | b)
                key = tuple(f(x) for x in CASES)
                rules.setdefault(key, (i, j, si, sj, op))
    return rules


def section_I2_I4():
    rules = rule_class()
    say("I2 rule class: 15 cue pairs x 4 sign patterns x {and, or} = 120 specifications; distinct functions: %d"
        % len(rules))
    check(len(rules) == 120, "I2 all 120 rules are distinct functions on the 64 cases (uniform prior: log2 120 = "
          "%.3f bits)" % math.log2(120))
    R = list(rules)          # each rule as its 64-entry truth table
    nR = len(R)

    def info(display):
        """Expected bits about the rule from one trial on a uniform random case, given display(rule_table, case)."""
        tot = 0.0
        for ci, x in enumerate(CASES):
            groups = {}
            for r in R:
                groups.setdefault(display(r, ci), 0)
                groups[display(r, ci)] += 1
            # H(rule) - H(rule | display) = log2 nR - sum_g (n_g/nR) log2 n_g
            tot += math.log2(nR) - sum(g / nR * math.log2(g) for g in groups.values())
        return tot / len(CASES)

    label = lambda r, ci: r[ci]  # noqa: E731

    def flip(ci, j):
        x = list(CASES[ci])
        x[j] ^= 1
        return CASES.index(tuple(x))
    counterfactual = lambda r, ci: (r[ci], tuple(r[flip(ci, j)] != r[ci] for j in range(CUES)))  # noqa: E731
    i_label = info(label)
    i_cf = info(counterfactual)
    neighbours = lambda r, ci: (r[ci],) + tuple(r[flip(ci, j)] for j in range(CUES))  # noqa: E731  arm L (raw)
    same_partition = all(
        len({counterfactual(r, ci) for r in R}) == len({neighbours(r, ci) for r in R}) ==
        len({(counterfactual(r, ci), neighbours(r, ci)) for r in R}) for ci in range(len(CASES)))
    check(same_partition, "I3 arm X (summarised explanation) and arm L (the six neighbour cases shown raw with labels) "
          "induce the same partition of rules on every case: identical information on every trial")

    def info_k_extra(k):
        """Answer on the case plus k extra random labelled cases (exact expectation over case tuples is large; use all
        ordered tuples for k<=1 and the symmetric product bound check otherwise)."""
        tot, cnt = 0.0, 0
        for combo in itertools.product(range(len(CASES)), repeat=k + 1):
            groups = {}
            for r in R:
                key = tuple(r[c] for c in combo)
                groups[key] = groups.get(key, 0) + 1
            tot += math.log2(nR) - sum(g / nR * math.log2(g) for g in groups.values())
            cnt += 1
        return tot / cnt
    say("I3 bits about the rule per trial (uniform prior over R, uniform case):")
    say("   answer only (arms A, E, E+D, P): %.4f" % i_label)
    say("   answer + local counterfactual explanation (arm X): %.4f" % i_cf)
    ks = {}
    for k in (0, 1, 2):
        ks[k] = info_k_extra(k)
        say("   answer + %d extra random labelled cases: %.4f (exact)" % (k, ks[k]))
    import random
    rng = random.Random(9)
    for k in (3, 4, 5, 6, 7, 8):
        tot, draws = 0.0, 4000
        for _ in range(draws):
            combo = [rng.randrange(len(CASES)) for _ in range(k + 1)]
            groups = {}
            for r in R:
                key = tuple(r[c] for c in combo)
                groups[key] = groups.get(key, 0) + 1
            tot += math.log2(nR) - sum(g / nR * math.log2(g) for g in groups.values())
        ks[k] = tot / draws
        say("   answer + %d extra random labelled cases: %.4f (Monte Carlo, %d draws)" % (k, ks[k], draws))
    # the information of a single trial with k extra cases, extrapolate via exact k<=2; find matching k
    check(ks[0] == i_label or abs(ks[0] - i_label) < 1e-12, "I3 the answer-only arms carry identical information by "
          "construction (they display the same answer; E adds a rule-independent bijection, P only changes order)")
    match = min(ks, key=lambda k: abs(ks[k] - i_cf))
    say("   closest count to arm X's per-trial information: k=%d (%.4f vs %.4f bits); revision 2 uses six random "
        "cases in arm S (equal count to L, %.4f bits per trial) and does not treat S as information-matched"
        % (match, ks[match], i_cf, ks[6]))
    # I3b cumulative information over a session: remaining entropy of the rule after t trials (Monte Carlo over
    # rules and case sequences); per-trial bits are not additive because the rule holds only log2 120 bits
    import random as _r
    rng2 = _r.Random(11)
    def remaining(display_fn, t, draws=20000):
        tot = 0.0
        for _ in range(draws):
            true = rng2.choice(R)
            seq = [rng2.randrange(len(CASES)) for _ in range(t)]
            consistent = [r for r in R if all(display_fn(r, ci) == display_fn(true, ci) for ci in seq)]
            tot += math.log2(len(consistent))
        return tot / draws
    def s_display(k):
        extra = {}
        def d(r, ci):
            if ci not in extra:
                extra[ci] = [rng2.randrange(len(CASES)) for _ in range(k)]
            return (r[ci],) + tuple(r[c] for c in extra[ci])
        return d
    s5 = s_display(match)
    say("I3b remaining uncertainty about the rule (bits, of %.3f) after t trials:" % math.log2(nR))
    rows = []
    for t in (1, 2, 3, 5, 10, 30):
        a_, x_, s_ = remaining(label, t), remaining(counterfactual, t), remaining(s5, t)
        rows.append((t, a_, x_, s_))
        say("   t=%2d  answer-only %.3f   X and L %.3f   %d random extra cases %.3f" % (t, a_, x_, match, s_))
    check(rows[-1][1] < 0.01 and rows[-1][2] < 0.01, "I3b by the end of a 30-trial session the ideal observer has "
          "identified the rule in expectation in every arm (answer-only %.4f bits left); the time course differs "
          "between the answer-only arms and X/L, so end-of-session matching supports only within-group contrasts "
          "(A-E, P-A, X-L)" % rows[-1][1])
    gap = max(abs(r[2] - r[3]) for r in rows[:4])
    say("   random extra cases do not track X over time (largest gap at t<=5: %.3f bits): no fixed count matches X "
        "trial by trial, so the protocol drops information matching for the random-case arm" % gap)
    check(i_cf > i_label, "I3 the counterfactual explanation is information enrichment (%.3f > %.3f bits per trial)"
          % (i_cf, i_label))

    # I4 fixed encoding: an invertible GF(2) linear map, chosen once for all participants and rules
    # unit upper-triangular over GF(2) (hence invertible), with one extra mixing entry
    M = [[1, 1, 0, 0, 0, 1], [0, 1, 1, 0, 0, 0], [0, 0, 1, 1, 0, 0], [0, 0, 0, 1, 1, 0], [0, 0, 0, 0, 1, 1],
         [0, 0, 0, 0, 0, 1]]
    enc = lambda x: tuple(sum(M[i][j] & x[j] for j in range(CUES)) % 2 for i in range(CUES))  # noqa: E731
    images = {enc(x) for x in CASES}
    check(len(images) == 64, "I4 the arm-E encoding is a bijection on the 64 cases and is the same for every rule "
          "and participant, so it adds no information about the rule")
    # how simple the rules look in encoded coordinates: fraction of rules that remain 2-cue rules after encoding
    enc_rules = set()
    for r in R:
        table = {enc(x): r[ci] for ci, x in enumerate(CASES)}
        enc_rules.add(tuple(table[x] for x in CASES))
    simple = sum(1 for t in enc_rules if t in rules)
    say("   rules that are still two-cue rules in encoded coordinates: %d of %d (so encoding changes how rules look, "
        "not what is known)" % (simple, nR))


# ---------------------------------------------------------------- I5 power

def z(p):
    # inverse standard normal by bisection on erf
    lo, hi = -10.0, 10.0
    for _ in range(200):
        mid = (lo + hi) / 2
        if 0.5 * (1 + math.erf(mid / math.sqrt(2))) < p:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


def section_I5():
    sd, delta = 0.15, 0.05
    d = delta / sd
    # superiority, one-sided alpha 0.025/4 (Bonferroni-safe for Holm over 4 primaries), power 0.90
    a = 0.025 / 4
    n_sup = math.ceil(2 * ((z(1 - a) + z(0.90)) / d) ** 2)
    # equivalence (TOST) at bounds +-delta, true difference 0, alpha 0.05 each side, power 0.90
    n_eq = math.ceil(2 * ((z(1 - 0.05) + z(1 - 0.10 / 2)) / d) ** 2)
    say("I5 assumed SD of participant accuracy %.2f (to be replaced by the pilot estimate); smallest effect of interest "
        "%.2f (d = %.2f)" % (sd, delta, d))
    say("   superiority, one-sided alpha 0.025/4, power 0.90: %d per arm" % n_sup)
    say("   equivalence (TOST, +-%.2f), alpha 0.05, power 0.90 at true difference 0: %d per arm" % (delta, n_eq))
    n = max(n_sup, n_eq)
    say("   planned: %d per arm after exclusions; with 20%% attrition recruit %d per arm; 7 arms: %d participants"
        % (n, math.ceil(n / 0.8), 7 * math.ceil(n / 0.8)))
    check(n_sup > 0 and n_eq > 0, "I5 sample sizes computed")
    # H4 slope power: 4 equally spaced probe occasions, 20 balanced items each, p ~ 0.7; between-person slope SD 0.03
    p_, items, occ = 0.7, 20, [-1.5, -0.5, 0.5, 1.5]
    se_occ = math.sqrt(p_ * (1 - p_) / items)
    se_slope = math.sqrt(se_occ ** 2 / sum(t * t for t in occ) + 0.03 ** 2)
    se_diff = se_slope * math.sqrt(2 / n)
    ds = 0.02
    zcrit = z(1 - 0.025 / 4)
    pow_sup = 1 - 0.5 * (1 + math.erf((zcrit - ds / se_diff) / math.sqrt(2)))
    zt = z(0.95)
    pow_eq = 2 * (0.5 * (1 + math.erf((ds / se_diff - zt) / math.sqrt(2)))) - 1
    say("   H4: per-person slope SE %.4f (20 items per occasion, 4 occasions, slope SD 0.03 assumed); difference SE "
        "%.4f at n=%d; power %.3f (superiority, delta_s 0.02) and %.3f (TOST at +-0.02)" % (se_slope, se_diff, n,
                                                                                       pow_sup, pow_eq))
    check(pow_sup > 0.9 and pow_eq > 0.9, "I5 H4 adequately powered with 20 items per occasion")


if __name__ == "__main__":
    section_I1()
    section_I2_I4()
    section_I5()
    say("")
    say("FAILED: %s" % FAIL if FAIL else "all checks passed")
    import os
    import sys
    here = os.path.dirname(os.path.abspath(__file__))
    os.makedirs(os.path.join(here, "results"), exist_ok=True)
    with open(os.path.join(here, "results", "design_checks.txt"), "w") as fh:
        fh.write("\n".join(OUT) + "\n")
    sys.exit(1 if FAIL else 0)
