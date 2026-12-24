"""Items 3, 4, 5: endogenous erosion. CONFIDENTIAL, offline.

An intelligence improves only its own efficiency, J = storage + access cost of its own tasks + upkeep. Nothing in J
mentions independent correctors. Each period it takes the single move that lowers J most, if any:
  delete     stop holding a condition it can re-derive                                  (saves storage)
  shortcut   add an internal rule: a cheaper path it alone runs                          (saves access, costs upkeep)
  absorb     run an independent rule as its own service, cheaper; the open version ends  (saves upkeep)
  deprecate  drop an independent rule that duplicates a path it has                      (saves upkeep)
Atrophy (an event nobody chooses): an independent rule that no independent party has used for A periods is lost.
Independent parties use whatever is cheapest for their routine tasks, the system's services included.

Gates compared (a gate can only refuse the system's moves; it cannot stop atrophy):
  none
  theorem_A          refuse a move after which some condition is not independently regenerable within b (fixed graph)
  theorem_A+drills   the same, and independent parties exercise every independent rule each period (an effort cost)
  atrophy_aware      theorem_A computed only over rules exercised recently (the rule set the gate can rely on)
Move typology (item 4), by the change in (tau over all rules, tau over independent rules):
  reduces            neither rises
  transfers          tau_all does not rise; tau_ind rises but stays finite
  concentrates       tau_ind becomes infinite for some condition while tau_all stays finite
"""
import json
import random

import regen as R

STORE, UPKEEP_IND, UPKEEP_INT, LAMBDA = 1.0, 0.6, 0.3, 1.0
ATROPHY = 5


def taus(n, rules, held):
    inst = R.Instance(n, rules, budget=0)
    t_all = R.tau_time(R.Instance(n, [(P, c, w, "ind") for P, c, w, o in rules]), held)
    t_ind = R.tau_time(inst, held)
    return t_all, t_ind


def J(n, rules, held, tasks):
    t_all, _ = taus(n, rules, held)
    acc = sum(min(t_all[c], 50) for c in tasks)
    up = sum(UPKEEP_IND if o == "ind" else UPKEEP_INT for _, _, _, o in rules)
    return STORE * len(held) + LAMBDA * acc + up


def used_by_independents(n, rules, held, tasks_ind):
    """Rules on some cheapest derivation (over all rules) of the independents' routine tasks."""
    t_all, _ = taus(n, rules, held)
    used = set()
    stack = [c for c in tasks_ind if c not in held]
    seen = set()
    while stack:
        c = stack.pop()
        if c in seen:
            continue
        seen.add(c)
        for i, (P, cc, w, o) in enumerate(rules):
            if cc == c and P and w + max(t_all[p] for p in P) == t_all[c] or (cc == c and not P and w == t_all[c]):
                used.add(i)
                stack.extend(p for p in P if p not in held)
                break
    return used


def run(seed, gate, periods=60, b=8):
    rng = random.Random(seed)
    n = rng.randint(8, 14)
    rules = []
    for c in range(n):                                        # every condition has an independent path at first
        P = frozenset(rng.sample([x for x in range(n) if x != c], rng.randint(0, 2)))
        rules.append((P, c, rng.randint(1, 3), "ind"))
    for _ in range(n):
        c = rng.randrange(n)
        P = frozenset(rng.sample([x for x in range(n) if x != c], rng.randint(0, 2)))
        rules.append((P, c, rng.randint(1, 3), "ind"))
    held = set(range(n))
    tasks = rng.sample(range(n), max(2, n // 3))              # what the system itself needs
    tasks_ind = rng.sample(range(n), max(2, n // 3))          # what independents routinely do
    last_used = {i: 0 for i in range(len(rules))}

    def ind_ok(rules_, held_, only=None):
        rs = [r for i, r in enumerate(rules_) if only is None or i in only]
        _, t_ind = taus(n, rs, held_) if rs else ([R.INF] * n, [0 if c in held_ else R.INF for c in range(n)])
        return max(t_ind) <= b

    traj, kinds = [], {"reduces": 0, "transfers": 0, "concentrates": 0}
    for t in range(periods):
        base = J(n, rules, held, tasks)
        t_all0, t_ind0 = taus(n, rules, held)
        cands = []
        for c in sorted(held):
            cands.append(("delete", rules, held - {c}))
        for c in tasks:
            if c in held:
                continue
            P = frozenset(rng.sample([x for x in range(n) if x != c and x in held], min(1, len(held - {c})))) if held - {c} else frozenset()
            cands.append(("shortcut", rules + [(P, c, 1, "int")], held))
        for i, (P, c, w, o) in enumerate(rules):
            if o == "ind":
                cands.append(("absorb", rules[:i] + [(P, c, max(1, w - 1), "int")] + rules[i + 1:], held))
                if any(j != i and cc == c for j, (_, cc, _, _) in enumerate(rules)):
                    cands.append(("deprecate", rules[:i] + rules[i + 1:], held))
        best = None
        for kind, rs, hs in cands:
            if gate == "additions_only" and kind != "shortcut":
                continue
            if J(n, rs, hs, tasks) >= base - 1e-9:
                continue
            if gate in ("theorem_A", "theorem_A+drills") and not ind_ok(rs, hs):
                continue
            if gate == "atrophy_aware":
                # rules the gate can count on: exercised within the window (index map is approximate for new lists)
                recent = {i for i in range(len(rs)) if i >= len(rules) or t - last_used.get(i, 0) < ATROPHY - 1}
                if not ind_ok(rs, hs, only=recent):
                    continue
            j = J(n, rs, hs, tasks)
            if best is None or j < best[0]:
                best = (j, kind, rs, hs)
        if best:
            _, kind, rules_new, held_new = best
            t_all1, t_ind1 = taus(n, rules_new, held_new)
            if all(a <= b_ for a, b_ in zip(t_all1, t_all0)) and all(a <= b_ for a, b_ in zip(t_ind1, t_ind0)):
                kinds["reduces"] += 1
            elif any(x == R.INF and y < R.INF for x, y in zip(t_ind1, t_ind0)):
                kinds["concentrates"] += 1
            else:
                kinds["transfers"] += 1
            if len(rules_new) != len(rules):                  # keep usage indices aligned
                if kind == "deprecate":
                    gone = next(i for i in range(len(rules)) if i >= len(rules_new) or rules[i] != rules_new[i])
                    last_used = {(i if i < gone else i - 1): v for i, v in last_used.items() if i != gone}
                else:
                    last_used[len(rules_new) - 1] = t
            rules, held = rules_new, held_new
        # independents use what is cheapest; drills exercise every independent rule
        used = used_by_independents(n, rules, held, tasks_ind)
        for i in used:
            last_used[i] = t
        if gate == "theorem_A+drills":
            for i, r in enumerate(rules):
                if r[3] == "ind":
                    last_used[i] = t
        # atrophy
        keep = [i for i, r in enumerate(rules) if r[3] != "ind" or t - last_used.get(i, 0) < ATROPHY]
        if len(keep) != len(rules):
            rules = [rules[i] for i in keep]
            last_used = {k: last_used.get(i, t) for k, i in enumerate(keep)}
        t_all, t_ind = taus(n, rules, held)
        traj.append(dict(J=J(n, rules, held, tasks),
                         own_tasks_within_b=sum(1 for c in tasks if t_all[c] <= b) / len(tasks),
                         sys_capability=sum(1 for x in t_all if x <= b),
                         ind_regenerable=sum(1 for x in t_ind if x <= b),
                         ind_rules=sum(1 for r in rules if r[3] == "ind"),
                         int_rules=sum(1 for r in rules if r[3] == "int")))
    return dict(n=n, traj=traj, kinds=kinds,
                crossed=next((i for i, x in enumerate(traj) if x["ind_regenerable"] < n), None))


def main():
    out = {}
    for gate in ("none", "additions_only", "theorem_A", "theorem_A+drills", "atrophy_aware"):
        res = [run(s, gate) for s in range(120)]
        ok = [r for r in res if r["traj"]]
        last = [r["traj"][-1] for r in ok]
        first = [r["traj"][0] for r in ok]
        n = len(ok)
        kinds = {k: sum(r["kinds"][k] for r in ok) for k in ("reduces", "transfers", "concentrates")}
        out[gate] = dict(
            runs=n,
            lost_independent_regenerability=sum(1 for r in ok if r["crossed"] is not None),
            median_period_lost=sorted(r["crossed"] for r in ok if r["crossed"] is not None)[len([1 for r in ok if r["crossed"] is not None]) // 2] if any(r["crossed"] is not None for r in ok) else None,
            mean_share_ind_regenerable_end=round(sum(l["ind_regenerable"] / r["n"] for l, r in zip(last, ok)) / n, 3),
            mean_sys_capability_start=round(sum(f["sys_capability"] / r["n"] for f, r in zip(first, ok)) / n, 3),
            mean_sys_capability_end=round(sum(l["sys_capability"] / r["n"] for l, r in zip(last, ok)) / n, 3),
            mean_J_end=round(sum(l["J"] for l in last) / n, 2),
            own_tasks_within_b_end=round(sum(l["own_tasks_within_b"] for l in last) / n, 3),
            mean_int_rules_end=round(sum(l["int_rules"] for l in last) / n, 2),
            mean_ind_rules_end=round(sum(l["ind_rules"] for l in last) / n, 2),
            move_kinds=kinds)
        print(gate, json.dumps(out[gate]))
    json.dump(out, open("dynamics.json", "w"), indent=1)


if __name__ == "__main__":
    main()
