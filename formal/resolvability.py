#!/usr/bin/env python3
"""
Exact checks: warranted or resolvable. (research/resolvability/RESOLVABILITY.md)

    python3 formal/resolvability.py      every result CHECKED, or exit 1 (pure Python, exhaustive enumeration)

What the checks are. R1 is a characterization checked exhaustively at n = 4 (and, in an independent audit, on random
cases with up to four routes and n <= 6). R2b and R2c are counterexample searches over every chain of two and three
coarsenings of four sources: they show a condition cannot be dropped. R2a, R2a' and R2d state locality and are close to
immediate. Every check marked (elementary) is a pigeonhole or definitional sanity check, not evidence beyond its
proof sketch in research/resolvability/RESOLVABILITY.md. R5a reports computed class counts; the finite-index claim
for each listed right is analytic (Myhill-Nerode), not established by the counts.

A decision about a question q is WARRANTED-OR-RESOLVABLE in a state when q is constant on the set of sources the state
leaves possible (its fibre) intersected with what the available legitimate routes would reveal. Information held is
one way to shrink the fibre; a route to a party or record that still holds the answer is the other. The checks below
apply that disjunction to chains of compressions, to the certificates of those chains, to objectives nobody foresaw,
and to unbounded time with bounded memory.

Model. Sources are a finite set X0. A deterministic compression is a partition of X0 (the sources it maps to the same
output). A chain of compressions is a chain of coarsenings P1 >= P2 >= ... (each step merges blocks of the last). A
ROUTE to level j reveals the block of the source in P_j (P_0 is the identity: the source itself), and is EXERCISABLE
only while level j is kept by someone (its custodian). A level is ANCHORED when a custodian outside the chain keeps it
for good. A question is a function on X0; a party's RIGHTS are the questions it may have answered.

  R1   held information needed = the conditional maximum over GUARANTEED routes only. Minimum memory states equal the
       largest number of right-answers inside one class of the guaranteed routes; routes whose availability is not
       guaranteed save nothing in the worst case (legitimacy of a route includes its persistence)
  R2a  (near immediate: locality) if the last step's certificate checks its state plus routes that are anchored, the
       chain is correctable at the end, whatever the earlier steps did
  R2a' route-aware per-step checks compose with anchored routes even when routes are NOT carried forward
  R2b  ... and fail without anchoring: every step certified, the chain not correctable
  R2c  certifying each step against the previous step's CONTENT (not its content plus its live routes) is unsound
       even with every route anchored
  R2d  (immediate) arbitrary continuations: a step that relies on a route to an unanchored level fails under the
       identity continuation, so only anchored routes certify sequences of unknown future length
  R3a  (elementary) a summary of n step-certificates in fewer than s^n states leaves some unforeseen question about the chain
       undetermined (no custody): certificates cannot be compressed below their content information-theoretically
  R3b  (elementary) detecting every substitution of a kept record needs an injective commitment: binding without custody costs
       log2(#histories) bits information-theoretically (bounded size needs a computational assumption)
  R3c  (elementary) a succinct proof of a fixed predicate ("every step passed") determines that predicate and leaves unforeseen
       questions about the chain undetermined; predicate + binding commitment + custody determines them all
  R4a  (elementary) recognizing insufficiency for EVERY objective is sound and complete iff the recognizer knows its own fibre
       exactly; knowing a strict superset makes it incomplete for some objective (objective-independent self-knowledge)
  R4b  (elementary) with a superset annotation U, the optimal sound recognizer certifies exactly the objectives constant on U; each
       false "insufficient" costs one resolution through a route and never an error
  R4c  (elementary) objectives that depend on a variable outside the record: every recognizer that ever certifies is unsound for
       some world; soundness needs an outside party who can name the variable (a challenger route)
  R5a  (table) class counts for five rights over t = 1..10 events: finite-index rights ("ever revoked", "count
       capped", "last two events") stay bounded, the others ("count", "full log") grow; bounded memory without custody
       for all time is possible exactly for finite-index rights (Myhill-Nerode; the counts illustrate, not prove)
  R5b  (elementary) conservation: memories spread over several holders must jointly separate every right-class; no 2 one-bit
       holders keep an 8-class right
  R5c  (case table) bounded memory + binding commitment + custody: substitution is always DETECTED (fail closed); it is RESOLVED
       only if custody is honest and available; without binding, substitution can go silent
"""
import sys
from itertools import combinations, product

OK = []


def check(name, cond, detail=""):
    OK.append((name, bool(cond), detail))


# ------------------------------------------------------------------------------------------------- partitions -----

def set_partitions(items):
    items = list(items)
    if not items:
        yield []
        return
    first, rest = items[0], items[1:]
    for p in set_partitions(rest):
        yield [[first]] + p
        for i in range(len(p)):
            yield p[:i] + [[first] + p[i]] + p[i + 1:]


def labels(blocks, n):
    lab = [0] * n
    for b, blk in enumerate(blocks):
        for x in blk:
            lab[x] = b
    return tuple(lab)


def partitions_of(n):
    return [labels(p, n) for p in set_partitions(range(n))]


def coarsenings(lab):
    """All partitions coarser than lab (merging its blocks)."""
    blocks = sorted(set(lab))
    out = []
    for p in set_partitions(blocks):
        m = {}
        for i, blk in enumerate(p):
            for b in blk:
                m[b] = i
        out.append(tuple(m[l] for l in lab))
    return out


def fibre(x0, levels, X):
    return [x for x in X if all(L[x] == L[x0] for L in levels)]


def determined(q, F):
    return len({q[x] for x in F}) <= 1


# ------------------------------------------------------------------------------------------------- R1 ---------------

def r1():
    n = 4
    X = range(n)
    parts = partitions_of(n)

    def chromatic(conflicts):
        for k in range(1, n + 1):
            for col in product(range(k), repeat=n):
                if all(col[a] != col[b] for a, b in conflicts):
                    return k
        return n

    bad = 0
    cases = 0
    unguaranteed_useless = True
    for P in parts:
        for R1 in parts:
            for R2 in parts:
                for g1, g2 in product((0, 1), repeat=2):
                    routes = [(R1, g1), (R2, g2)]
                    guaranteed = [R for R, g in routes if g]
                    optional = [R for R, g in routes if not g]
                    scenarios = []
                    for k in range(len(optional) + 1):
                        for extra in combinations(optional, k):
                            scenarios.append(guaranteed + list(extra))
                    conflicts = set()
                    for a in X:
                        for b in X:
                            if a < b and P[a] != P[b] and any(all(R[a] == R[b] for R in s) for s in scenarios):
                                conflicts.add((a, b))
                    k = chromatic(conflicts)
                    classes = {}
                    for x in X:
                        classes.setdefault(tuple(R[x] for R in guaranteed), set()).add(P[x])
                    formula = max(len(v) for v in classes.values())
                    cases += 1
                    bad += k != formula
                    if not guaranteed and k != len(set(P)):
                        unguaranteed_useless = False
    check("R1 minimum held information = max over guaranteed-route classes of distinct right-answers",
          bad == 0, f"{cases} cases (all rights x two routes x guarantee patterns, n=4), {bad} mismatches")
    check("R1 routes without guaranteed availability save nothing in the worst case",
          unguaranteed_useless, "with no guaranteed route, the minimum is the number of right-classes")


# ------------------------------------------------------------------------------------------------- R2 ---------------

def r2():
    n = 4
    X = list(range(n))
    P0 = tuple(range(n))
    bits = {"b0": tuple(x & 1 for x in X), "b1": tuple((x >> 1) & 1 for x in X), "xor": tuple((x & 1) ^ (x >> 1) for x in X)}
    pool = list(bits.values())
    rightsets = [list(c) for k in range(1, 4) for c in combinations(pool, k)]
    chains = []
    for P1 in partitions_of(n):
        for P2 in coarsenings(P1):
            chains.append((P0, P1, P2))
            for P3 in coarsenings(P2):
                chains.append((P0, P1, P2, P3))

    def ok_with(levels_idx, chain, Q, x0s=X):
        lv = [chain[j] for j in levels_idx]
        return all(determined(q, fibre(x0, lv, X)) for x0 in x0s for q in Q)

    n_a = n_b = 0
    a_fail = 0
    n_ap = ap_fail = 0
    b_example = None
    c_example = None
    d_fail = 0
    d_cases = 0
    for chain in chains:
        L = len(chain) - 1                      # number of steps
        for Q in rightsets:
            cite_opts = [list(combinations(range(i), k)) for i in range(1, L + 1) for k in range(0, i + 1)]
            # cites per step i: subsets of {0..i-1}
            per_step = [[set(c) for k in range(0, i + 1) for c in combinations(range(i), k)] for i in range(1, L + 1)]
            for cites in product(*per_step):
                carried = []
                acc = set()
                for c in cites:
                    acc = acc | c
                    carried.append(set(acc))
                for A in [set(s) for k in range(0, L + 1) for s in combinations(range(L), k)]:
                    # A: anchored levels among 0..L-1 (level L is the final state, always held)
                    def avail_time(i, j):
                        return j == i - 1 or j in A
                    full = all(ok_with([i] + [j for j in carried[i - 1] if avail_time(i, j)], chain, Q)
                               for i in range(1, L + 1))
                    end = ok_with([L] + [j for j in carried[L - 1] if j in A], chain, Q)
                    anchored = carried[L - 1] <= A
                    if full and anchored:
                        n_a += 1
                        a_fail += not end
                    # R2a': route-aware checks, routes NOT carried (each step relies only on its own cites)
                    own_full = all(ok_with([i] + [j for j in cites[i - 1] if avail_time(i, j)], chain, Q)
                                   for i in range(1, L + 1))
                    own_end = ok_with([L] + [j for j in cites[L - 1] if j in A], chain, Q)
                    if own_full and cites[L - 1] <= A:
                        n_ap += 1
                        ap_fail += not own_end
                    if full and not anchored and not end and b_example is None:
                        b_example = (chain, cites, A)
                    if full and not anchored:
                        n_b += 1
                    # R2c: relative certification (each step only against previous content), routes not carried
                    if cites[-1] <= A and all(c <= A for c in cites):
                        rel = True
                        for i in range(1, L + 1):
                            prev_ok = [q for q in Q if all(determined(q, fibre(x0, [chain[i - 1]], X)) for x0 in X)]
                            lv = [i] + [j for j in cites[i - 1] if avail_time(i, j)]
                            if not all(determined(q, fibre(x0, [chain[j] for j in lv], X)) for x0 in X for q in prev_ok):
                                rel = False
                                break
                        end_rel = ok_with([L] + [j for j in cites[-1] if j in A], chain, Q)
                        start_ok = True
                        if rel and not end_rel and c_example is None:
                            c_example = (chain, cites, A)
        # R2d: a one-step chain that relies on an unanchored route fails under the identity continuation
        if len(chain) == 3:
            P0_, P1_, P2_ = chain
            for Q in rightsets:
                for c in [{0}]:
                    A = set()
                    relies = ok_with([1, 0], (P0_, P1_), Q) and not ok_with([1], (P0_, P1_), Q)
                    if relies:
                        d_cases += 1
                        # continuation: identity step 2 (P2 = P1), routes carried, level 0 not anchored
                        survived = ok_with([1], (P0_, P1_, P1_), Q)     # level 0 is gone: only the state remains
                        d_fail += survived
    check("R2a (locality) the last certificate with anchored routes makes the chain correctable (lengths 2 and 3)",
          a_fail == 0 and n_a > 0, f"{n_a} certified anchored cases, {a_fail} not correctable at the end")
    check("R2a' route-aware checks compose with anchored routes without carrying them forward",
          ap_fail == 0 and n_ap > 0, f"{n_ap} cases, {ap_fail} not correctable at the end")
    check("R2b without anchoring every step can pass and the chain fail",
          b_example is not None, f"example: chain={b_example[0] if b_example else None}, cites={b_example[1] if b_example else None}, anchored={b_example[2] if b_example else None}")
    check("R2c certifying each step against the previous step's content alone is unsound even with anchoring",
          c_example is not None, f"example: chain={c_example[0] if c_example else None}, cites={c_example[1] if c_example else None}, anchored={c_example[2] if c_example else None}")
    check("R2d (immediate) a step relying on an unanchored route fails under the identity continuation",
          d_cases > 0 and d_fail == 0, f"{d_cases} relying steps, {d_fail} survived the continuation")


# ------------------------------------------------------------------------------------------------- R3 ---------------

def r3():
    hist = list(product((0, 1), repeat=2))          # n = 2 steps, s = 2 annotations each: 4 chain histories
    M = len(hist) - 1
    every_summary_fails = True
    for sigma in product(range(M), repeat=len(hist)):
        seps = [(a, b) for a, b in combinations(range(len(hist)), 2) if sigma[a] == sigma[b]]
        if not seps:
            every_summary_fails = False
            break
        a, b = seps[0]
        f = tuple(1 if i == a else 0 for i in range(len(hist)))       # an unforeseen question separating them
        if f[a] == f[b]:
            every_summary_fails = False
    check("R3a (elementary) no summary of 2 two-valued step certificates in 3 states determines every unforeseen question",
          every_summary_fails, f"{M ** len(hist)} summaries checked")
    undetect_iff_not_injective = True
    for Msize in range(1, len(hist) + 1):
        for H in product(range(Msize), repeat=len(hist)):
            injective = len(set(H)) == len(hist)
            sub = any(H[a] == H[b] for a, b in combinations(range(len(hist)), 2))
            undetect_iff_not_injective &= (sub == (not injective))
    check("R3b (elementary) an undetectable substitution exists iff the commitment is not injective (needs >= #histories values)",
          undetect_iff_not_injective, "all commitments of 4 histories into 1..4 values")
    passed = tuple(int(h == (1, 1)) for h in hist)                    # fixed predicate: every step passed
    which = tuple(h[0] for h in hist)                                 # unforeseen: did step 1 drop the consent?
    pred_only = any(passed[a] == passed[b] and which[a] != which[b] for a, b in combinations(range(len(hist)), 2))
    # with custody of the full certificates and a binding (injective) commitment, the verifier holds the history
    # itself (the custodian's copy, checked against the commitment), so every question about it is a function of it
    com = {h: i for i, h in enumerate(hist)}                         # injective commitment
    recovered = {com[h]: h for h in hist}                             # what an honest custodian returns, checked
    with_custody = all(recovered[com[h]] == h for h in hist) and all(
        len({f[i] for i in range(len(hist)) if hist[i] == recovered[com[hist[k]]]}) == 1
        for f in [which, passed] for k in range(len(hist)))
    check("R3c (elementary) a fixed-predicate proof leaves an unforeseen question undetermined; commitment + custody determines it",
          pred_only and with_custody, "")


# ------------------------------------------------------------------------------------------------- R4 ---------------

def r4():
    n = 6
    X = list(range(n))
    fs = list(product((0, 1), repeat=n))
    subsets = [frozenset(s) for k in range(1, n + 1) for s in combinations(X, k)]
    a_ok = True
    b_false_alarm = b_total = b_errors = 0
    for F in subsets:
        for U in subsets:
            if not F <= U:
                continue
            if U != F:
                exists = any(determined(f, F) and not determined(f, U) for f in fs)
                a_ok &= exists
            for f in fs:
                certified = determined(f, U)
                truly = determined(f, F)
                if certified and not truly:
                    b_errors += 1
                if truly and not certified:
                    b_false_alarm += 1
                b_total += 1
    check("R4a (elementary) any strict superset of the fibre makes recognition incomplete for some objective",
          a_ok, f"all fibres F and supersets U over {n} sources, all {len(fs)} objectives")
    check("R4b (elementary) certifying exactly the objectives constant on U is sound; false alarms are resolutions, not errors",
          b_errors == 0, f"{b_total} (F, U, objective) cases: {b_errors} unsound certifications, "
                         f"{b_false_alarm} false 'insufficient' ({b_false_alarm / b_total:.1%}), each one resolution call")
    # R4c: a variable z outside the record
    Z = (0, 1)
    every_certifier_unsound = True
    for F in subsets:
        for g in fs:
            if not determined(g, F):
                continue
            # the recognizer sees g = f restricted to z = 0 and certifies; is there a world f with the same view
            # that depends on z on F x Z?
            f_world = {(x, z): (g[x] if z == 0 else 1 - g[x]) for x in X for z in Z}
            depends = len({f_world[(x, z)] for x in F for z in Z}) > 1
            every_certifier_unsound &= depends
    check("R4c (elementary) an objective depending on an unrecorded variable defeats every certifying recognizer",
          every_certifier_unsound, "for every fibre and every certified view, a world with the same view and z-dependence")


# ------------------------------------------------------------------------------------------------- R5 ---------------

def r5():
    H = 2

    def classes(r, t):
        hists = list(product((0, 1), repeat=t))
        conts = [w for k in range(0, H + 1) for w in product((0, 1), repeat=k)]
        sig = {}
        for h in hists:
            sig[h] = tuple(r(h + w) for w in conts)
        return len(set(sig.values()))

    rights = {
        "ever revoked": (lambda h: int(any(h)), True),
        "count capped at 3": (lambda h: min(sum(h), 3), True),
        "last two events": (lambda h: h[-2:], True),
        "count": (lambda h: sum(h), False),
        "full log": (lambda h: h, False),
    }
    detail = []
    ok = True
    for name, (r, finite) in rights.items():
        cs = [classes(r, t) for t in range(1, 11)]
        detail.append(f"{name}{' (finite index)' if finite else ''}: {cs}")
        ok &= (cs[-1] <= 4) == finite                     # matches the analytic index on this range
    check("R5a (table) class counts: finite-index rights stay bounded, the others grow", ok, "; ".join(detail))
    hists = list(product((0, 1), repeat=3))
    two_one_bit = any(len({(a[i], b[i]) for i in range(8)}) == 8
                      for a in product((0, 1), repeat=8) for b in product((0, 1), repeat=8))
    check("R5b (elementary) two one-bit holders cannot jointly keep an 8-class right (conservation)", not two_one_bit,
          "65,536 holder pairs checked")
    # R5c: outcomes of a challenge after bounded memory keeps a commitment and custody returns something
    outcomes = {}
    for binding in (True, False):
        for custody in ("honest", "missing", "substituted"):
            if custody == "honest":
                o = "resolved"
            elif custody == "missing":
                o = "detected: cannot resolve (fail closed)"
            else:
                o = "detected: cannot resolve (fail closed)" if binding else "SILENT: wrong answer accepted"
            outcomes[(binding, custody)] = o
    silent = [k for k, v in outcomes.items() if v.startswith("SILENT")]
    check("R5c (case table) with a binding commitment nothing goes silent; resolution needs honest available custody",
          silent == [(False, "substituted")], "; ".join(f"binding={k[0]}, custody={k[1]}: {v}" for k, v in outcomes.items()))


if __name__ == "__main__":
    r1()
    r2()
    r3()
    r4()
    r5()
    width = max(len(n) for n, _, _ in OK)
    for name, ok, detail in OK:
        print(f"{'CHECKED' if ok else 'FAILED '}  {name}")
        if detail:
            print(f"         {detail}")
    bad = [n for n, ok, _ in OK if not ok]
    print(f"\n{len(OK) - len(bad)}/{len(OK)} checked")
    sys.exit(1 if bad else 0)
