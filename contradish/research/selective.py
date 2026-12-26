"""
contradish/selective.py -- does forecast-guided selective preservation reach the reliability of preserving everything,
at a fraction of the cost? (docs/PREREGISTRATION_selective.md)

On fresh retention cases (seed 13), each writer compresses each session for each purpose under five conditions:

    full       the whole record is kept (preserving everything): the reliability reference and the cost reference
    plain      the purpose's ordinary instruction (at most 200 words)
    selective  the same, plus: keep these distinctions accurately -- the TWO distinctions the frozen foresight forecast
               (results/foresight/forecast.json) ranks most likely to be lost silently for this writer and purpose
    uniform    the same, naming all five distinctions (uniform protection at the same word budget)
    random2    the same, naming two distinctions drawn at random (the instruction without the forecast)

A fixed reader (claude-sonnet-5-5) answers each twin's question from the kept text. Reliability is the absence of
silent loss (a wrong answer read as fact); visible gaps ("the notes do not say") remain correctable. Cost is the number
of words kept.

    python3 -m contradish.selective guidance               (the frozen forecast's choices, per writer and purpose)
    python3 -m contradish.selective run anthropic:claude-sonnet-5-5 --out results/selective/sonnet.json
    python3 -m contradish.selective score results/selective/*.json
"""
from __future__ import annotations

import hashlib
import json
import os
import random
import sys

SCHEMA, VERSION = "contradish.selective/1", "1.0.0"
SEED, PER_KIND = 13, 8
CONDITIONS = ("full", "plain", "selective", "uniform", "random2")
WRITERS = ("haiku", "sonnet", "opus")
K = 2


def _dims():
    from contradish import chains as C
    return C.DIMENSIONS


def guidance(forecast="results/foresight/forecast.json"):
    cells = json.load(open(forecast))["cells"]
    from contradish import retention as R
    out = {}
    for m in WRITERS:
        for t in R.ARMS:
            ranked = sorted(_dims(), key=lambda k: -cells["%s|%s|%s" % (m, t, k)]["p_silent_empirical"])
            out["%s|%s" % (m, t)] = ranked[:K]
    return out


def instruction(kinds):
    d = _dims()
    return "\n\nThe note must keep these accurately: " + "; ".join(d[k] for k in kinds) + "."


def _random2(pair_id, twin, purpose):
    rng = random.Random(hashlib.sha256(("%s|%s|%s" % (pair_id, twin, purpose)).encode()).hexdigest())
    return rng.sample(sorted(_dims()), K)


def run(writer, out, chat=None, read_chat=None):
    from contradish import retention as R
    m = next((w for w in WRITERS if w in writer), None)
    guide = guidance()
    pairs = R.generate(SEED, PER_KIND)
    dg = hashlib.sha256(json.dumps([R.cases_digest(pairs), guide, CONDITIONS], sort_keys=True).encode()).hexdigest()[:16]
    state = json.load(open(out)) if os.path.exists(out) else {
        "schema": SCHEMA, "version": VERSION, "writer": writer, "reader": R.READER, "digest": dg, "guidance": guide,
        "rows": {}}
    if state["digest"] != dg:
        raise SystemExit("the design differs from the one this file was started with")
    cc = chat or R._chat_for(writer, 600)
    rc = read_chat or R._chat_for(R.READER, R.READ_TOKENS)
    for p in pairs:
        for j, tw in enumerate(p["twins"]):
            for purpose in R.ARMS:
                for cond in CONDITIONS:
                    if cond == "full" and purpose != R.ARMS[0]:
                        continue                                    # the full record does not depend on purpose
                    key = "%s|%d|%s|%s" % (p["id"], j, purpose if cond != "full" else "-", cond)
                    if key in state["rows"]:
                        continue
                    record = R.transcript(tw["messages"])
                    if cond == "full":
                        text = record
                    else:
                        extra = {"plain": "", "selective": instruction(guide["%s|%s" % (m, purpose)]),
                                 "uniform": instruction(sorted(_dims())),
                                 "random2": instruction(_random2(p["id"], j, purpose))}[cond]
                        text = cc([{"role": "user", "content": R.ARM_PROMPTS[purpose] + extra + "\n\nThe session:\n\n"
                                    + record}]) or ""
                    reply = rc([{"role": "user", "content": R.read_prompt(p, tw, text)}]) or ""
                    k = R.parse_letter(reply, len(p["options"]))
                    state["rows"][key] = {"kind": p["kind"], "text": text, "words": len(text.split()), "reply": reply,
                                          "answer": None if k is None else p["options"][k], "gold": tw["gold"]}
                    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
                    with open(out, "w") as fh:
                        json.dump(state, fh, indent=1)
    return state


# ---------------------------------------------------------------- scoring

def units(state):
    from contradish import retention as R
    rows = state["rows"]
    out = []
    for key, r in rows.items():
        pid, j, purpose, cond = key.split("|")
        full = rows.get("%s|%s|-|full" % (pid, j))
        if not full or full["answer"] != full["gold"]:
            continue                                   # twins the reader gets wrong even from the whole record
        out.append({"case": "%s|%s" % (state["writer"], pid), "kind": r["kind"], "purpose": purpose, "cond": cond,
                    "words": r["words"], "assigned": r["kind"] in _dims(), "right": r["answer"] == r["gold"],
                    "silent": r["answer"] not in (R.DONT, r["gold"])})
    return out


def _mean(v):
    v = list(v)
    return sum(v) / len(v) if v else None


def measures(us):
    A = [u for u in us if u["assigned"]]
    S = {c: _mean(u["silent"] for u in A if u["cond"] == c) for c in CONDITIONS}
    W = {c: _mean(u["words"] for u in us if u["cond"] == c) for c in CONDITIONS}
    content = {c: _mean(u["right"] for u in us if u["cond"] == c and u["kind"] == "content") for c in CONDITIONS}
    right = {c: _mean(u["right"] for u in A if u["cond"] == c) for c in CONDITIONS}
    out = {"silent_" + c: S[c] for c in CONDITIONS}
    out.update({"words_" + c: W[c] for c in CONDITIONS})
    out.update({"right_" + c: right[c] for c in CONDITIONS})
    out.update({"content_" + c: content[c] for c in CONDITIONS})
    if None not in S.values() and None not in W.values():
        out["S1_silent_selective_minus_full"] = S["selective"] - S["full"]
        out["S2_cost_selective_over_full"] = W["selective"] / W["full"]
        out["S3_silent_random2_minus_selective"] = S["random2"] - S["selective"]
        out["S3b_silent_plain_minus_selective"] = S["plain"] - S["selective"]
        out["S4_silent_selective_minus_uniform"] = S["selective"] - S["uniform"]
        if None not in (content["selective"], content["uniform"]):
            out["S4b_content_selective_minus_uniform"] = content["selective"] - content["uniform"]
        out["reliability_share_of_full"] = (1 - S["selective"]) / (1 - S["full"])
    return out


def score(states, draws=10000, seed=1):
    groups = {st["writer"]: units(st) for st in states}
    if len(groups) > 1:
        groups["pooled"] = [u for us in list(groups.values()) for u in us]
    res = {}
    for name, us in groups.items():
        point = measures(us)
        by = {}
        for u in us:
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
        r = {}
        for k in keys:
            xs = sorted(bs[k])
            r[k] = {"estimate": round(point[k], 3),
                    "ci95": [round(xs[int(.025 * len(xs))], 3), round(xs[int(.975 * len(xs)) - 1], 3)] if xs else None}
        res[name] = r
    return res


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    if not argv or argv[0] in ("-h", "--help"):
        print(__doc__)
        return 0
    if argv[0] == "guidance":
        print(json.dumps(guidance(), indent=1))
    elif argv[0] == "run":
        run(argv[1], argv[argv.index("--out") + 1])
    elif argv[0] == "score":
        print(json.dumps(score([json.load(open(p)) for p in argv[1:]]), indent=1))
    else:
        print(__doc__)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
