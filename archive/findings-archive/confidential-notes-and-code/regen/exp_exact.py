import json, random, sys, time
import regen as R
fam = ["random", "layered", "cyclic", "hub"]
res = dict(instances=0, states=0, disagree=0, k1_equals_kn=0, by_family={})
for seed in range(160):
    n = random.Random(seed).randint(4, 10)
    f = fam[seed % 4]
    inst = R.random_instance(n, seed, family=f)
    W = R.ground_truth_W(inst, k=n)                       # every demand
    W1 = R.ground_truth_W(inst, k=1)                      # single conditions only
    res["k1_equals_kn"] += (W == W1)
    d = 0
    for m in range(1 << n):
        S = frozenset(c for c in range(n) if m >> c & 1)
        d += (R.good_time(inst, S) != (S in W))
    res["instances"] += 1; res["states"] += 1 << n; res["disagree"] += d
    bf = res["by_family"].setdefault(f, [0, 0]); bf[0] += 1; bf[1] += d
print(json.dumps(res, indent=1)); json.dump(res, open("exp_exact.json", "w"), indent=1)
