import itertools, json, random
import regen as R
out = dict(pairs=0, false_admit=0, false_refuse=0, both_admit=0, both_refuse=0, singles_not_sufficient=None)
witness = None
for seed in range(120):
    rng = random.Random(seed)
    n = rng.randint(4, 7)
    inst = R.random_instance(n, seed, n_rules=n + 4, wmax=3, budget=5, frac_fragile=0)
    for m in rng.sample(range(1 << n), min(12, 1 << n)):
        S = {c for c in range(n) if m >> c & 1}
        tree = R.tau_sum_tree(inst, S)
        single = {c: R.cost_sum_exact(inst, S, [c], cap=50) for c in range(n)}
        for D in itertools.combinations(range(n), 2):
            exact = R.cost_sum_exact(inst, S, D, cap=50)
            sound = sum(tree[c] for c in D) <= inst.b            # the demand-free, per-condition test
            truth = exact <= inst.b
            out["pairs"] += 1
            out["false_admit"] += sound and not truth
            out["false_refuse"] += truth and not sound
            out["both_admit"] += sound and truth
            out["both_refuse"] += (not sound) and (not truth)
            # sufficiency of per-condition exact costs: same single costs, different pair cost?
            if witness is None and single[D[0]] + single[D[1]] > exact and max(single[D[0]], single[D[1]]) < exact:
                witness = dict(seed=seed, S=sorted(S), D=D, singles=[single[D[0]], single[D[1]]], pair=exact)
out["note"] = "a pair whose shared cost lies strictly between max and sum of its singles: singles do not determine it"
out["singles_not_sufficient"] = witness
print(json.dumps(out, indent=1)); json.dump(out, open("exp_sum.json", "w"), indent=1)
