import json, sys, time
import regen as R, exp_scale_reorder as E
fam, n, fanin, b = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4])
inst = R.random_instance(n, 3, family=fam, fanin=fanin, n_rules=4 * n, budget=b, wmax=4)
t0 = time.perf_counter(); R.good_time(inst, set(range(n))); kt = time.perf_counter() - t0
print(json.dumps(dict(family=fam, n=n, fanin=fanin, budget=b, knuth_ms=round(kt * 1000, 3))), flush=True)
t0 = time.perf_counter(); bdd, good, names = E.build_bdd(inst)
print(json.dumps(dict(family=fam, n=n, fanin=fanin, budget=b, bdd_ok=True, bdd_s=round(time.perf_counter() - t0, 3), bdd_nodes=len(bdd), knuth_ms=round(kt * 1000, 3))), flush=True)
