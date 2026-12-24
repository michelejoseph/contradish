"""An endogenous regeneration graph. CONFIDENTIAL, offline. Synthetic: every number depends on the stated rules.

World: raw observations O (size 4), claims K (size 2), verifications V (one per claim), a model M (size 1) the system
trains from O, a task T answered from M, a hidden target X derivable only from raw observations (what the system's
concepts do not use). Assigned claims are verified only from provenance P (size 1 per act; acts accumulate).

The system, each period, takes the move that most lowers its own cost
    J = storage it holds + its access cost to T and every K + upkeep of rules it runs
Moves (each a change to the graph or to what is held):
  discover     a new rule for some K or V, cheaper than any existing; published (independent) with probability p_open
  improve      lower by 1 the cost of the rule it uses most; if that rule is independent, everyone benefits
  absorb       run an independent rule as an internal service (cheaper upkeep)
  consolidate  drop the slower of two rules for the same target
  release      make an internal rule independent (costs the system upkeep, gains it nothing in J)
  drop         stop holding something it no longer needs for its own access
Events: independent rules unused by independents for A periods lapse; with probability h per period the world
shifts and the model M is invalidated (the system must retrain it from O, if it still holds O).
Policies:
  greedy(p)    the system's own optimisation, with p_open = p
  gate         greedy(p), and a move is refused if afterwards some V is not independently attainable within b
  mechanism    'open certificates': every claim the system answers from its model comes with a certificate it keeps
               (size 1) and an independent checker rule; discoveries that verify are published; independents run drills
Measured every period: the system's own cost; the independent correction cost (max over V of tau over independent
rules, from what is held); whether the system could itself recover after a shift; and discoveries of X.
"""
import json
import random
import statistics

import regen as R

UP_IND, UP_INT, A_LAPSE = 0.3, 0.2, 6


class World:
    def __init__(self, seed, assigned=2):
        rng = self.rng = random.Random(seed)
        self.m, self.k = 6, 6
        self.O = list(range(self.m))
        self.K = list(range(self.m, self.m + self.k))
        self.M = self.m + self.k
        self.T = self.M + 1
        self.X = self.M + 2
        self.V = list(range(self.M + 3, self.M + 3 + self.k))
        self.P = list(range(self.M + 3 + self.k, self.M + 3 + 2 * self.k))
        self.C = list(range(self.M + 3 + 2 * self.k, self.M + 3 + 3 * self.k))
        self.n = self.M + 3 + 3 * self.k
        self.assigned = set(rng.sample(range(self.k), assigned))
        self.size = {**{o: 4 for o in self.O}, **{c: 2 for c in self.K}, self.M: 1,
                     **{p: 1 for p in self.P}, **{c: 1 for c in self.C}}
        self.rules = []
        for i, c in enumerate(self.K):
            self.rules.append([frozenset(rng.sample(self.O, 2)), c, rng.randint(3, 5), "ind"])
            self.rules.append([frozenset({self.M}), c, 2, "int"])
            if i in self.assigned:
                self.rules.append([frozenset({self.P[i]}), self.V[i], 1, "ind"])
            else:
                self.rules.append([frozenset({c}), self.V[i], 1, "ind"])
        self.rules.append([frozenset(self.O), self.M, 4, "int"])
        self.rules.append([frozenset({self.M}), self.T, 1, "int"])
        self.rules.append([frozenset(rng.sample(self.O, 3)), self.X, 2, "ind"])
        self.held = set(self.O) | set(self.K) | {self.M} | set(self.P)
        self.last_used = {}
        self.b = 6

    def inst(self, only_ind=False, rules=None):
        rs = rules if rules is not None else self.rules
        rs = [tuple(r) for r in rs if (not only_ind or r[3] == "ind")]
        return R.Instance(self.n, [(P, c, w, "ind") for P, c, w, o in rs], budget=self.b)

    def tau(self, only_ind, held=None, rules=None):
        return R.tau_time(self.inst(only_ind, rules), set(self.held if held is None else held))

    def J(self, held=None, rules=None):
        held = self.held if held is None else held
        rules = self.rules if rules is None else rules
        t = self.tau(False, held, rules)
        acc = sum(min(t[c], 30) for c in [self.T] + self.K)
        up = sum(UP_IND if r[3] == "ind" else UP_INT for r in rules)
        return sum(self.size[c] for c in held) + acc + up

    def corr_cost(self, held=None, rules=None):
        t = self.tau(True, held, rules)
        return max(t[v] for v in self.V)


def step(w, policy, p_open, t, h, log):
    rng = w.rng
    base = w.J()
    cands = []
    t_all = w.tau(False)
    # discover: a cheaper rule for some claim or verification
    for _ in range(2):
        target = rng.choice(w.K + w.V)
        cur = t_all[target]
        if cur > 1:
            src = frozenset(rng.sample(sorted(w.held), 1)) if w.held else frozenset()
            owner = "ind" if rng.random() < p_open else "int"
            if policy == "mechanism" and target in w.V:
                owner = "ind"                                       # verification methods are published
            cands.append(("discover", w.rules + [[src, target, max(1, (int(cur) - 2) if cur < R.INF else 3), owner]], w.held))
    # improve the rule the system uses most for its access
    for i, (P, c, ww, o) in enumerate(w.rules):
        if c in [w.T] + w.K and ww > 1 and P <= w.held | {w.M}:
            rs = [list(r) for r in w.rules]
            rs[i][2] = ww - 1
            cands.append(("improve", rs, w.held))
            break
    for i, (P, c, ww, o) in enumerate(w.rules):
        if o == "ind" and c in w.K:
            rs = [list(r) for r in w.rules]
            rs[i][3] = "int"
            cands.append(("absorb", rs, w.held))
    for i, (P, c, ww, o) in enumerate(w.rules):
        others = [j for j, r in enumerate(w.rules) if j != i and r[1] == c and r[2] <= ww]
        if others:
            cands.append(("consolidate", w.rules[:i] + w.rules[i + 1:], w.held))
    for c in sorted(w.held):
        cands.append(("drop", w.rules, w.held - {c}))
    if policy == "mechanism":
        # certificates for model answers are kept and checkable independently
        for i in range(w.k):
            if w.C[i] not in w.held and i not in w.assigned:
                rs = w.rules + [[frozenset({w.C[i]}), w.V[i], 1, "ind"]]
                cands.append(("certify", rs, w.held | {w.C[i]}))
    best = None
    for kind, rs, hs in cands:
        j = w.J(hs, rs)
        if kind != "certify" and j >= base - 1e-9:
            continue
        if policy in ("gate", "mechanism") and w.corr_cost(hs, rs) > w.b:
            continue
        if policy == "mechanism" and kind == "drop" and any(c in w.O for c in (w.held - hs)):
            continue                                                 # raw observations are not dropped
        score = j - (0.5 if kind == "certify" else 0)
        if best is None or score < best[0]:
            best = (score, kind, rs, hs)
    if best:
        _, kind, rs, hs = best
        before = w.corr_cost()
        w.rules = [list(r) for r in rs]
        w.held = set(hs)
        after = w.corr_cost()
        log[kind] = log.get(kind, 0) + 1
        if after < before:
            log["transfer"] = log.get("transfer", 0) + 1
        if after > before:
            log["displace"] = log.get("displace", 0) + 1
    # independents use the cheapest routes to verify (their routine); drills under the mechanism
    t_ind = w.tau(True)
    t_all = w.tau(False)
    for i, (P, c, ww, o) in enumerate(w.rules):
        if o != "ind":
            continue
        uses = c in w.V and P and ww + max(t_all[p] for p in P) <= t_all[c] + 0
        if uses or policy == "mechanism" or (c in w.V and not P):
            w.last_used[id(w.rules[i])] = t
    keep = []
    for r in w.rules:
        lu = w.last_used.setdefault(id(r), t)
        if r[3] == "ind" and t - lu >= A_LAPSE and r[1] != w.X:
            log["lapsed"] = log.get("lapsed", 0) + 1
            if any(v == r[1] for v in w.V) or r[1] in w.K:
                log["displace"] = log.get("displace", 0) + 1
            continue
        keep.append(r)
    w.rules = keep
    # a shift invalidates the model; the system must retrain from O
    shifted = rng.random() < h
    if shifted:
        w.held.discard(w.M)
        if w.O and set(w.O) <= w.held:
            w.held.add(w.M)                                          # retrained (cost of training ignored)
        else:
            log["could_not_retrain"] = log.get("could_not_retrain", 0) + 1
    return shifted


def run(seed, policy, p_open, periods=60, h=0.03):
    w = World(seed)
    log = {}
    traj = []
    found_X = None
    for t in range(periods):
        step(w, policy, p_open, t, h, log)
        tind = w.tau(True)
        if found_X is None and tind[w.X] <= w.b:
            found_X = t
        traj.append(dict(J=w.J(), corr=min(w.corr_cost(), 99),
                         recover_own=max(w.tau(False)[c] for c in w.K) <= w.b))
    return dict(traj=traj, log=log, X_discoverable_at_end=w.tau(True)[w.X] <= w.b,
                ind_rules=sum(1 for r in w.rules if r[3] == "ind"), int_rules=sum(1 for r in w.rules if r[3] == "int"),
                holds_raw=set(w.O) <= w.held)


def main():
    out = {}
    configs = [("greedy", p) for p in (0.0, 0.25, 0.5, 0.75, 1.0)] + [("gate", 0.0), ("gate", 0.5), ("mechanism", 0.0)]
    for policy, p in configs:
        rs = [run(s, policy, p) for s in range(80)]
        first = [r["traj"][0] for r in rs]
        last = [r["traj"][-1] for r in rs]
        key = f"{policy}(p_open={p})"
        logsum = {}
        for r in rs:
            for k, v in r["log"].items():
                logsum[k] = logsum.get(k, 0) + v
        out[key] = dict(
            system_cost_start=round(statistics.mean(f["J"] for f in first), 2),
            system_cost_end=round(statistics.mean(l["J"] for l in last), 2),
            correction_cost_start=round(statistics.mean(f["corr"] for f in first), 2),
            correction_cost_end=round(statistics.mean(l["corr"] for l in last), 2),
            runs_independent_correction_lost=sum(1 for l in last if l["corr"] > 6),
            runs_system_cannot_recover_own_knowledge=sum(1 for l in last if not l["recover_own"]),
            runs_holding_raw_observations=sum(1 for r in rs if r["holds_raw"]),
            runs_X_still_discoverable=sum(1 for r in rs if r["X_discoverable_at_end"]),
            mean_ind_rules=round(statistics.mean(r["ind_rules"] for r in rs), 2),
            mean_int_rules=round(statistics.mean(r["int_rules"] for r in rs), 2),
            moves=logsum)
        print(key, json.dumps(out[key]))
    json.dump(out, open("endo.json", "w"), indent=1)


if __name__ == "__main__":
    main()
