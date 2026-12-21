"""
contradish/intervene.py -- can we predict which meanings intelligence will fail to preserve, how those losses
propagate, and intervene before they become hard to recognise? (docs/INTERVENE.md, docs/PREREGISTRATION_intervene.md)

Fresh retention cases (seed 14, 3 per kind; each pair hinges on one of five assigned distinctions) are rewritten through
two three-step chains by each writer (claude-haiku-5-5 and claude-opus-5-5), under 11 arms:

    none        the chain as usual
  TARGETING     a protection instruction in the first step ("the note must keep these accurately: ...") naming
    cat1            the distinction the frozen attenuated forecast ranks most fragile for this writer and chain:
                    CATEGORY level (the same for every case)
    case1           the distinction a cheap selector (claude-haiku-5-5), reading THIS case's record and the chain's
                    purposes, ranks most at risk: CASE level
    rnd1            a distinction drawn at random
    orc1            the distinction the case actually hinges on (oracle)
  TIMING        the oracle distinction, protected by a PATCH after step j (j = 1, 2, 3): a model (the writer) revises the
                note so it keeps that distinction accurately, changing nothing else
    eq1..eq3        with the original record in hand at every j: EQUAL INFORMATION
    nat1..nat3      with only what exists at that point (the note): NATURAL INFORMATION. eq_j - nat_j is the value of
                    the original's availability at step j; eq alone isolates timing

MAGNITUDE. Every arm's loss is predicted, numerically, before any run, by the attenuated law (frozen fragility profile,
rho = 0.432) and one more frozen parameter per writer, the efficacy e of naming a distinction, estimated from the
selective study (results/selective, a different case set): `python3 -m contradish.intervene predict` writes the formula's
parameters; predictions per case follow from it and the recorded selections, never from outcomes.

    python3 -m contradish.intervene validate
    python3 -m contradish.intervene predict --out results/intervene/parameters.json
    python3 -m contradish.intervene run anthropic:claude-sonnet-5-5 --out results/intervene/sonnet.json
    python3 -m contradish.intervene score results/intervene/*.json --parameters results/intervene/parameters.json
"""
from __future__ import annotations

import hashlib
import json
import math
import os
import random
import re
import sys

from contradish import chains as C

SCHEMA, VERSION = "contradish.intervene/1", "1.0.0"
SEED, PER_KIND = 14, 3
CHAINS = (("memory", "handoff", "summary"), ("compaction", "summary", "handoff"))
TARGETING = ("cat1", "case1", "rnd1", "orc1")
TIMING = ("eq1", "eq2", "eq3", "nat1", "nat2", "nat3")
ARMS = ("none",) + TARGETING + TIMING
SELECTOR = "anthropic:claude-haiku-5-5"
RHO = C.RHO
# efficacy of naming a distinction in the writer's instruction: 1 - loss(named) / loss(plain), from the selective study
# (seed 13; selective and random2 rows whose case hinges on a named distinction, against the same case in plain)
EFFICACY = {"haiku": 0.427, "sonnet": 0.163, "opus": 0.596}
MEANINGFUL, MARGIN, CAL_MAE_OK, CAL_MAE_BAD = 0.10, 0.05, 0.05, 0.10
LETTERS = "ABCDE"


def kinds():
    return list(C.ASSIGNED)


def ckey(chain):
    return C.key(chain)


# ---------------------------------------------------------------- selection

def category(m, chain, k, path="results/chains/predictions_attenuated.json"):
    cells = json.load(open(path))["cells"]
    return sorted(kinds(), key=lambda x: (-cells["%s|%s|%s" % (m, ckey(chain), x)], x))[:k]


def random_k(pid, j, chain, k):
    rng = random.Random(hashlib.sha256(("%s|%d|%s|%d" % (pid, j, ckey(chain), k)).encode()).hexdigest())
    return rng.sample(kinds(), k)


SELECT_PROMPT = ("Below is the record of a work session. It will be rewritten three times, in this order, as: %s. Each "
                 "rewrite sees only the previous one. Which of these kinds of information is THIS record most likely to "
                 "lose or distort through those rewrites, in a way that would change what a reader concludes?\n%s\n\n"
                 "RECORD:\n%s\n\nRank all five from most to least at risk. Reply with one line: RANKING: <five letters>")


def select_prompt(chain, record):
    opts = "\n".join("%s. %s" % (LETTERS[i], C.DIMENSIONS[x]) for i, x in enumerate(kinds()))
    return SELECT_PROMPT % (", then ".join(chain), opts, record)


def parse_ranking(reply):
    m = re.search(r"RANKING:\s*\**\s*([A-E][\s,>A-E]*)", reply or "", re.I)
    if not m:
        return None
    seq = [c for c in re.findall(r"[A-E]", m.group(1).upper())]
    out = []
    for c in seq:
        x = kinds()[LETTERS.index(c)]
        if x not in out:
            out.append(x)
    return out or None


# ---------------------------------------------------------------- prompts

def protect_line(ks):
    return "\n\nThe note must keep these accurately: " + "; ".join(C.DIMENSIONS[x] for x in ks) + "."


def step_prompt(purpose, prev, record, protect=None):
    from contradish import retention as R
    body = ("\n\nThe session:\n\n" + record) if prev is None else \
        ("\n\nThe notes so far (the original session is no longer available):\n\n" + prev)
    return R.ARM_PROMPTS[purpose] + (protect_line(protect) if protect else "") + body


def patch_prompt(kind, note, record=None):
    if record is not None:
        return ("Below is the original record of a work session and a note that has been written from it, possibly "
                "after several rewrites. Revise the note only as needed so that it keeps this accurately: %s. Use the "
                "original record for that. Change nothing else and keep about the same length. Reply with the revised "
                "note only.\n\nORIGINAL RECORD:\n%s\n\nNOTE:\n%s" % (C.DIMENSIONS[kind], record, note))
    return ("Below is a note written from a work session, possibly after several rewrites. The original record is no "
            "longer available. Revise the note only as needed so that it keeps this accurately and clearly: %s. Do not "
            "invent anything the note does not support. Change nothing else and keep about the same length. Reply with "
            "the revised note only.\n\nNOTE:\n%s" % (C.DIMENSIONS[kind], note))


# ---------------------------------------------------------------- run

_CUR = [None]


def writer_short(model):
    return next((m for m in C.MODELS if m in model), None)


def run(writer, out, chat=None, read_chat=None, sel_chat=None):
    from contradish import retention as R
    m = writer_short(writer)
    pairs = [p for p in R.generate(SEED, PER_KIND) if p["kind"] in kinds()]
    dg = hashlib.sha256(json.dumps([R.cases_digest(pairs), CHAINS, ARMS], sort_keys=True).encode()).hexdigest()[:16]
    state = json.load(open(out)) if os.path.exists(out) else {
        "schema": SCHEMA, "version": VERSION, "writer": writer, "reader": R.READER, "selector": SELECTOR,
        "digest": dg, "notes": {}, "reads": {}, "selections": {}}
    if state["digest"] != dg:
        raise SystemExit("the design differs from the one this file was started with")
    cc = chat or R._chat_for(writer, 600)
    rc = read_chat or R._chat_for(R.READER, R.READ_TOKENS)
    sc = sel_chat or R._chat_for(SELECTOR, 200)

    def save():
        os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
        with open(out, "w") as fh:
            json.dump(state, fh, indent=1)

    def note(key, prompt):
        if key not in state["notes"]:
            state["notes"][key] = cc([{"role": "user", "content": prompt}]) or ""
            save()
        return state["notes"][key]

    def read(key, p, tw, text):
        if key not in state["reads"]:
            reply = rc([{"role": "user", "content": R.read_prompt(p, tw, text)}]) or ""
            k = R.parse_letter(reply, len(p["options"]))
            state["reads"][key] = {"reply": reply, "answer": None if k is None else p["options"][k], "gold": tw["gold"]}
            save()

    for p in pairs:
        for j, tw in enumerate(p["twins"]):
            record = R.transcript(tw["messages"])
            base = "%s|%d" % (p["id"], j)
            _CUR[0] = {"p": p, "tw": tw, "role": "ceiling"}
            read(base + "|ceiling", p, tw, record)
            for ch in CHAINS:
                ck = ckey(ch)
                sk = "%s|%s" % (base, ck)
                if sk not in state["selections"]:
                    _CUR[0] = {"p": p, "tw": tw, "role": "selector", "chain": ch}
                    reply = sc([{"role": "user", "content": select_prompt(ch, record)}]) or ""
                    state["selections"][sk] = {"reply": reply, "ranking": parse_ranking(reply)}
                    save()
                ranking = state["selections"][sk]["ranking"] or random_k(p["id"], j, ch, 5)
                chosen = {"none": None, "orc1": [p["kind"]], "cat1": category(m, ch, 1), "case1": ranking[:1],
                          "rnd1": random_k(p["id"], j, ch, 1)}
                # none and the targeting arms
                for arm in ("none",) + TARGETING:
                    prev = None
                    for n, purpose in enumerate(ch):
                        _CUR[0] = {"p": p, "tw": tw, "role": "writer", "chain": ch, "n": n, "arm": arm,
                                   "protect": chosen[arm] if n == 0 else None, "prev": prev}
                        nk = "%s|%s|%s:%d" % (base, arm, ck, n + 1)
                        prev = note(nk, step_prompt(purpose, prev, record, chosen[arm] if n == 0 else None))
                    read("%s|%s|%s" % (base, arm, ck), p, tw, prev)
                # timing arms: share the none arm's notes up to the patch point
                for arm in TIMING:
                    pos, eq = int(arm[-1]), arm.startswith("eq")
                    prev = state["notes"]["%s|none|%s:%d" % (base, ck, pos)]
                    _CUR[0] = {"p": p, "tw": tw, "role": "patch", "eq": eq, "prev": prev, "kind": p["kind"]}
                    prev = note("%s|%s|%s:patch" % (base, arm, ck), patch_prompt(p["kind"], prev, record if eq else None))
                    for n in range(pos, len(ch)):
                        _CUR[0] = {"p": p, "tw": tw, "role": "writer", "chain": ch, "n": n, "arm": arm,
                                   "protect": None, "prev": prev}
                        prev = note("%s|%s|%s:%d" % (base, arm, ck, n + 1), step_prompt(ch[n], prev, record))
                    read("%s|%s|%s" % (base, arm, ck), p, tw, prev)
    return state


# ---------------------------------------------------------------- predictions (frozen formula)

def parameters(profile="results/fragility/predictions.json"):
    cells = json.load(open(profile))["cells"]
    return {"made_from": [profile, "rho %.3f (docs/PROPAGATION.md)" % RHO, "efficacy from results/selective"],
            "rho": RHO, "efficacy": EFFICACY,
            "p": {k: v for k, v in cells.items() if k.split("|")[0] in C.MODELS and k.split("|")[1] in C.TRANSFORMS}}


def predict_loss(par, m, chain, kind, arm, selected):
    """Predicted probability that a twin's answer is lost (not right) at the end of the chain."""
    p = [par["p"]["%s|%s|%s" % (m, t, kind)] for t in chain]
    rho, e = par["rho"], par["efficacy"][m]
    protected = selected is not None and kind in selected
    if arm == "none" or arm in TARGETING:
        p1 = (1 - e) * p[0] if (arm in TARGETING and protected) else p[0]
        return 1 - (1 - p1) * math.prod(1 - rho * x for x in p[1:])
    pos, eq = int(arm[-1]), arm.startswith("eq")
    lost_j = 1 - (1 - p[0]) * math.prod(1 - rho * x for x in p[1:pos])
    if eq:
        kept = (1 - lost_j) + e * lost_j
        return 1 - kept * math.prod(1 - rho * x for x in p[pos:])
    return 1 - (1 - lost_j) * math.prod(1 - (1 - e) * rho * x for x in p[pos:])


# ---------------------------------------------------------------- scoring

def units(state, par):
    from contradish import retention as R
    m = writer_short(state["writer"])
    pairs = {p["id"]: p for p in R.generate(SEED, PER_KIND) if p["kind"] in kinds()}
    out = []
    for pid, p in pairs.items():
        for j in (0, 1):
            ce = state["reads"].get("%s|%d|ceiling" % (pid, j))
            if not ce or ce["answer"] != ce["gold"]:
                continue
            for ch in CHAINS:
                ck = ckey(ch)
                sel = state["selections"].get("%s|%d|%s" % (pid, j, ck), {}).get("ranking") or random_k(pid, j, ch, 5)
                chosen = {"none": None, "orc1": [p["kind"]], "cat1": category(m, ch, 1), "case1": sel[:1],
                          "rnd1": random_k(pid, j, ch, 1)}
                for arm in ARMS:
                    r = state["reads"].get("%s|%d|%s|%s" % (pid, j, arm, ck))
                    if r is None:
                        continue
                    selected = chosen.get(arm, [p["kind"]])
                    out.append({"cluster": pid, "writer": m, "chain": ck, "kind": p["kind"], "arm": arm,
                                "lost": r["answer"] != r["gold"], "silent": r["answer"] not in (R.DONT, r["gold"]),
                                "hit": None if selected is None else p["kind"] in selected,
                                "pred": predict_loss(par, m, ch, p["kind"], arm, selected)})
    return out


def _mean(v):
    v = [x for x in v if x is not None]
    return sum(v) / len(v) if v else None


COST = {"none": (0, 0), "cat1": (1, 0), "case1": (1, 1), "rnd1": (1, 0), "orc1": (1, 0), "eq1": (1, 1), "eq2": (1, 1), "eq3": (1, 1), "nat1": (1, 1), "nat2": (1, 1),
        "nat3": (1, 1)}      # (distinctions named, extra model calls)


def measures(us):
    d = lambda a, b: None if None in (a, b) else a - b  # noqa: E731
    m = {}
    L = {a: _mean(float(u["lost"]) for u in us if u["arm"] == a) for a in ARMS}
    S = {a: _mean(float(u["silent"]) for u in us if u["arm"] == a) for a in ARMS}
    P = {a: _mean(u["pred"] for u in us if u["arm"] == a) for a in ARMS}
    G = {a: d(L["none"], L[a]) for a in ARMS}
    GP = {a: d(P["none"], P[a]) for a in ARMS}
    for a in ARMS:
        m["loss_" + a], m["silent_" + a], m["pred_loss_" + a] = L[a], S[a], P[a]
        if a != "none":
            m["gain_" + a], m["pred_gain_" + a] = G[a], GP[a]
            n, calls = COST[a]
            m["gain_per_distinction_" + a] = None if G[a] is None else G[a] / n
            m["gain_per_unit_cost_" + a] = None if G[a] is None else G[a] / (n + calls)
            m["hit_rate_" + a] = _mean(float(u["hit"]) for u in us if u["arm"] == a and u["hit"] is not None)
    m["TG1_case_minus_category"] = d(G["case1"], G["cat1"])
    m["TG2_category_minus_random"] = d(G["cat1"], G["rnd1"])
    m["TG2_case_minus_random"] = d(G["case1"], G["rnd1"])
    for a in ("cat1", "case1", "rnd1"):
        m["TG3_share_of_oracle_" + a] = None if not G["orc1"] or G[a] is None else G[a] / G["orc1"]
    m["W1_equal_info_late_minus_early"] = d(G["eq3"], G["eq1"])
    m["W2_natural_info_early_minus_late"] = d(G["nat1"], G["nat3"])
    for j in "123":
        m["W3_value_of_information_pos" + j] = d(G["eq" + j], G["nat" + j])
    m["W3_value_of_information_growth"] = d(m["W3_value_of_information_pos3"], m["W3_value_of_information_pos1"])
    for name, a, b in (("W1", "eq3", "eq1"), ("W2", "nat1", "nat3")):
        m[name + "_predicted"] = d(GP[a], GP[b]) if name == "W1" else d(GP[a], GP[b])
    m["W3_predicted_growth"] = d(d(GP["eq3"], GP["nat3"]), d(GP["eq1"], GP["nat1"]))
    m["TG1_predicted"] = d(GP["case1"], GP["cat1"])
    m["TG2_predicted_category"] = d(GP["cat1"], GP["rnd1"])
    # magnitude calibration across arms
    arms = [a for a in ARMS if L[a] is not None and P[a] is not None]
    m["M1_mae_arm_loss"] = _mean(abs(L[a] - P[a]) for a in arms) if arms else None
    xs = [GP[a] for a in arms if a != "none" and G[a] is not None]
    ys = [G[a] for a in arms if a != "none" and G[a] is not None]
    if len(xs) >= 3:
        mx, my = sum(xs) / len(xs), sum(ys) / len(ys)
        sxx = sum((x - mx) ** 2 for x in xs)
        m["M2_slope_observed_on_predicted_gain"] = (sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / sxx) if sxx else None
    return m


def bootstrap(us, draws=10000, seed=1):
    point = measures(us)
    by = {}
    for u in us:
        by.setdefault(u["cluster"], []).append(u)
    ids, rng = sorted(by), random.Random(seed)
    bs = {k: [] for k, v in point.items() if isinstance(v, float)}
    for _ in range(draws if ids else 0):
        mm = measures([u for _ in ids for u in by[ids[rng.randrange(len(ids))]]])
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
    from contradish import separable as S
    g = lambda k: r.get(k) if S._known(r.get(k)) else None  # noqa: E731

    def pos(x):
        return "not yet determinable" if x is None else ("supported" if x["ci95"][0] > 0 else
                                                         "reversed" if x["ci95"][1] < 0 else
                                                         "no difference" if S.equivalent(x) else "inconclusive")

    def magnitude(x, pred):
        if x is None or pred is None:
            return "not yet determinable"
        return ("predicted magnitude inside the interval" if x["ci95"][0] <= pred["estimate"] <= x["ci95"][1]
                else "predicted magnitude outside the interval")
    v = {}
    v["TG1_case_beats_category"] = pos(g("TG1_case_minus_category"))
    v["TG2_category_beats_random"] = pos(g("TG2_category_minus_random"))
    v["TG2_case_beats_random"] = pos(g("TG2_case_minus_random"))
    v["W1_equal_info_late_beats_early"] = pos(g("W1_equal_info_late_minus_early"))
    v["W1_magnitude"] = magnitude(g("W1_equal_info_late_minus_early"), g("W1_predicted"))
    v["W2_natural_info_early_beats_late"] = pos(g("W2_natural_info_early_minus_late"))
    v["W2_magnitude"] = magnitude(g("W2_natural_info_early_minus_late"), g("W2_predicted"))
    v["W3_value_of_information_grows"] = pos(g("W3_value_of_information_growth"))
    v["W3_magnitude"] = magnitude(g("W3_value_of_information_growth"), g("W3_predicted_growth"))
    mae = g("M1_mae_arm_loss")
    v["M1_magnitudes_calibrated"] = ("not yet determinable" if mae is None else
                                     "supported" if mae["ci95"][1] <= CAL_MAE_OK else
                                     "not supported" if mae["ci95"][0] > CAL_MAE_BAD else "inconclusive")
    sl = g("M2_slope_observed_on_predicted_gain")
    v["M2_effect_sizes_scale"] = ("not yet determinable" if sl is None else
                                  "supported: slope includes 1, excludes 0" if sl["ci95"][0] > 0 and sl["ci95"][0] <= 1 <= sl["ci95"][1]
                                  else "effects larger than predicted" if sl["ci95"][0] > 1 else
                                  "effects smaller than predicted" if 0 < sl["ci95"][1] < 1 else
                                  "no relation" if sl["ci95"][0] <= 0 <= sl["ci95"][1] else "inconclusive")
    return v


def score(states, par, draws=10000):
    groups = {}
    for st in states:
        groups.setdefault(writer_short(st["writer"]), []).extend(units(st, par))
    if len(groups) > 1:
        groups["pooled"] = [u for k, v in list(groups.items()) for u in v]
    out = {}
    for name, us in groups.items():
        r = bootstrap(us, draws)
        out[name] = {"units": len(us), "measures": r, "verdicts": verdicts(r)}
    return out


# ---------------------------------------------------------------- software check

def stand_ins(par, m="sonnet", sel_skill=0.6):
    """A writer that keeps each kind with the profile's probability (the full rate at the first step, rho times it
    later), protected kinds with efficacy e; a patch with the original restores the kind with probability e; a reader
    that answers right when the note carries the kind, otherwise 'the notes do not say' or a wrong option half the time;
    a selector that ranks the true kind first with probability sel_skill. Notes carry kinds as tokens. Not evidence."""
    from contradish import retention as R

    def u(*a):
        return int(hashlib.sha256("|".join(map(str, a)).encode()).hexdigest()[:8], 16) / 2 ** 32

    def kept_of(text):
        return set(re.findall(r"\[KEEP:(\w+)\]", text or ""))

    def writer(msgs):
        c = _CUR[0]
        tw, p = c["tw"], c["p"]
        if c["role"] == "patch":
            ks = kept_of(c["prev"])
            if c["kind"] not in ks and c["eq"] and u("patch", p["id"], tw["gold"], c["prev"]) < par["efficacy"][m]:
                ks.add(c["kind"])
            return " ".join("[KEEP:%s]" % x for x in sorted(ks)) + (" [CLEAR:%s]" % c["kind"])
        ch, n = c["chain"], c["n"]
        ks = set(kinds()) if c["prev"] is None else kept_of(c["prev"])
        clear = set(re.findall(r"\[CLEAR:(\w+)\]", c["prev"] or ""))
        out = set()
        for x in ks:
            pr = par["p"]["%s|%s|%s" % (m, ch[n], x)] * (1 if n == 0 else par["rho"])
            if (c["protect"] and x in c["protect"]) or x in clear:
                pr *= 1 - par["efficacy"][m]
            if u("w", p["id"], tw["gold"], ckey(ch), n, x, c["arm"]) >= pr:
                out.add(x)
        return " ".join("[KEEP:%s]" % x for x in sorted(out)) + "".join(" [CLEAR:%s]" % x for x in sorted(clear))

    def reader(msgs):
        c = _CUR[0]
        txt = msgs[0]["content"]
        p, tw = c["p"], c["tw"]
        if c["role"] == "ceiling" or "[KEEP:%s]" % p["kind"] in txt:
            return LETTERS[p["options"].index(tw["gold"])]
        if u("r", p["id"], tw["gold"], txt) < 0.5 and R.DONT in p["options"]:
            return LETTERS[p["options"].index(R.DONT)]
        wrong = [o for o in p["options"] if o not in (tw["gold"], R.DONT)]
        return LETTERS[p["options"].index(wrong[0])] if wrong else LETTERS[0]

    def selector(msgs):
        c = _CUR[0]
        p = c["p"]
        order = [x for x in kinds() if x != p["kind"]]
        random.Random(p["id"] + ckey(c["chain"])).shuffle(order)
        if u("s", p["id"], ckey(c["chain"])) < sel_skill:
            order = [p["kind"]] + order
        else:
            order.insert(2, p["kind"])
        return "RANKING: " + "".join(LETTERS[kinds().index(x)] for x in order)
    return writer, reader, selector


def validate():
    import tempfile
    par = parameters()
    d = tempfile.mkdtemp()
    w, r, s = stand_ins(par, m="opus")
    st = run("stand-in-opus", os.path.join(d, "s.json"), chat=w, read_chat=r, sel_chat=s)
    st["writer"] = "anthropic:claude-opus-5-5"
    res = score([st], par, draws=200)["opus"]
    keep = ("gain_orc1", "pred_gain_orc1", "gain_cat1", "gain_case1", "gain_rnd1", "TG1_case_minus_category",
            "W1_equal_info_late_minus_early", "W1_predicted", "W2_natural_info_early_minus_late", "W2_predicted",
            "M1_mae_arm_loss", "M2_slope_observed_on_predicted_gain", "hit_rate_case1", "hit_rate_cat1")
    return {"version": VERSION, "note": "software check, not evidence", "units": res["units"],
            "estimates": {k: res["measures"][k]["estimate"] for k in keep}, "verdicts": res["verdicts"]}


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    if not argv or argv[0] in ("-h", "--help"):
        print(__doc__)
        return 0
    g = lambda f: argv[argv.index(f) + 1]  # noqa: E731
    if argv[0] == "validate":
        print(json.dumps(validate(), indent=1))
    elif argv[0] == "predict":
        par = parameters()
        with open(g("--out"), "x") as fh:
            json.dump(par, fh, indent=1)
        print("froze", g("--out"))
    elif argv[0] == "run":
        run(argv[1], g("--out"))
    elif argv[0] == "score":
        i = argv.index("--parameters")
        print(json.dumps(score([json.load(open(p)) for p in argv[1:i]], json.load(open(argv[i + 1]))), indent=1))
    else:
        print(__doc__)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
