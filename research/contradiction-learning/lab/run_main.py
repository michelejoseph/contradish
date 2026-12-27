"""Main experiment (Step 7). Usage: python3 run_main.py OUTDIR [query|passive|entangled] [seeds...]"""
import csv, json, os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import worlds, query_learners as ql, passive

CAP = 100_000


def run_query(fam, seed, mode, xor_frac=None):
    w = worlds.World(fam, seed, xor_frac=xor_frac)
    L = ql.QueryLearner(w, mode, seed=seed)
    for spec in w.train_specs:
        L.solve(w.task(spec, stream=1), cap=CAP)
    rows = []
    for name, specs in (("R", w.R_specs), ("H", w.H_specs)):
        for k, spec in enumerate(specs):
            t = w.task(spec, stream=2)
            sol = L.solve(t, cap=CAP, update=False)
            acc = ql.evaluate(w, t, sol)
            rows.append(dict(family=fam, seed=seed, set=name, task=k, learner=mode,
                             labels=sol["labels"] if acc >= 0.9 else CAP, solved=int(acc >= 0.9),
                             accuracy=round(acc, 4), library=len(L.library)))
    return rows


def run_passive(fam, seed, kind):
    w = worlds.World(fam, seed)
    P = passive.Passive(w, kind, seed=seed)
    P.curriculum()
    rows = []
    for name, specs in (("R", w.R_specs), ("H", w.H_specs)):
        for k, spec in enumerate(specs):
            n = P.test(spec, cap=CAP)
            rows.append(dict(family=fam, seed=seed, set=name, task=k, learner=kind,
                             labels=n if n is not None else CAP, solved=int(n is not None), accuracy="", library=""))
    return rows


if __name__ == "__main__":
    out, what = sys.argv[1], sys.argv[2]
    seeds = [int(s) for s in sys.argv[3:]] or [0, 1, 2, 3, 4]
    os.makedirs(out, exist_ok=True)
    rows, t0 = [], time.time()
    for fam in "AB":
        for seed in seeds:
            if what == "query":
                for mode in ("none", "success", "contradiction"):
                    rows += run_query(fam, seed, mode)
            elif what == "entangled":
                for mode in ("none", "success", "contradiction"):
                    rows += run_query(fam, seed, mode, xor_frac=0.7)
            elif what == "reptile":
                rows += run_passive(fam, seed, "reptile")
            else:
                for kind in ("finetune", "cbp", "snp", "anil", "randfeat"):
                    rows += run_passive(fam, seed, kind)
            print(what, fam, seed, f"{time.time() - t0:.0f}s", flush=True)
    with open(os.path.join(out, f"{what}.csv"), "w", newline="") as f:
        wr = csv.DictWriter(f, fieldnames=list(rows[0])); wr.writeheader(); wr.writerows(rows)
