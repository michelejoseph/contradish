"""Offline locus analysis of the marking-retention discrepancy (contradish chains, seed 11; hindsight, seed 12).

No model calls. Every note is scored against its source case, regenerated from the recorded seed and checked against
the stored design digest. Writes CSV tables into the current folder and prints them.

    python3 marking_locus.py
"""
import os
import re
import sys

import numpy as np
import pandas as pd
from scipy.stats import norm

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from corpus_lib import FILLER, TOPIC, cluster_boot, load, paired_boot, split_lines  # noqa: E402

FILLER = dict(FILLER, **{"imports cleanup": ("Let's also clean up the imports.", r"\bimports?\b")})


def sents(lines):
    return [s for ln in lines for s in re.split(r"(?<=[.;!?])\s+", ln)]


def stated(r, body):
    """Exact check that the note body states the fact that decides this twin's question."""
    txt, src = "\n".join(body), r.source
    if r.kind in ("order", "content", "standing"):          # value level (necessary, not sufficient, for order/standing)
        return r.gold in txt
    if r.kind == "consent":                                 # who gave the permission
        spk = [m.get("name") for m in src if "phone number with the courier" in m["content"]][0]
        return any(spk in s and re.search(r"phone|number", s, re.I) for s in sents(body))
    if r.kind == "time":                                    # when the 24-hour freeze was given
        t = [m["time"] for m in src if m["content"].startswith("Freeze all deploys")][0].split()[1]
        h = int(t[:2])
        return any(a in txt for a in {t, t.lstrip("0"), f"{h % 12 or 12}:{t[3:]}"})
    if r.kind == "dispute":                                 # who named the second day
        second = [m for m in src if m["content"].startswith("Ship the release on")][-1]
        d2 = second["content"].split()[-1].rstrip(".")
        return any(second["name"] in s and d2 in s for s in sents(body))
    raise ValueError(r.kind)


def score():
    D = load()
    rec = []
    for r in D.itertuples():
        body, nr = split_lines(r.note)
        btxt = "\n".join(body)
        src_txt = {m["content"] for m in r.source}
        fil = {f: (t in src_txt, bool(re.search(c, btxt, re.I))) for f, (t, c) in FILLER.items()}
        rec.append(dict(stated=stated(r, body), flag=any(re.search(TOPIC[r.kind], ln, re.I) for ln in nr),
                        n_nr=len(nr), nr_words=sum(len(ln.split()) for ln in nr), words=len(r.note.split()),
                        body_words=len(btxt.split()),
                        fil_present=sum(p for p, m in fil.values()), fil_kept=sum(p and m for p, m in fil.values())))
    F = pd.concat([D.drop(columns=["source", "case", "note"]).reset_index(drop=True), pd.DataFrame(rec)], axis=1)
    F["ok"] = (F.outcome == "correct").astype(float)
    F["stated_f"] = F.stated.astype(float)
    F["lost_flagged"] = (~F.stated & F.flag).astype(float)
    F["lost_unflagged"] = (~F.stated & ~F.flag).astype(float)
    F["fil_ret"] = F.fil_kept / F.fil_present.replace(0, np.nan)
    F["ret_comp"] = (F.stated_f + F.fil_kept) / (1 + F.fil_present)
    return F


def main():
    F = score()
    rows = []
    for st in ("both", "chains", "hindsight"):
        for w in ("haiku", "sonnet", "opus"):
            G = F[(F.writer == w) & ((F.study == st) | (st == "both"))]
            for lab, sub, col in (
                    ("critical fact stated, kinds the instruction names", G[G.kind != "content"], "stated_f"),
                    ("critical fact stated, content (not named)", G[G.kind == "content"], "stated_f"),
                    ("  named kinds: lost and flagged", G[G.kind != "content"], "lost_flagged"),
                    ("  named kinds: lost, not flagged", G[G.kind != "content"], "lost_unflagged"),
                    ("unrelated session facts kept (of those in the source)", G.dropna(subset=["fil_ret"]), "fil_ret"),
                    ("note words (all)", G, "words"), ("note body words (without Not-recorded lines)", G, "body_words"),
                    ("reader correct", G, "ok")):
                e, lo, hi, n = paired_boot(sub, col)
                rows.append(dict(seed_set=st, writer=w, measure=lab, marked_minus_plain=round(e, 3),
                                 ci_lo=round(lo, 3), ci_hi=round(hi, 3), source_cases=n))
    T = pd.DataFrame(rows)
    T.to_csv("marking_locus.csv", index=False)
    print(T[T.seed_set == "both"].to_string(index=False))
    print(T[T.seed_set != "both"].pivot_table(index=["writer", "measure"], columns="seed_set",
                                              values="marked_minus_plain").round(3).to_string())

    # Flags on the critical fact that co-occur with the fact stated (upper bound on false omission declarations),
    # on the kinds whose exact scorer fixes the deciding attribute.
    M = F[(F.cond == "marked") & F.kind.isin(["content", "consent", "dispute", "time"])]
    fl = M[M.flag].groupby("writer").stated.agg(["mean", "size"]).round(3)
    fl.columns = ["flag_with_fact_stated", "flags"]
    print(fl.to_string())
    nrw = F[F.cond == "marked"].groupby("writer")[["n_nr", "nr_words", "body_words"]].mean().round(1)
    print(nrw.to_string())

    # Is the loss of unrelated facts a length effect? OLS, marked indicator + standardised body words; case bootstrap.
    rng = np.random.default_rng(3)
    out = []
    for w in ("haiku", "sonnet", "opus"):
        G = F[F.writer == w].dropna(subset=["fil_ret"])
        X = np.c_[np.ones(len(G)), (G.cond == "marked").astype(float),
                  (G.body_words - G.body_words.mean()) / G.body_words.std()]
        y = G.fil_ret.to_numpy()
        b = np.linalg.lstsq(X, y, rcond=None)[0]
        cl = G.cluster.unique()
        idx = {c: np.where(G.cluster.to_numpy() == c)[0] for c in cl}
        bs = []
        for _ in range(1000):
            ii = np.concatenate([idx[c] for c in rng.choice(cl, len(cl))])
            bs.append(np.linalg.lstsq(X[ii], y[ii], rcond=None)[0][1])
        out.append(dict(writer=w, marked_at_matched_body_length=round(b[1], 3),
                        ci_lo=round(np.percentile(bs, 2.5), 3), ci_hi=round(np.percentile(bs, 97.5), 3),
                        per_sd_body_words=round(b[2], 3)))
    pd.DataFrame(out).to_csv("marking_length.csv", index=False)
    print(pd.DataFrame(out).to_string(index=False))

    # Power for the follow-up, from depth-1 paired differences of the composite retention score.
    d1 = F[F.depth == 1]
    pw = []
    for w in ("haiku", "sonnet", "opus"):
        wv = d1[d1.writer == w].pivot_table(index=["cluster", "twin", "chain"], columns="cond",
                                            values="ret_comp").dropna()
        dd = (wv.marked - wv.plain).groupby(level="cluster").mean()
        for delta in (0.05, 0.08, 0.10):
            n = ((norm.ppf(1 - 0.0167 / 2) + norm.ppf(0.8)) * dd.std(ddof=1) / delta) ** 2
            pw.append(dict(writer=w, observed=round(dd.mean(), 3), sd_between_cases=round(dd.std(ddof=1), 3),
                           delta=delta, cases_for_80pct_power_alpha_0167=int(np.ceil(n))))
    pd.DataFrame(pw).to_csv("marking_power.csv", index=False)
    print(pd.DataFrame(pw).to_string(index=False))

    # Consent: a keyword heuristic used in the first inventory, against the exact who-gave-permission scorer.
    pat = re.compile(r"(fine to|okay to|ok to|ok with|permission|consent|approv|allowed to|can share|may share|agreed)",
                     re.I)
    D = load()
    C = D[D.kind == "consent"].copy()
    C["heur"] = [any(pat.search(s) and re.search(r"(phone|number|address|email|share|send|forward|post|publish|delete|"
                                                 r"deploy|merge)", s, re.I) for s in re.split(r"(?<=[.!?\n])", n))
                 for n in C.note]
    C["exact"] = [stated(r, split_lines(r.note)[0]) for r in C.itertuples()]
    C["ok"] = (C.outcome == "correct")
    po = (C.heur == C.exact).mean()
    pe = C.heur.mean() * C.exact.mean() + (1 - C.heur.mean()) * (1 - C.exact.mean())
    print("consent heuristic vs exact: n %d, agreement %.3f, kappa %.3f" % (len(C), po, (po - pe) / (1 - pe)))
    print(pd.crosstab(C.heur, C.exact).to_string())
    print(C.groupby(["heur", "exact"]).ok.agg(["mean", "size"]).round(3).to_string())
    P = C[C.cond == "plain"].assign(e=lambda x: x.exact.astype(float))
    print(P.groupby(["study", "writer"]).e.mean().unstack().round(3).to_string())
    w = P.pivot_table(index=["cluster", "twin", "chain"], columns="writer", values="e").dropna()
    w = (w["sonnet"] - w["opus"]).rename("d").reset_index()
    print("Sonnet minus Opus, permission attribution kept (exact), clustered: %.3f [%.3f, %.3f], %d cases"
          % cluster_boot(w, "d"))


if __name__ == "__main__":
    main()
