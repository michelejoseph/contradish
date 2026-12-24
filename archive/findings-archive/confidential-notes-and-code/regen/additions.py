"""Do pure additions (a cheaper internal path, every old path kept) erode independent regenerability once unused
independent skills atrophy? In a fixed graph additions never raise any cost (monotonicity). Here the graph moves."""
import json, random
import regen as R
from dynamics import taus, used_by_independents

def run(seed, atrophy, periods=40, b=8, A=5, add=True):
    rng = random.Random(seed)
    n = rng.randint(8, 14)
    rules = []
    for c in range(n):
        P = frozenset(rng.sample([x for x in range(n) if x != c], rng.randint(0, 2)))
        rules.append((P, c, rng.randint(2, 4), "ind"))
    held = set(rng.sample(range(n), n // 3))
    unheld = [c for c in range(n) if c not in held]
    tasks_ind = rng.sample(unheld, max(1, len(unheld) // 2))
    if not max(taus(n, rules, held)[1]) <= b:
        return None
    last = {i: 0 for i in range(len(rules))}
    for t in range(periods):
        # the system adds one cheaper internal path per period to something it needs (its tasks = all unheld)
        t_all, _ = taus(n, rules, held)
        opts = [c for c in unheld if t_all[c] > 1]
        if opts and add:
            c = rng.choice(opts)
            rules.append((frozenset(), c, 1, "int"))          # an internal service: cost 1, no prerequisites
            last[len(rules) - 1] = t
        for i in used_by_independents(n, rules, held, tasks_ind):
            last[i] = t
        for c in tasks_ind:                                     # each independent task, done by its cheapest route
            pass
        if atrophy:
            keep = [i for i, r in enumerate(rules) if r[3] != "ind" or t - last.get(i, 0) < A]
            rules = [rules[i] for i in keep]
            last = {k: last.get(i, t) for k, i in enumerate(keep)}
    t_all, t_ind = taus(n, rules, held)
    return dict(ind_ok=sum(1 for c in unheld if t_ind[c] <= b) / len(unheld),
                all_ok=sum(1 for c in unheld if t_all[c] <= b) / len(unheld),
                ind_rules=sum(1 for r in rules if r[3] == "ind"))

out = {}
for label, atrophy, add in (("no atrophy, additions", False, True), ("atrophy, no additions (control)", True, False),
                            ("atrophy, additions", True, True)):
    rs = [r for r in (run(s, atrophy, add=add) for s in range(200)) if r]
    out[label] = dict(
        runs=len(rs),
        share_unheld_independently_regenerable=round(sum(r["ind_ok"] for r in rs) / len(rs), 3),
        share_unheld_regenerable_by_anyone=round(sum(r["all_ok"] for r in rs) / len(rs), 3),
        runs_with_some_loss=sum(1 for r in rs if r["ind_ok"] < 1),
        mean_independent_rules_left=round(sum(r["ind_rules"] for r in rs) / len(rs), 2))
print(json.dumps(out, indent=1)); json.dump(out, open("additions.json", "w"), indent=1)
