import json, sys, time, run, engine as E, pickle
names = sys.argv[1].split(","); mode = sys.argv[2]; out = sys.argv[3]
res = []
for nm in names:
    r, lib, s = run.solve(nm, E.Lib(), invent=(mode == "invent"), max_rounds=40)
    r["library"] = [(a, b, c, str(d), e) for a, b, c, d, e in (r.pop("lib").log if "lib" in r else lib.log)]
    res.append(r); print(nm, mode, r["solved"], r.get("sentence"), f"{r['cost']:.3g}", round(r["secs"], 1), flush=True)
    json.dump(res, open(out, "w"), indent=1, default=str)
