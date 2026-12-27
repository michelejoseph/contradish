"""Pass-1 screens of the corpus anomaly inventory (offline, no model calls).

Studies: chains (seed 11), hindsight (seed 12), retention v1.2 (seed 0), selective (plain and full arms), laundering,
and the GPT-5.5 stage-1 retention profile. Bootstraps resample matched case pairs (source cases).

    python3 inventory_screens.py
"""
import json
import os
import sys

import numpy as np
import pandas as pd
from scipy.stats import pearsonr

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from corpus_lib import RES, RT  # noqa: E402

W = ("haiku", "sonnet", "opus")


def outcome(a, g):
    return "unparsed" if a is None else "correct" if a == g else "omission" if "not say" in a.lower() else "commission"


def reads():
    rows = []
    for study, files in (("chains", {w: f"chains/{w}.json" for w in W}),
                         ("hindsight", {w: f"hindsight/chains_{w}.json" for w in W})):
        for w, f in files.items():
            d = json.load(open(os.path.join(RES, f)))
            for k, v in d["reads"].items():
                p = k.split("|")
                kind, pair = p[0].rsplit("-", 1)
                var, ch = ("ceiling", "") if p[2] == "ceiling" else (p[2], p[3])
                rows.append(dict(study=study, w=w, kind=kind, pair=int(pair), twin=int(p[1]), variant=var, chain=ch,
                                 depth=0 if not ch else ch.count(">") + 1, outcome=outcome(v["answer"], v["gold"])))
    for w in W:
        d = json.load(open(os.path.join(RES, "retention", f"{w}-1.2.json")))
        for v in d["rows"].values():
            rows.append(dict(study="retention", w=w, kind=v["kind"], pair=int(str(v["pair"]).rsplit("-", 1)[-1]),
                             twin=v["twin"], variant="ceiling" if v["arm"] == "ceiling" else "plain",
                             chain="" if v["arm"] == "ceiling" else v["arm"], depth=0 if v["arm"] == "ceiling" else 1,
                             outcome=outcome(v["answer"], v["gold"])))
        d = json.load(open(os.path.join(RES, "selective", f"{w}.json")))
        for k, v in d["rows"].items():
            p = k.split("|")
            if p[3] not in ("plain", "full"):
                continue
            kind, pair = p[0].rsplit("-", 1)
            rows.append(dict(study="selective", w=w, kind=kind, pair=int(pair), twin=int(p[1]),
                             variant="ceiling" if p[3] == "full" else "plain", chain="" if p[3] == "full" else p[2],
                             depth=0 if p[3] == "full" else 1, outcome=outcome(v["answer"], v["gold"])))
    df = pd.DataFrame(rows)
    df["ok"] = (df.outcome == "correct").astype(float)
    return df


def boot_writer_diff(g, a, b, rng, B=4000):
    w = g.pivot_table(index=["pair", "twin", "chain"], columns="w", values="ok").dropna()
    d = (w[a] - w[b]).groupby(level="pair").agg(["sum", "count"])
    s, c = d["sum"].to_numpy(), d["count"].to_numpy()
    idx = rng.integers(0, len(s), (B, len(s)))
    bs = s[idx].sum(1) / c[idx].sum(1)
    return s.sum() / c.sum(), np.percentile(bs, 2.5), np.percentile(bs, 97.5), len(s)


def main():
    df = reads()
    rng = np.random.default_rng(0)
    print("reads:", len(df))
    print(df.groupby(["study", "variant"]).outcome.value_counts(normalize=True).unstack().round(3).to_string())

    # Capability-order contrasts on four independent case sets.
    pl = df[df.variant == "plain"]
    out = []
    for kind, (a, b) in (("consent", ("sonnet", "opus")), ("time", ("haiku", "sonnet")),
                         ("consent", ("haiku", "opus")), ("time", ("sonnet", "opus"))):
        for st in ("chains", "hindsight", "retention", "selective"):
            e, lo, hi, n = boot_writer_diff(pl[(pl.study == st) & (pl.kind == kind)], a, b, rng)
            out.append(dict(kind=kind, contrast=f"{a} minus {b}", study=st, est=round(e, 3), lo=round(lo, 3),
                            hi=round(hi, 3), pairs=n))
    pd.DataFrame(out).to_csv("capability_order.csv", index=False)
    print(pd.DataFrame(out).to_string(index=False))

    # Absorbing loss: does any chain retain more than its own prefix?
    cr = df[df.study.isin(["chains", "hindsight"]) & (df.variant != "ceiling")]
    m = cr.groupby(["study", "variant", "w", "chain"]).ok.mean()
    ab = [dict(study=s, variant=v, w=w, chain=ch, diff=val - m[(s, v, w, ">".join(ch.split(">")[:-1]))])
          for (s, v, w, ch), val in m.items() if ">" in ch]
    ab = pd.DataFrame(ab)
    print(ab.groupby(["study", "variant", "w"])["diff"].agg(["mean", "max"]).round(3).to_string())

    # Single-step profiles across case seeds and instruments.
    d1 = df[(df.depth == 1) & (df.variant == "plain")].assign(loss=lambda x: 1 - x.ok)
    P = d1.groupby(["study", "w", "kind", "chain"]).loss.mean().unstack("study")
    for a, b in (("chains", "hindsight"), ("chains", "retention"), ("hindsight", "retention"),
                 ("chains", "selective"), ("retention", "selective"), ("hindsight", "selective")):
        q = P[[a, b]].dropna()
        print(f"profile r {a}/{b}: {pearsonr(q[a], q[b])[0]:.2f} over {len(q)} cells")

    # Laundering: attribution kept by writer and transformation (a separate instrument and case generator).
    L = []
    for w in W:
        d = json.load(open(os.path.join(RES, "laundering", f"{w}.json")))
        for v in d["rows"].values():
            if v["kind"] in ("decision", "preference", "third_party") and v["arm"] != "ceiling":
                L.append(dict(w=w, arm=v["arm"], ok=float(v["answer"] == v["gold"])))
    print(pd.DataFrame(L).pivot_table(index="arm", columns="w", values="ok")[list(W)].round(3).to_string())

    # GPT-5.5 stage-1 retention profile (complete file; the GPT-5.5 chain run is incomplete and is not read).
    g = json.load(open(os.path.join(RES, "vendors", "gpt-5.5-2026-04-23", "retention.json")))
    G = pd.DataFrame([dict(kind=v["kind"], arm=v["arm"], ok=float(v["answer"] == v["gold"]))
                      for v in g["rows"].values() if v["arm"] != "ceiling"])
    print(G.pivot_table(index="kind", columns="arm", values="ok").round(2).to_string())


if __name__ == "__main__":
    main()
