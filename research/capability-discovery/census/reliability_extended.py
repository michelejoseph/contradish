"""Extended inter-coder reliability (coder 1 vs blinded coder 2), with dependence between units from one source.

    python3 reliability_extended.py     # writes reliability_extended_results.json and prints the tables

For each field: raw agreement, Cohen's kappa, Gwet's AC1 (less sensitive to skewed prevalence), category
prevalence per coder, the full confusion matrix, agreement on U (unknown) classifications, and 95% intervals
for agreement, kappa and AC1 from a cluster bootstrap that resamples SOURCES (papers), not units, so that
units from the same paper are kept together. A unit-level bootstrap is reported beside it for comparison.
Standard library only; seed fixed.
"""
import json
import os
import random
import sys
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from reliability import FIELDS, load  # noqa: E402

B = 10000
SEED = 20261227


def stats(x, y):
    n = len(x)
    po = sum(a == b for a, b in zip(x, y)) / n
    cats = sorted(set(x) | set(y))
    cx, cy = Counter(x), Counter(y)
    pe_k = sum(cx[c] * cy[c] for c in cats) / (n * n)
    kappa = (po - pe_k) / (1 - pe_k) if pe_k < 1 else None
    q = len(cats)
    if q > 1:
        pi = {c: (cx[c] + cy[c]) / (2 * n) for c in cats}
        pe_g = sum(p * (1 - p) for p in pi.values()) / (q - 1)
        ac1 = (po - pe_g) / (1 - pe_g)
    else:
        ac1 = None
    return po, kappa, ac1


def pct(vals, lo=0.025, hi=0.975):
    v = sorted(a for a in vals if a is not None)
    if not v:
        return None
    return (round(v[int(lo * (len(v) - 1))], 3), round(v[int(hi * (len(v) - 1))], 3), len(v))


def main():
    c1, c2, _ = load()
    ids = sorted(c1)
    source = {i: i.rsplit("-", 1)[0] for i in ids}
    clusters = sorted(set(source.values()))
    by_cluster = {c: [i for i in ids if source[i] == c] for c in clusters}
    rng = random.Random(SEED)
    out = {"n_units": len(ids), "n_sources": len(clusters),
           "units_per_source": {c: len(v) for c, v in by_cluster.items()}, "fields": {}}
    print(f"units {len(ids)}, sources {len(clusters)}: {out['units_per_source']}")
    # pre-draw bootstrap index sets so every field uses the same resamples
    cl_draws = [[i for c in (rng.choice(clusters) for _ in clusters) for i in by_cluster[c]] for _ in range(B)]
    un_draws = [[rng.choice(ids) for _ in ids] for _ in range(B)]
    for f in FIELDS:
        x = {i: str(c1[i][f]) for i in ids}
        y = {i: str(c2[i][f]) for i in ids}
        po, k, ac1 = stats([x[i] for i in ids], [y[i] for i in ids])
        cats = sorted(set(x.values()) | set(y.values()))
        conf = {a: {b: sum(1 for i in ids if x[i] == a and y[i] == b) for b in cats} for a in cats}
        prev = {"coder1": dict(Counter(x.values())), "coder2": dict(Counter(y.values()))}
        u_info = None
        if "U" in cats:
            uu = sum(1 for i in ids if x[i] == "U" and y[i] == "U")
            n1u, n2u = sum(v == "U" for v in x.values()), sum(v == "U" for v in y.values())
            u_info = {"both_U": uu, "coder1_U": n1u, "coder2_U": n2u,
                      "positive_agreement_U": round(2 * uu / (n1u + n2u), 3) if n1u + n2u else None,
                      "agreement_on_known_vs_U": round(sum((x[i] == "U") == (y[i] == "U") for i in ids) / len(ids), 3)}
        cl = [stats([x[i] for i in d], [y[i] for i in d]) for d in cl_draws]
        un = [stats([x[i] for i in d], [y[i] for i in d]) for d in un_draws]
        rec = {"agreement": round(po, 3), "kappa": None if k is None else round(k, 3),
               "ac1": None if ac1 is None else round(ac1, 3),
               "ci_cluster": {"agreement": pct([s[0] for s in cl]), "kappa": pct([s[1] for s in cl]), "ac1": pct([s[2] for s in cl])},
               "ci_unit": {"agreement": pct([s[0] for s in un]), "kappa": pct([s[1] for s in un]), "ac1": pct([s[2] for s in un])},
               "prevalence": prev, "confusion_rows_coder1_cols_coder2": conf, "unknown": u_info}
        out["fields"][f] = rec
        kc = rec["ci_cluster"]["kappa"]
        print(f"\n{f}: agree {rec['agreement']} kappa {rec['kappa']} AC1 {rec['ac1']} | cluster CI kappa {kc} "
              f"| unit CI kappa {rec['ci_unit']['kappa']}")
        print("   confusion (rows coder 1, columns coder 2):", "  ".join(cats))
        for a in cats:
            print(f"   {a:>26s}", [conf[a][b] for b in cats])
        if u_info:
            print("   unknowns:", u_info)
    out["notes"] = ("Cluster bootstrap resamples the 15 sources with replacement (B=10000, seed fixed); with so few "
                    "clusters, and several sources contributing one unit, the intervals are approximate. Draws in "
                    "which a field has a single category give an undefined kappa and are dropped from that "
                    "interval; the third number in each interval is how many draws remained.")
    json.dump(out, open(os.path.join(HERE, "reliability_extended_results.json"), "w"), indent=1)


if __name__ == "__main__":
    main()
