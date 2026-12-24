"""Transfer: problems re-run with an inherited library = the concepts that appeared in successful held-out solutions.
The mechanism files are unchanged (hashes in MECHANISM_FROZEN_SHA256.txt)."""
import json, ast, sys, run, engine as E
src = json.load(open("results/held_invent.json"))
lib = E.Lib()
for r in src:
    if not r["solved"]: continue
    for rnd, kind, name, d, sc in r["library"]:
        if name in r["sentence"]:
            {"pred": lib.preds, "op": lib.ops, "rel": lib.rels}[kind][name] = ast.literal_eval(d)
            lib.log.append((rnd, kind, name, ast.literal_eval(d), sc))
print("inherited:", [(n, str(d)) for _, _, n, d, _ in lib.log], flush=True)
names = sys.argv[1].split(","); res = []
for nm in names:
    r, l2, s = run.solve(nm, lib, invent=True, max_rounds=40)
    r.pop("lib", None)
    r["library"] = [(a, b, c, str(d), e) for a, b, c, d, e in l2.log]
    res.append(r); print(nm, r["solved"], r.get("sentence"), f"{r['cost']:.3g}", flush=True)
    json.dump(res, open("results/transfer_inherited.json", "w"), indent=1, default=str)
