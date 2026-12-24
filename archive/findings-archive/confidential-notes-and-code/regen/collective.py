"""Three questions on the regeneration framework. CONFIDENTIAL, local, offline.

B  Collective vulnerability: can systems with IDENTICAL individual recoverability differ in collective vulnerability,
   and by how much?
C  Reversible representation against reversible consequence: can a transformation keep all information recoverable
   and still change who can correct, irreversibly?
D  Efficiency: can a system compress without shrinking the set of corrections independently attainable, and what is
   the least it must keep?
"""
import itertools
import json
import math
import random

import regen as R


# ── B: collective vulnerability ────────────────────────────────────────────────────────────────────────────────
def structure(N, G, rng=None, redundancy=1):
    """N parties; party i's corrector c_i is regenerated through `redundancy` generators drawn from a pool of G
    (fragile conditions). Every party has the same number of paths, the same costs, and generators that fail with
    the same probability: identical individual recoverability. Only the sharing differs."""
    rng = rng or random.Random(0)
    gens = list(range(N, N + G))
    rules, uses = [], []
    for i in range(N):
        if G == N and redundancy == 1:
            chosen = [N + i]
        else:
            chosen = rng.sample(gens, redundancy) if G >= redundancy else gens
        uses.append(chosen)
        for g in chosen:
            rules.append((frozenset({g}), i, 1, "ind"))
    return R.Instance(N + G, rules, fragile=(), budget=2), uses


def collective(N, G, p, redundancy=1, trials=20000, seed=0, m_frac=0.5):
    inst, uses = structure(N, G, random.Random(seed), redundancy)
    rng = random.Random(seed + 1)
    indiv = 0
    many = 0
    allf = 0
    m = math.ceil(m_frac * N)
    gens = range(N, N + G)
    for _ in range(trials):
        alive = {g for g in gens if rng.random() >= p}
        t = R.tau_time(inst, alive)                  # parties' correctors are absent; can each regenerate it?
        failed = sum(1 for i in range(N) if t[i] > inst.b)
        indiv += failed
        many += failed >= m
        allf += failed == N
    return dict(N=N, G=G, redundancy=redundancy, p=p, individual=indiv / (trials * N), at_least_half=many / trials,
                all=allf / trials)


def binom_tail(N, q, m):
    return sum(math.comb(N, k) * q ** k * (1 - q) ** (N - k) for k in range(m, N + 1))


# ── C: reversible representation, irreversible change of who can correct ──────────────────────────────────────────
def representation_vs_correction():
    """Four transformations of an evidence record, each judged on (information recoverable by anyone, correction
    attainable by an independent party)."""
    names = ["raw", "enc", "key", "summary_keeps_field", "summary_drops_field", "field"]
    ix = {n: i for i, n in enumerate(names)}
    rules = [
        ({"raw"}, "field", 1, "ind"),                    # anyone can read the field from the raw record
        ({"enc", "key"}, "field", 1, "ind"),             # with the key, anyone can decode
        (set(), "key", 1, "int"),                        # only the system can produce the key
        ({"summary_keeps_field"}, "field", 1, "ind"),
    ]
    inst = R.Instance(len(names), [({ix[p] for p in P}, ix[c], w, o) for P, c, w, o in rules], budget=3, names=names)
    every = R.Instance(len(names), [({ix[p] for p in P}, ix[c], w, "ind") for P, c, w, o in rules], budget=3)
    rows = {}
    for label, held in [("raw record kept", {"raw"}), ("losslessly encrypted, key with the system", {"enc"}),
                        ("lossy summary that keeps the needed field", {"summary_keeps_field"}),
                        ("lossy summary that drops it", {"summary_drops_field"})]:
        S = {ix[h] for h in held}
        info = R.tau_time(every, S)[ix["field"]] <= 3          # recoverable by someone, the system included
        corr = R.tau_time(inst, S)[ix["field"]] <= 3           # recoverable by an independent party
        rows[label] = dict(information_recoverable=info, independent_correction=corr)
    return rows


def consequences(rate=10.0, err=0.05, horizon=100.0, outage=(20.0, 60.0), act_delay=5.0, latency=2.0):
    """Decisions arrive at RATE per period; a share ERR are wrong. A wrong decision is corrected if an independent
    corrector can act within ACT_DELAY of it (before its effect executes). During OUTAGE no independent correction is
    possible; at its end the representation is restored exactly. Wrong decisions whose effect executed during the
    outage stay executed: the representation is reversible, the consequences are not."""
    a, b = outage
    executed_uncorrected = rate * err * (b - a) if latency <= act_delay else rate * err * horizon
    return dict(wrong_decisions=rate * err * horizon, executed_uncorrected_during_outage=executed_uncorrected,
                restored_representation=True, consequences_reversed=0)


# ── D: compression without shrinking attainable corrections ────────────────────────────────────────────────────────
def floors(inst):
    """Least number of conditions to keep so that (a) every condition is recoverable by SOMEONE within b
    (information floor: the system's own rules count), and (b) every condition is recoverable by an INDEPENDENT party
    within b (correction floor). Exact by search over subsets (small n)."""
    every = R.Instance(inst.n, [(P, c, w, "ind") for P, c, w, o in inst.rules], inst.U, inst.b)
    n = inst.n
    fi = fc = None
    for k in range(0, n + 1):
        for S in itertools.combinations(range(n), k):
            S = set(S)
            if fi is None and R.good_time(every, S):
                fi = k
            if fc is None and R.good_time(inst, S):
                fc = k
            if fi is not None and fc is not None:
                return fi, fc
    return fi, fc


def greedy_floor(inst):
    """Remove conditions one at a time while the correction criterion holds (what a gate-respecting compressor does)."""
    S = set(range(inst.n))
    if not R.good_time(inst, S):
        return None
    changed = True
    while changed:
        changed = False
        for c in sorted(S):
            if R.good_time(inst, S - {c}):
                S.discard(c)
                changed = True
                break
    return len(S)


def monotonicity_check(trials=300):
    """Adding rules or conditions (a cache, an index, a faster path kept beside the original) never raises any tau."""
    viol = 0
    for t in range(trials):
        rng = random.Random(t)
        inst = R.random_instance(rng.randint(6, 30), t)
        S = {c for c in range(inst.n) if rng.random() < 0.5}
        base = R.tau_time(inst, S)
        extra = R.Instance(inst.n, inst.rules + [(frozenset(rng.sample(range(inst.n), 1)), rng.randrange(inst.n),
                                                  rng.randint(1, 4), "ind") for _ in range(3)], inst.U, inst.b)
        more = R.tau_time(extra, S | {rng.randrange(inst.n)})
        viol += any(m > b_ for m, b_ in zip(more, base))
    return viol


def main():
    out = {}
    # B
    print("B. identical individual recoverability, different sharing (N = 20 parties, generator failure p)")
    rows = []
    for p in (0.05, 0.2):
        for G in (20, 5, 1):
            r = collective(20, G, p)
            rows.append(r)
            print(f"  p={p:<4} pool={G:>2} individual={r['individual']:.3f}  P(>=half fail)={r['at_least_half']:.4f}  P(all)={r['all']:.4f}")
        for G in (40, 4):
            r = collective(20, G, p, redundancy=2)
            rows.append(r)
            print(f"  p={p:<4} pool={G:>2} (2 paths each) individual={r['individual']:.3f}  P(>=half)={r['at_least_half']:.4f}  P(all)={r['all']:.4f}")
    out["collective"] = rows
    q = 0.05
    out["frechet"] = dict(note="given every party unrecoverable with probability q, P(all N) lies in [max(0, 1-N(1-q)), q]",
                          N=20, q=q, independent=q ** 20, comonotone=q, ratio_all=q / q ** 20,
                          independent_half=binom_tail(20, q, 10), ratio_half=q / binom_tail(20, q, 10))
    print(f"  exact: q={q}, N=20: P(all) independent {q**20:.2e}, fully shared {q}; P(>=half) independent "
          f"{binom_tail(20, q, 10):.2e}, shared {q}: ratio {q / binom_tail(20, q, 10):.1e}")
    # C
    out["representation_vs_correction"] = representation_vs_correction()
    print("\nC. information recoverable vs independent correction")
    for k, v in out["representation_vs_correction"].items():
        print(f"  {k:46} information {str(v['information_recoverable']):5}  independent correction {v['independent_correction']}")
    out["consequences"] = consequences()
    print("  outage of 40 periods, representation restored exactly afterwards:", out["consequences"])
    # D
    print("\nD. compression floors (exact, small instances)")
    gaps, gr = [], []
    for t in range(80):
        rng = random.Random(t)
        inst = R.random_instance(rng.randint(6, 11), t, frac_int=0.3, frac_fragile=0.0)
        if not R.good_time(inst, set(range(inst.n))):
            continue
        fi, fc = floors(inst)
        g = greedy_floor(inst)
        gaps.append((inst.n, fi, fc))
        gr.append((fc, g))
    mean = lambda xs: sum(xs) / len(xs)
    out["floors"] = dict(instances=len(gaps), mean_n=mean([a for a, _, _ in gaps]),
                         mean_information_floor=mean([b for _, b, _ in gaps]),
                         mean_correction_floor=mean([c for _, _, c in gaps]),
                         share_where_correction_needs_more=mean([c > b for _, b, c in gaps]),
                         greedy_equals_exact=mean([g == f for f, g in gr]), greedy_excess=mean([g - f for f, g in gr]))
    print("  ", json.dumps(out["floors"]))
    out["monotonicity_violations"] = monotonicity_check()
    print("  adding rules or conditions raised some cost in", out["monotonicity_violations"], "of 300 cases")
    json.dump(out, open("collective_results.json", "w"), indent=1)


if __name__ == "__main__":
    main()
