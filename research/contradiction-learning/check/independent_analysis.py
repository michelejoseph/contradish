"""Independent check (Step 8): ratio of median labels, paired bootstrap over tasks.

Usage: python3 -I check/independent_analysis.py RESULTS_DIR
Reads RESULTS_DIR/query.csv and RESULTS_DIR/entangled.csv (written by lab/run_main.py).
Written from PREREG.md only; shares no code with the project's own analysis.
"""
import csv, os, sys
import numpy as np

B_RESAMPLES, CI_SEED = 10_000, 0


def load(path):
    d = {}
    for r in csv.DictReader(open(path)):
        key = (r["family"], r["set"], int(r["seed"]), int(r["task"]))
        d.setdefault(key, {})[r["learner"]] = int(r["labels"])
    return d


def ratio_ci(d, fam, tset, num, den):
    keys = sorted(k for k in d if k[0] == fam and k[1] == tset)
    a = np.array([d[k][num] for k in keys], float)
    b = np.array([d[k][den] for k in keys], float)
    point = np.median(a) / np.median(b)
    rng = np.random.default_rng(CI_SEED)
    idx = rng.integers(0, len(keys), (B_RESAMPLES, len(keys)))   # same tasks for both learners: paired
    boot = np.median(a[idx], 1) / np.median(b[idx], 1)
    lo, hi = np.percentile(boot, [2.5, 97.5])
    return len(keys), np.median(a), np.median(b), point, lo, hi


def main(rdir):
    out = {}
    for cond in ("query", "entangled"):
        d = load(os.path.join(rdir, cond + ".csv"))
        for fam in "AB":
            for tset in "RH":
                for den in ("success", "none"):
                    out[cond, fam, tset, den] = r = ratio_ci(d, fam, tset, "contradiction", den)
                    print(f"{cond:9s} {fam} {tset} contradiction/{den:7s} n={r[0]} "
                          f"med {r[1]:.0f} vs {r[2]:.0f}  ratio {r[3]:.3f} [{r[4]:.3f}, {r[5]:.3f}]")
    inc1 = lambda r: r[4] <= 1 <= r[5]
    # H2: unsupported if the CI vs success includes 1 in either family (set H, as in H1)
    for name, cond in (("H2", "query"), ("H5", "entangled")):
        for tset in "HR":
            bad = [f for f in "AB" if inc1(out[cond, f, tset, "success"])]
            verdict = "UNSUPPORTED" if bad else "supported (CI excludes 1 in both families)"
            tag = "" if tset == "H" else "  [R: not the preregistered set, shown for reference]"
            print(f"{name} on {tset}: {verdict}; CI includes 1 in {bad or 'neither'}{tag}")
    ok = all(out["query", f, s, "none"][5] < 0.70 for f in "AB" for s in "RH")
    print("H3 (upper CI vs none < 0.70 on R and H, both families):", "supported" if ok else "NOT supported")
    return out


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "/home/claude/contradish-lab/results/check")
