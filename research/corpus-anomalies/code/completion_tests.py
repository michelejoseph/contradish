"""Offline tests that bear on whether omission marking changes when a writer stops (a completion criterion) or what it
selects (information-selection competence). No model calls.

Filler lines are placed at random positions by the case generator (retention._session), independently of their type,
so their position in the session is assigned by the generator, not chosen by the writer. That makes the position
analysis (section d) the one test here that does not condition on anything the writer produced.

    python3 completion_tests.py        # from research/corpus-anomalies/results/
"""
import os
import re
import sys

import numpy as np
import pandas as pd
from scipy.stats import norm, spearmanr

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import marking_locus as ML  # noqa: E402
from corpus_lib import cluster_boot, load, split_lines  # noqa: E402

WRITERS = ("haiku", "sonnet", "opus")
KEY = ["writer", "cluster", "twin", "chain", "fact"]


def fact_table(D):
    rows, order = [], []
    for r in D.itertuples():
        body, nr = split_lines(r.note)
        btxt = "\n".join(body)
        msgs = [m for m in r.source if m["role"] != "system"]
        facts = {"critical": (True, ML.stated(r, body), None)}
        pts = []
        for f, (t, c) in ML.FILLER.items():
            idx = [i for i, m in enumerate(msgs) if m["content"] == t]
            hit = re.search(c, btxt, re.I)
            facts[f] = (bool(idx), bool(hit), idx[0] / len(msgs) if idx else None)
            if idx and hit:
                pts.append((idx[0], hit.start()))
        if len(pts) >= 3:
            order.append(dict(writer=r.writer, cond=r.cond, rho=spearmanr(*zip(*pts))[0]))
        for f, (pres, kept, pos) in facts.items():
            if pres:
                rows.append(dict(study=r.study, writer=r.writer, cluster=r.cluster, twin=r.twin, chain=r.chain,
                                 cond=r.cond, fact=f, kept=float(kept), pos=pos, words=len(r.note.split()),
                                 body_words=len(btxt.split()), n_nr=len(nr)))
    return pd.DataFrame(rows), pd.DataFrame(order).dropna()


def slope_ci(g, rng, B=2000):
    X = np.c_[np.ones(len(g)), g.pos.to_numpy()]
    y = g.d.to_numpy()
    b = np.linalg.lstsq(X, y, rcond=None)[0][1]
    cl = g.cluster.unique()
    idx = {c: np.where(g.cluster.to_numpy() == c)[0] for c in cl}
    bs = [np.linalg.lstsq(X[ii], y[ii], rcond=None)[0][1]
          for ii in (np.concatenate([idx[c] for c in rng.choice(cl, len(cl))]) for _ in range(B))]
    return b, np.percentile(bs, 2.5), np.percentile(bs, 97.5), len(cl)


def tost_cases(sd, margin, true_diff=0.0, alpha=0.05, power=0.8):
    za = norm.ppf(1 - alpha)
    for n in range(4, 5000):
        se = sd / np.sqrt(n)
        if norm.cdf((margin - true_diff) / se - za) - norm.cdf((-margin - true_diff) / se + za) >= power:
            return n


def main():
    FT, OR = fact_table(load())
    notes = FT.drop_duplicates(["writer", "cluster", "twin", "chain", "cond"])

    print("(a) note length and the 200-word limit")
    a = notes.assign(over_180=notes.words > 180, over_200=notes.words > 200).groupby(["writer", "cond"])
    print(pd.concat([a[["over_180", "over_200"]].mean().round(3), a.words.median().rename("median_words")], axis=1)
          .to_string())

    print("\n(b) within marked notes: correlation of the number of 'Not recorded' lines with body words")
    mk = notes[notes.cond == "marked"]
    for w in WRITERS:
        g = mk[mk.writer == w]
        print(f"  {w}: {np.corrcoef(g.n_nr, g.body_words)[0, 1]:.2f}")

    W = FT.pivot_table(index=KEY, columns="cond", values="kept").dropna().reset_index()
    sal = FT[FT.cond == "plain"].groupby(["writer", "fact"]).kept.mean().rename("salience").reset_index()
    W = W.merge(sal, on=["writer", "fact"])
    rng = np.random.default_rng(0)
    print("\n(c1) nestedness: when a marked note keeps fewer facts, is its set inside the paired plain note's set?")
    for w in WRITERS:
        sub, base = [], []
        for _, g in W[W.writer == w].groupby(["cluster", "twin", "chain"]):
            p, m = g.plain.to_numpy(), g.marked.to_numpy()
            if m.sum() < p.sum():
                sub.append(bool(np.all(m <= p)))
                k = int(m.sum())
                tr = []
                for _ in range(200):
                    pick = np.zeros(len(p))
                    pick[rng.choice(len(p), k, replace=False)] = 1
                    tr.append(np.all(pick <= p))
                base.append(np.mean(tr))
        print(f"  {w}: {len(sub)} pairs, subset {np.mean(sub):.3f}, size-matched random baseline {np.mean(base):.3f}")

    print("\n(c2) P(dropped under marking | kept in the plain note), by fact type; and rank correlation with the "
          "fact type's plain keep rate")
    K = W[W.plain == 1].assign(dropped=lambda x: 1 - x.marked)
    print(K.groupby(["writer", "fact"]).dropped.mean().unstack(0).round(3).to_string())
    for w in WRITERS:
        g = K[K.writer == w].groupby("fact").agg(drop=("dropped", "mean"), sal=("salience", "first"))
        print(f"  {w}: rank correlation {g.sal.rank().corr(g['drop'].rank()):.2f} over {len(g)} fact types")

    print("\n(d) unrelated facts: marked minus plain, regressed on position in the source (0 = first message, "
          "1 = last); positions are set by the generator")
    P = FT[FT.fact != "critical"]
    Wq = P.pivot_table(index=KEY + ["pos", "study"], columns="cond", values="kept").dropna().reset_index()
    Wq["d"] = Wq.marked - Wq.plain
    rows = []
    for st in ("chains", "hindsight", "both"):
        for w in WRITERS:
            g = Wq[(Wq.writer == w) & ((Wq.study == st) | (st == "both"))]
            b, lo, hi, n = slope_ci(g, np.random.default_rng(5))
            rows.append(dict(seeds=st, writer=w, slope=round(b, 3), ci_lo=round(lo, 3), ci_hi=round(hi, 3),
                             source_cases=n))
    pd.DataFrame(rows).to_csv("marking_position.csv", index=False)
    print(pd.DataFrame(rows).to_string(index=False))
    third = pd.cut(Wq.pos, [0, 1 / 3, 2 / 3, 1.0001], labels=["early", "middle", "late"], include_lowest=True)
    print(Wq.assign(third=third).groupby(["writer", "third"], observed=True).d.mean().unstack().round(3).to_string())
    Wq["purpose"] = Wq.chain.str.split(">").str[0]
    print(Wq.groupby(["purpose", "writer"]).apply(lambda g: np.polyfit(g.pos, g.d, 1)[0], include_groups=False)
          .unstack().round(3).to_string())
    print("  mean source position by filler type:", P.groupby("fact").pos.mean().round(3).to_dict())

    print("\n(e) does a note follow session order? Spearman between a fact's session position and its place in the "
          "note, notes with at least three kept facts")
    print(OR.groupby(["writer", "cond"]).rho.agg(["median", "mean", "size"]).round(3).to_string())

    print("\n(f) cases needed for 80% power in a TOST with margin 0.05 (alpha 0.05), from the between-case SD of the "
          "depth-1 composite retention difference (results/marking_power.csv)")
    out = []
    for w, sd in (("sonnet", 0.130), ("haiku", 0.155), ("opus", 0.077)):
        for td in (0.0, 0.02, 0.03):
            out.append(dict(writer=w, sd_between_cases=sd, true_difference=td, cases=tost_cases(sd, 0.05, td)))
    pd.DataFrame(out).to_csv("marking_power_equivalence.csv", index=False)
    print(pd.DataFrame(out).to_string(index=False))
    za = norm.ppf(0.95)
    for w, sd in (("sonnet", 0.130), ("haiku", 0.155), ("opus", 0.077)):
        se = sd / 6
        print(f"  TOST power at 36 cases, true difference 0: {w} "
              f"{max(0.0, norm.cdf(0.05 / se - za) - norm.cdf(-0.05 / se + za)):.3f}")


if __name__ == "__main__":
    main()
