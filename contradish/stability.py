"""
contradish/stability.py -- is semantic fragility a stable, measurable property of the relationship between meaning and
transformation? (docs/PREREGISTRATION_intervene.md, part 2)

A property of the RELATIONSHIP between a kind of meaning (who set an instruction, which came last, whose consent, ...)
and a transformation (summary, memory, handoff, compaction, and chains of them) should be:

    S1  REPRODUCIBLE   the same cells are fragile on independent case sets (seed 11 against seed 12), per writer
    S2  NOT THE WRITER's  different writers agree on which cells are fragile nearly as well as one writer agrees with
                       itself across case sets
    S3  STRUCTURED     the kind x transformation structure explains more of the variation in loss than which writer did it,
                       each block counted against its chance share (its share of the degrees of freedom)
    S4  PREDICTIVE ON NEW DATA  the frozen profile (seed 0) ranks the cells of a case set it never saw (seed 14, the
                       intervention study's plain arm)
    S5  ACROSS VENDORS  (when available) a writer from another vendor ranks cells as the Anthropic writers do

Cells: writer x chain x distinction; loss = the reader's answer is not right, among twins it gets right from the full
record; plain condition.

    python3 -m contradish.stability score --seed11 results/chains/{haiku,sonnet,opus}.json \
        --seed12 results/hindsight/chains_{haiku,sonnet,opus}.json --seed14 results/intervene/*.json \
        [--vendor results/vendors/gpt-5.5-2026-04-23/chains.json]
"""
from __future__ import annotations

import json
import random
import sys

from contradish import chains as C

SCHEMA, VERSION = "contradish.stability/1", "1.0.0"
REL_OK, REL_LB, AGREE_GAP = 0.60, 0.30, 0.20


def writer_of(model):
    return next((m for m in C.MODELS if m in model), model.split(":")[-1])


def twin_rows_chains(state):
    """(writer, chain, kind, pair, lost) for every final read in the plain condition with a correct ceiling."""
    from contradish import retention as R
    pairs = {p["id"]: p for p in R.generate(state["seed"], state["per_kind"])}
    w = writer_of(state["model"])
    out = []
    for k, r in state["reads"].items():
        parts = k.split("|")
        if len(parts) != 4 or parts[2] != "plain":
            continue
        pid, j, _, chain = parts
        p = pairs.get(pid)
        ce = state["reads"].get("%s|%s|ceiling" % (pid, j))
        if p is None or p["kind"] not in C.ASSIGNED or not ce or ce["answer"] != ce["gold"]:
            continue
        out.append((w, chain, p["kind"], pid, r["answer"] != r["gold"]))
    return out


def twin_rows_intervene(state):
    from contradish import retention as R
    from contradish import intervene as I
    pairs = {p["id"]: p for p in R.generate(I.SEED, I.PER_KIND)}
    w = writer_of(state["writer"])
    out = []
    for k, r in state["reads"].items():
        parts = k.split("|")
        if len(parts) != 4 or parts[2] != "none":
            continue
        pid, j, _, chain = parts
        p = pairs.get(pid)
        ce = state["reads"].get("%s|%s|ceiling" % (pid, j))
        if p is None or not ce or ce["answer"] != ce["gold"]:
            continue
        out.append((w, chain, p["kind"], pid, r["answer"] != r["gold"]))
    return out


def cells(rows):
    acc = {}
    for w, ch, k, _, lost in rows:
        acc.setdefault((w, ch, k), []).append(lost)
    return {c: sum(v) / len(v) for c, v in acc.items()}


def spearman(a, b):
    from contradish.fragility import spearman as sp
    return sp(a, b) if len(a) >= 4 and len(set(a)) > 1 and len(set(b)) > 1 else None


def paired(c1, c2, keyf1, keyf2):
    ks = sorted(set(map(keyf1, c1)) & set(map(keyf2, c2)))
    d1 = {keyf1(c): v for c, v in c1.items()}
    d2 = {keyf2(c): v for c, v in c2.items()}
    return [d1[k] for k in ks], [d2[k] for k in ks]


def measures(r11, r12, r14=None, vendor=None, pred=None):
    c11, c12 = cells(r11), cells(r12)
    writers = sorted({c[0] for c in c12})
    m = {}
    # S1: reproducibility within writer across case sets
    rel = []
    for w in writers:
        a, b = paired({c: v for c, v in c11.items() if c[0] == w}, {c: v for c, v in c12.items() if c[0] == w},
                      lambda c: c, lambda c: c)
        r = spearman(a, b)
        m["S1_reproducibility_" + w] = r
        if r is not None:
            rel.append(r)
    m["S1_reproducibility"] = sum(rel) / len(rel) if rel else None
    # S2: agreement between writers on the same case set (seed 12)
    agree = []
    for i, w1 in enumerate(writers):
        for w2 in writers[i + 1:]:
            a, b = paired({c: v for c, v in c12.items() if c[0] == w1}, {c: v for c, v in c12.items() if c[0] == w2},
                          lambda c: c[1:], lambda c: c[1:])
            r = spearman(a, b)
            m["S2_agreement_%s_%s" % (w1, w2)] = r
            if r is not None:
                agree.append(r)
    m["S2_cross_writer_agreement"] = sum(agree) / len(agree) if agree else None
    m["S2_within_minus_cross"] = (None if None in (m["S1_reproducibility"], m["S2_cross_writer_agreement"])
                                  else m["S1_reproducibility"] - m["S2_cross_writer_agreement"])
    # S3: variance decomposition on seed 12 single-step cells (writer x transformation x kind)
    single = {c: v for c, v in c12.items() if ">" not in c[1]}
    if single:
        W = sorted({c[0] for c in single})
        T = sorted({c[1] for c in single})
        K = sorted({c[2] for c in single})
        if all((w, t, k) in single for w in W for t in T for k in K):
            y = single
            g = sum(y.values()) / len(y)
            mw = {w: sum(y[(w, t, k)] for t in T for k in K) / (len(T) * len(K)) for w in W}
            mt = {t: sum(y[(w, t, k)] for w in W for k in K) / (len(W) * len(K)) for t in T}
            mk = {k: sum(y[(w, t, k)] for w in W for t in T) / (len(W) * len(T)) for k in K}
            mtk = {(t, k): sum(y[(w, t, k)] for w in W) / len(W) for t in T for k in K}
            mwt = {(w, t): sum(y[(w, t, k)] for k in K) / len(K) for w in W for t in T}
            mwk = {(w, k): sum(y[(w, t, k)] for t in T) / len(T) for w in W for k in K}
            ss = {"kind": len(W) * len(T) * sum((mk[k] - g) ** 2 for k in K),
                  "transformation": len(W) * len(K) * sum((mt[t] - g) ** 2 for t in T),
                  "kind_x_transformation": len(W) * sum((mtk[(t, k)] - mt[t] - mk[k] + g) ** 2 for t in T for k in K),
                  "writer": len(T) * len(K) * sum((mw[w] - g) ** 2 for w in W),
                  "writer_x_transformation": len(K) * sum((mwt[(w, t)] - mw[w] - mt[t] + g) ** 2 for w in W for t in T),
                  "writer_x_kind": len(T) * sum((mwk[(w, k)] - mw[w] - mk[k] + g) ** 2 for w in W for k in K)}
            tot = sum((v - g) ** 2 for v in y.values())
            ss["residual_three_way"] = tot - sum(ss.values())
            for k_, v in ss.items():
                m["S3_share_" + k_] = v / tot if tot else None
            m["S3_relationship_share"] = (ss["kind"] + ss["transformation"] + ss["kind_x_transformation"]) / tot
            m["S3_writer_share"] = (ss["writer"] + ss["writer_x_transformation"] + ss["writer_x_kind"]) / tot
            # against what each block would take by chance alone (its share of the degrees of freedom), so that
            # sampling noise, spread over all blocks, cannot favour either side
            nW, nT, nK = len(W), len(T), len(K)
            dft = nW * nT * nK - 1
            rel_df = ((nK - 1) + (nT - 1) + (nK - 1) * (nT - 1)) / dft
            wri_df = ((nW - 1) + (nW - 1) * (nT - 1) + (nW - 1) * (nK - 1)) / dft
            m["S3_relationship_excess"] = m["S3_relationship_share"] - rel_df
            m["S3_writer_excess"] = m["S3_writer_share"] - wri_df
            m["S3_relationship_minus_writer"] = m["S3_relationship_excess"] - m["S3_writer_excess"]
    # S4: frozen profile on seed 14 (never seen)
    if r14 and pred:
        c14 = cells(r14)
        a, b = [], []
        for (w, ch, k), v in c14.items():
            key = "%s|%s|%s" % (w, ch, k)
            if key in pred:
                a.append(pred[key]); b.append(v)
        m["S4_frozen_profile_on_new_cases"] = spearman(a, b)
    # S5: vendor writer against the Anthropic mean, on seed 11 cells
    if vendor:
        cv = cells(vendor)
        mean = {}
        for (w, ch, k), v in c11.items():
            mean.setdefault((ch, k), []).append(v)
        mean = {c: sum(v) / len(v) for c, v in mean.items()}
        a, b = paired({c[1:]: v for c, v in cv.items()}, mean, lambda c: c, lambda c: c)
        m["S5_vendor_agreement"] = spearman(a, b)
    return m


def bootstrap(r11, r12, r14=None, vendor=None, pred=None, draws=2000, seed=1):
    point = measures(r11, r12, r14, vendor, pred)
    rng = random.Random(seed)

    def resample(rows):
        by = {}
        for r in rows:
            by.setdefault(r[3], []).append(r)
        ids = sorted(by)
        return [x for _ in ids for x in by[ids[rng.randrange(len(ids))]]]
    bs = {k: [] for k, v in point.items() if isinstance(v, float)}
    for _ in range(draws):
        mm = measures(resample(r11), resample(r12), resample(r14) if r14 else None,
                      resample(vendor) if vendor else None, pred)
        for k in bs:
            if mm.get(k) is not None:
                bs[k].append(mm[k])
    out = {}
    for k, v in point.items():
        xs = sorted(bs.get(k, []))
        q = lambda p: round(xs[min(len(xs) - 1, int(p * len(xs)))], 3) if xs else None  # noqa: E731
        out[k] = {"estimate": None if v is None else round(v, 3), "ci95": [q(.025), q(.975)], "ci90": [q(.05), q(.95)]}
    return out


def verdicts(r):
    def g(k):
        x = r.get(k)
        return x if x and x["estimate"] is not None and None not in x["ci95"] else None
    v = {}
    s1 = g("S1_reproducibility")
    v["S1_reproducible"] = ("not yet determinable" if s1 is None else
                            "supported" if s1["estimate"] >= REL_OK and s1["ci95"][0] > REL_LB else
                            "not supported" if s1["ci95"][1] < REL_LB else "inconclusive")
    s2, gap = g("S2_cross_writer_agreement"), g("S2_within_minus_cross")
    v["S2_not_the_writers"] = ("not yet determinable" if s2 is None or gap is None else
                               "supported" if s2["ci95"][0] > REL_LB and gap["ci95"][1] < AGREE_GAP else
                               "not supported" if s2["ci95"][1] < REL_LB or gap["ci95"][0] > AGREE_GAP else "inconclusive")
    s3 = g("S3_relationship_minus_writer")
    v["S3_structured_by_relationship"] = ("not yet determinable" if s3 is None else
                                          "supported" if s3["ci95"][0] > 0 else
                                          "not supported" if s3["ci95"][1] < 0 else "inconclusive")
    s4 = g("S4_frozen_profile_on_new_cases")
    v["S4_predictive_on_new_cases"] = ("not yet determinable" if s4 is None else
                                       "supported" if s4["ci95"][0] > 0 else
                                       "not supported" if s4["ci95"][1] < REL_LB else "inconclusive")
    s5 = g("S5_vendor_agreement")
    v["S5_across_vendors"] = ("not yet determinable" if s5 is None else
                              "supported" if s5["ci95"][0] > REL_LB else
                              "not supported" if s5["ci95"][1] < REL_LB else "inconclusive")
    core = [v["S1_reproducible"], v["S2_not_the_writers"], v["S3_structured_by_relationship"]]
    v["stable_property_of_the_relationship"] = ("supported" if all(x == "supported" for x in core) and
                                                v["S4_predictive_on_new_cases"] == "supported" else
                                                "not supported" if "not supported" in core else "incomplete")
    return v


def score(p11, p12, p14=(), pvendor=None, pred_path="results/chains/predictions_attenuated.json", draws=2000):
    r11 = [x for p in p11 for x in twin_rows_chains(json.load(open(p)))]
    r12 = [x for p in p12 for x in twin_rows_chains(json.load(open(p)))]
    r14 = [x for p in p14 for x in twin_rows_intervene(json.load(open(p)))]
    vendor = twin_rows_chains(json.load(open(pvendor))) if pvendor else None
    pred = json.load(open(pred_path))["cells"]
    r = bootstrap(r11, r12, r14 or None, vendor, pred, draws)
    return {"schema": SCHEMA, "version": VERSION, "measures": r, "verdicts": verdicts(r)}


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    if not argv or argv[0] in ("-h", "--help"):
        print(__doc__)
        return 0

    def multi(flag):
        if flag not in argv:
            return []
        xs = argv[argv.index(flag) + 1:]
        return xs[: next((i for i, a in enumerate(xs) if a.startswith("--")), len(xs))]
    if argv[0] == "score":
        v = multi("--vendor")
        print(json.dumps(score(multi("--seed11"), multi("--seed12"), multi("--seed14"), v[0] if v else None), indent=1))
    else:
        print(__doc__)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
