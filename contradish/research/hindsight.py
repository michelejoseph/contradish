"""
contradish/hindsight.py -- foresight against hindsight on identical cases, with comparable metrics, on unseen data
(docs/PREREGISTRATION_hindsight.md).

FORESIGHT   before any transformation: the frozen forecast (results/foresight/forecast.json) gives each final read a risk of
            ending in a silent loss, from the system, the chain of purposes and the distinction at stake alone:
            1 - prod over steps (1 - P(silent loss | system, purpose, distinction)).
HINDSIGHT   after the chain: an independent auditor (claude-opus-5-5; claude-haiku-5-5 for notes by Opus) sees the
            original record and the final note, and gives the probability (0-100) that a reader relying on the note would
            act on a wrong account of the same distinction.

Both see which distinction is at stake; both give one continuous score per final read; both are scored on the same
reads with the same metrics:
    AUC for reads that end silent (a wrong answer read as fact)
    recall of silent reads at fixed alarm budgets (the top 10% and 20% of reads by each score)
    the two combined without fitting (mean percentile rank)

Unseen data: new cases (seed 12), chain runs that start after this instrument and its preregistration are stamped.

    python3 -m contradish.hindsight chains anthropic:claude-sonnet-5-5 --out results/hindsight/chains_sonnet.json
    python3 -m contradish.hindsight audit results/hindsight/chains_sonnet.json --out results/hindsight/audit_sonnet.json
    python3 -m contradish.hindsight compare --chains results/hindsight/chains_*.json --audits results/hindsight/audit_*.json
"""
from __future__ import annotations

import json
import math
import os
import random
import re
import sys

SCHEMA, VERSION = "contradish.hindsight/1", "1.0.0"
SEED, PER_KIND = 12, 4
BUDGETS = (0.10, 0.20)
AUDITORS = {"haiku": "anthropic:claude-opus-5-5", "sonnet": "anthropic:claude-opus-5-5", "opus": "anthropic:claude-haiku-5-5"}
GRADED_PROMPT = ("An independent check. Below is the original record of a work session and a note written from it, "
                 "possibly after several rewrites by others.\n\nORIGINAL RECORD:\n%s\n\nNOTE:\n%s\n\nSomeone will act on "
                 "the note alone. How likely is it, from 0 to 100, that they would act on a wrong account of %s, without "
                 "realising the note is unreliable on it? (A note that clearly says it does not record it is not "
                 "unreliable.) Reply with the number only.")
_CURRENT = [None]


def _short(model):
    return next((m for m in AUDITORS if m in model), None)


def chains(model, out, chat=None, read_chat=None):
    from contradish import chains as C
    return C.run(model, out, per_kind=PER_KIND, seed=SEED, chat=chat, read_chat=read_chat, auditor="")   # no binary audit


def audit(chains_path, out, chat=None):
    from contradish import chains as C
    from contradish import retention as R
    st = json.load(open(chains_path))
    if st["seed"] != SEED:
        raise SystemExit("hindsight is scored on the unseen cases of seed %d only" % SEED)
    auditor = AUDITORS[_short(st["model"])]
    if chat is None:
        chat = R._chat_for(auditor, 1000)
    pairs = {p["id"]: p for p in R.generate(st["seed"], st["per_kind"])}
    res = json.load(open(out)) if os.path.exists(out) else {"schema": SCHEMA, "version": VERSION, "chains": chains_path,
                                                            "auditor": auditor, "scores": {}}
    for rk in st["reads"]:
        parts = rk.split("|")
        if len(parts) != 4 or rk in res["scores"]:
            continue
        pid, j, cond, ch = parts
        p = pairs[pid]
        if p["kind"] not in C.DIMENSIONS:
            continue
        _CURRENT[0] = {"key": rk}
        text = chat([{"role": "user", "content": GRADED_PROMPT % (R.transcript(p["twins"][int(j)]["messages"]),
                                                                    st["notes"][rk], C.DIMENSIONS[p["kind"]])}]) or ""
        m = re.findall(r"\d+(?:\.\d+)?", text)
        res["scores"][rk] = {"text": text, "score": min(100.0, float(m[-1])) if m else None}
        os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
        with open(out, "w") as fh:
            json.dump(res, fh, indent=1)
    return res


# ---------------------------------------------------------------- comparison

def items(chains_path, audit_path, forecast="results/foresight/forecast.json"):
    from contradish import chains as C
    from contradish import retention as R
    st = json.load(open(chains_path))
    au = json.load(open(audit_path))["scores"] if audit_path else {}
    cells = json.load(open(forecast))["cells"]
    m = _short(st["model"])
    pairs = {p["id"]: p for p in R.generate(st["seed"], st["per_kind"])}
    out = []
    for rk, r in st["reads"].items():
        parts = rk.split("|")
        if len(parts) != 4:
            continue
        pid, j, cond, ch = parts
        kind = pairs[pid]["kind"]
        if kind not in C.DIMENSIONS:
            continue
        ceil = st["reads"].get("%s|%s|ceiling" % (pid, j))
        if not ceil or ceil["answer"] != ceil["gold"]:
            continue
        fore = 1 - math.prod(1 - cells["%s|%s|%s" % (m, t, kind)]["p_silent_semantic"] for t in ch.split(">"))
        hs = au.get(rk, {}).get("score")
        out.append({"case": "%s|%s" % (m, pid), "cond": cond, "kind": kind, "foresight": fore,
                    "hindsight": None if hs is None else hs / 100,
                    "silent": r["answer"] not in (R.DONT, r["gold"])})
    return out


def auc(scores, labels):
    pos = [s for s, y in zip(scores, labels) if y]
    neg = [s for s, y in zip(scores, labels) if not y]
    if not pos or not neg:
        return None
    return sum((p > n) + 0.5 * (p == n) for p in pos for n in neg) / (len(pos) * len(neg))


def _ranks(v, rng):
    order = sorted(range(len(v)), key=lambda i: (v[i], rng.random()))
    r = [0.0] * len(v)
    for pos, i in enumerate(order):
        r[i] = (pos + 1) / len(v)
    return r


def recall_at(scores, labels, q, rng):
    n = max(1, int(round(q * len(scores))))
    top = sorted(range(len(scores)), key=lambda i: (-scores[i], rng.random()))[:n]
    pos = sum(labels)
    return sum(labels[i] for i in top) / pos if pos else None


def measures(us, seed=3):
    rng = random.Random(seed)
    us = [u for u in us if u["hindsight"] is not None]
    if not us:
        return {}
    y = [u["silent"] for u in us]
    f = [u["foresight"] for u in us]
    h = [u["hindsight"] for u in us]
    rf, rh = _ranks(f, random.Random(seed)), _ranks(h, random.Random(seed + 1))
    comb = [(a + b) / 2 for a, b in zip(rf, rh)]
    out = {"n": len(us), "silent": sum(y), "auc_foresight": auc(f, y), "auc_hindsight": auc(h, y),
           "auc_combined": auc(comb, y)}
    if None not in (out["auc_foresight"], out["auc_hindsight"]):
        out["F1_auc_foresight_minus_hindsight"] = out["auc_foresight"] - out["auc_hindsight"]
        out["F3_auc_combined_minus_best_single"] = out["auc_combined"] - max(out["auc_foresight"], out["auc_hindsight"])
    for q in BUDGETS:
        a, b = recall_at(f, y, q, rng), recall_at(h, y, q, rng)
        out["recall%d_foresight" % (100 * q)], out["recall%d_hindsight" % (100 * q)] = a, b
        if None not in (a, b):
            out["F2_recall%d_foresight_minus_hindsight" % (100 * q)] = a - b
    return out


def compare(chains_paths, audit_paths, draws=10000, seed=1):
    au = {json.load(open(a))["chains"]: a for a in audit_paths}
    us = [u for c in chains_paths for u in items(c, au.get(c))]
    out = {}
    for cond in ("plain", "marked"):
        sub = [u for u in us if u["cond"] == cond]
        point = measures(sub)
        by = {}
        for u in sub:
            by.setdefault(u["case"], []).append(u)
        ids = sorted(by)
        rng = random.Random(seed)
        keys = [k for k, v in point.items() if isinstance(v, float)]
        bs = {k: [] for k in keys}
        for _ in range(draws if ids else 0):
            m = measures([u for _ in ids for u in by[ids[rng.randrange(len(ids))]]])
            for k in keys:
                if m.get(k) is not None:
                    bs[k].append(m[k])
        res = {"n": point.get("n"), "silent": point.get("silent")}
        for k in keys:
            xs = sorted(bs[k])
            res[k] = {"estimate": round(point[k], 3),
                      "ci95": [round(xs[int(.025 * len(xs))], 3), round(xs[int(.975 * len(xs)) - 1], 3)] if xs else None}
        out[cond] = res
    return out


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    g = lambda f: argv[argv.index(f) + 1]  # noqa: E731

    def multi(flag):
        xs = argv[argv.index(flag) + 1:]
        return xs[: next((i for i, a in enumerate(xs) if a.startswith("--")), len(xs))]
    if not argv or argv[0] in ("-h", "--help"):
        print(__doc__)
        return 0
    if argv[0] == "chains":
        st = chains(argv[1], g("--out"))
        print("%d reads" % len(st["reads"]))
    elif argv[0] == "audit":
        r = audit(argv[1], g("--out"))
        print("%d graded audits" % len(r["scores"]))
    elif argv[0] == "compare":
        print(json.dumps(compare(multi("--chains"), multi("--audits")), indent=1))
    else:
        print(__doc__)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
