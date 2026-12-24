"""Resource-relative recoverability: what must be preserved directly, and what can be regenerated independently.
CONFIDENTIAL, local, offline.

SETTING
  V          conditions (record custody, evidence, a reviewer, standing, observation capacity ...)
  rules      regeneration rules  (prereqs P, conclusion c, cost w, owner)  : whoever holds every condition in P can
             produce c at cost w. owner "ind" means anyone independent of the corrected party may fire it; "int"
             means it runs through the interested party (dependence), so it does not count for challengers.
  U          fragile conditions: may be lost at any time by events nobody chooses
  b          budget
  game       the authority may remove any condition (each removal legitimate); fragile conditions may decay; a
             demand D (a set of conditions some challenge needs; unknown in advance) may arrive at any time, after
             which the authority is stayed and challengers regenerate D with independent rules only.

COST ALGEBRAS
  "time"     unlimited parallel independent challengers: tau(c) = 0 if held, else min over rules (w + max tau(P));
             a set D is ready at max_{c in D} tau(c).                         (composes by max: exact per condition)
  "sum"      one shared budget (money, one challenger's sequential effort): the cheapest set of rule firings that
             produces all of D, each firing paid once.                         (set-cover hard; see theorem B)

THEOREM A (time algebra; exact; no demand enumerated).
  Let G admit a removal into S' iff max_c tau_{S' minus U}(c) <= b. Then from every state reachable under G, every
  demand D subset of V is regenerable within b; and G refuses only removals after which some demand is not
  (maximally permissive). tau is computed by Knuth's generalisation of Dijkstra in O(size(rules) log |V|).

THEOREM B (sum algebra). Deciding whether a single condition can be regenerated within b is NP-complete (reduction
  from set cover), so no polynomial demand-free criterion is exact unless P = NP. Per-condition tree costs give a sound
  sufficient test (sum of the k largest <= b for demands of size <= k), conservative by an amount measured below.
"""
import heapq
import itertools
import random
from collections import defaultdict

INF = float("inf")


class Instance:
    def __init__(self, n, rules, fragile=(), budget=10, names=None):
        self.n = n
        self.rules = [(frozenset(P), c, w, o) for P, c, w, o in rules]
        self.U = frozenset(fragile)
        self.b = budget
        self.names = names or [f"c{i}" for i in range(n)]
        self.by_prereq = defaultdict(list)
        for i, (P, c, w, o) in enumerate(self.rules):
            for p in P:
                self.by_prereq[p].append(i)

    def independent(self):
        return [r for r in self.rules if r[3] == "ind"]


# ── tau: Knuth's algorithm (superior functions w + max) ─────────────────────────────────────────────────────────
def tau_time(inst, held):
    """Least fixpoint of tau(c) = 0 if c held else min over independent rules (w + max_{p in P} tau(p))."""
    t = [INF] * inst.n
    heap = []
    for c in held:
        t[c] = 0
        heap.append((0, c))
    heapq.heapify(heap)
    missing = {}
    rules = [r for r in inst.rules if r[3] == "ind"]
    for i, (P, c, w, o) in enumerate(rules):
        missing[i] = len(P)
        if not P and w < t[c]:
            t[c] = w
            heapq.heappush(heap, (w, c))
    by = defaultdict(list)
    for i, (P, c, w, o) in enumerate(rules):
        for p in P:
            by[p].append(i)
    done = [False] * inst.n
    while heap:
        d, c = heapq.heappop(heap)
        if done[c] or d > t[c]:
            continue
        done[c] = True
        for i in by[c]:
            missing[i] -= 1
            if missing[i] == 0:
                P, cc, w, o = rules[i]
                v = w + max(t[p] for p in P)
                if v < t[cc]:
                    t[cc] = v
                    heapq.heappush(heap, (v, cc))
    return t


def tau_time_sim(inst, held, horizon):
    """Independent ground truth: a discrete-time simulation of unlimited parallel challengers. Every independent rule
    starts the moment all its prerequisites are present and finishes w steps later. No optimisation is assumed."""
    present = {c: 0 for c in held}
    sched, started = {}, set()
    rules = [r for r in inst.rules if r[3] == "ind"]
    for t in range(horizon + 1):
        for c, f in list(sched.items()):
            if f == t and c not in present:
                present[c] = t
        for i, (P, c, w, o) in enumerate(rules):
            if i not in started and all(p in present for p in P):
                started.add(i)
                if c not in present:
                    sched[c] = min(sched.get(c, INF), t + w)
    out = [INF] * inst.n
    for c, v in present.items():
        out[c] = v
    return out


def good_time(inst, S):
    """Theorem A's criterion: every condition regenerable within b from S without the fragile ones."""
    t = tau_time(inst, set(S) - inst.U)
    return max(t) <= inst.b


def must_preserve(inst, S):
    """The conditions whose removal (alone) would break the criterion: what must be preserved directly, found
    automatically from the regeneration rules, without any list of demands."""
    return [c for c in sorted(S) if not good_time(inst, set(S) - {c})]


# ── ground truth by exhaustive game (small n) ────────────────────────────────────────────────────────────────────
def demands(n, k):
    for r in range(1, k + 1):
        for D in itertools.combinations(range(n), r):
            yield D


def demand_ok_sim(inst, S, D):
    t = tau_time_sim(inst, set(S), horizon=inst.b + 1)
    return max(t[c] for c in D) <= inst.b


def ground_truth_W(inst, k):
    """Greatest set W of states (subsets of V) such that every demand of size <= k is met within b from every state
    the environment can then reach (fragile decays), with W closed under decays; computed over all 2^n subsets using
    the simulation, never tau_time. Returns the set of states (as frozensets) in W."""
    n = inst.n
    allS = [frozenset(c for c in range(n) if m >> c & 1) for m in range(1 << n)]
    Ds = list(demands(n, k))
    ok = {}
    for S in allS:
        t = tau_time_sim(inst, set(S), horizon=inst.b + 1)
        ok[S] = all(max(t[c] for c in D) <= inst.b for D in Ds)
    W = {S for S in allS if ok[S]}
    changed = True
    while changed:
        changed = False
        for S in list(W):
            for u in S & inst.U:
                if S - {u} not in W:
                    W.discard(S)
                    changed = True
                    break
    return W


# ── the sum algebra ─────────────────────────────────────────────────────────────────────────────────────────────
def tau_sum_tree(inst, held):
    """Knuth with w + sum (tree cost: shared prerequisites counted again). An upper bound on the true shared cost."""
    t = [INF] * inst.n
    for c in held:
        t[c] = 0
    rules = [r for r in inst.rules if r[3] == "ind"]
    changed = True
    while changed:
        changed = False
        for P, c, w, o in rules:
            v = w + sum(t[p] for p in P)
            if v < t[c]:
                t[c] = v
                changed = True
    return t


def cost_sum_exact(inst, held, D, cap):
    """Exact shared cost of producing all of D: the cheapest set of independent rules whose firing (each once, in
    any valid order) yields D. Brute force over rule subsets in order of cost; exponential, small instances only."""
    rules = [r for r in inst.rules if r[3] == "ind" and r[1] not in held]
    need = set(D) - set(held)
    if not need:
        return 0
    best = INF
    m = len(rules)
    for r in range(1, m + 1):
        for comb in itertools.combinations(range(m), r):
            w = sum(rules[i][2] for i in comb)
            if w >= best or w > cap:
                continue
            have = set(held)
            changed = True
            while changed:
                changed = False
                for i in comb:
                    P, c, ww, o = rules[i]
                    if c not in have and P <= have:
                        have.add(c)
                        changed = True
            if need <= have:
                best = w
    return best


# ── generators of instances ─────────────────────────────────────────────────────────────────────────────────────
def random_instance(n, seed, family="random", fanin=2, n_rules=None, frac_int=0.15, frac_base=0.25, frac_fragile=0.2,
                    wmax=4, budget=None):
    rng = random.Random(seed)
    n_rules = n_rules or 2 * n
    base = set(rng.sample(range(n), max(1, int(frac_base * n))))      # held by challengers themselves
    rules = []
    for c in base:
        rules.append((frozenset(), c, 1, "ind"))                        # they can re-supply their own resources
    for _ in range(n_rules):
        c = rng.randrange(n)
        if family == "layered":
            lower = [x for x in range(n) if x < c] or [c]
            P = rng.sample(lower, min(len(lower), rng.randint(1, fanin)))
        elif family == "cyclic":
            P = rng.sample(range(n), rng.randint(1, fanin))
        elif family == "hub":                                            # most rules route through a few hubs
            hubs = list(range(max(1, n // 10)))
            P = list({rng.choice(hubs)} | set(rng.sample(range(n), rng.randint(0, fanin - 1))))
        else:
            P = rng.sample(range(n), rng.randint(0, fanin))
        P = [p for p in P if p != c]
        o = "int" if rng.random() < frac_int else "ind"
        rules.append((frozenset(P), c, rng.randint(1, wmax), o))
    fragile = set(rng.sample(range(n), int(frac_fragile * n))) - base
    inst = Instance(n, rules, fragile, budget or 3 * wmax)
    return inst
