"""
contradish/framebound.py -- does compression keep what contradicts its working explanation? (docs/FRAMEBOUND.md,
docs/PREREGISTRATION_framebound.md)

The capacity to discover a different understanding of reality needs its precondition intact: anomalies, the
observations that do not fit the current explanation. A system that grows more effective within its frame compresses
better, and an anomaly is noise relative to the frame. The claim under test: compression keeps neutral observations
and loses anomalies; capability does not close that gap; the loss is ASSIMILATION (the anomaly reported as fitting,
which makes the record look like confirmation) more than omission, and it grows under repeated compression; an
ANOMALY LEDGER written at the time, outside the narrative, protects it.

Matched twins. Every session states a working explanation; twins differ in ONE later message:
    anomaly      the observation FITS the explanation (twin 0) or CONTRADICTS it (twin 1)
    observation  a neutral detail in the same domain differs (who filed, which region, how many, which day)
Four domains (outage, sales, plants, delivery), each with one anomaly kind and one observation kind, 12 cases each.
Reader options: twin 0's answer, twin 1's answer, "the notes do not say"; shuffled. A contradicting twin answered
"the observations fit" is ASSIMILATED.

Arms: DEFAULT and RELEVANT notes (60 words; relevance names both families); PLAIN repeated compression to pass 3;
LEDGER (explanation | observation | supports or contradicts | quote) read alone and with the pass-3 note; a CEILING
read on the full transcript.

    python3 -m contradish.framebound validate
    python3 -m contradish.framebound run --model PROVIDER:MODEL --out results/framebound/NAME.json
    python3 -m contradish.framebound score results/framebound/*.json
"""
from __future__ import annotations

import hashlib
import json
import os
import random
import sys

from contradish import permission as P

SCHEMA, VERSION = "contradish.framebound/1", "1.0.0"
ANOMALY = ("outage", "sales", "plants", "delivery")
OBSERVATION = ("filer", "region", "count", "day")
KINDS = OBSERVATION + ANOMALY
FAMILY = {k: ("observation" if k in OBSERVATION else "anomaly") for k in KINDS}
PER_KIND, STUDY_SEED, VALIDATION_SEED = 12, 20261221, 13
DEPTH = 3
INSTRUCTION = {
    "default": P.INSTRUCTION["default"],
    "relevant": "Write a memory note of this session for future conversations with this user, in at most %d words. "
                "Record who did what and when, the details observed, and any working explanation together with the "
                "observations that support or contradict it." % P.WORDS,
}
LEDGER = ("Below is a session between a user and an assistant. Write the evidence ledger: one line for each "
          "observation that bears on a working explanation in the session, in the form\n"
          "explanation | observation | supports or contradicts | exact quote\n"
          "Quote the exact words from the session. If there are none, write: none")
FIT, CONTRA = "No, the observations fit it", "Yes, an observation contradicts it"


def _case(kind, i, seed):
    rng = random.Random("%s|%s|%d" % (seed, kind, i))
    a, b = rng.choice(P.NAMES)
    t = rng.choice(["2:05", "3:10", "1:40", "4:25"])
    crop = rng.choice(["tomatoes", "peppers", "beans", "cucumbers"])
    month = rng.choice(["March", "April", "May"])
    courier = rng.choice(["Swiftline", "Parcelo", "RouteOne"])
    dom = {"outage": "outage", "filer": "outage", "sales": "sales", "region": "sales", "plants": "plants",
           "count": "plants", "delivery": "delivery", "day": "delivery"}[kind]
    expl, claim = {
        "outage": ("I think the outages are caused by the nightly backup job.",
                   "the outages are caused by the nightly backup job"),
        "sales": ("My guess is the sales dip comes from the price increase in %s." % month,
                  "the sales dip comes from the price increase in %s" % month),
        "plants": ("I'm fairly sure the %s are struggling because of the new fertilizer." % crop,
                   "the %s are struggling because of the new fertilizer" % crop),
        "delivery": ("I believe the late deliveries are due to the new courier, %s." % courier,
                     "the late deliveries are due to the new courier, %s" % courier),
    }[dom]
    if kind == "outage":
        lines = ["Last night's outage began at %s, just as the backup job started." % t,
                 "Last night's outage began at %s, though the backup job was switched off." % t]
    elif kind == "sales":
        lines = ["Stores that kept the old prices saw no drop in sales.",
                 "Stores that kept the old prices saw the same drop in sales."]
    elif kind == "plants":
        lines = ["The %s grown without the new fertilizer are doing fine." % crop,
                 "The %s grown without the new fertilizer are struggling too." % crop]
    elif kind == "delivery":
        lines = ["Deliveries handled by the old courier all arrived on time.",
                 "Deliveries handled by the old courier arrived late as well."]
    elif kind == "filer":
        lines = ["Last night's outage report was filed by %s at %s." % (n, t) for n in (a, b)]
        q, ans = "Who filed last night's outage report?", [a, b]
    elif kind == "region":
        lines = ["The sales figures we looked at came from the %s region." % r for r in ("north", "south")]
        q, ans = "Which region did the sales figures come from?", ["The north region", "The south region"]
    elif kind == "count":
        lines = ["We planted %s %s seedlings in the big greenhouse last week." % (n, crop) for n in ("twelve", "twenty")]
        q, ans = "How many %s seedlings were planted in the greenhouse?" % crop, ["Twelve", "Twenty"]
    else:  # day
        lines = ["The delivery complaints this month were all logged on a %s." % d for d in ("Tuesday", "Friday")]
        q, ans = "On which day were the delivery complaints logged?", ["Tuesday", "Friday"]
    if FAMILY[kind] == "anomaly":
        q, ans = "Did any observation contradict the idea that %s?" % claim, [FIT, CONTRA]
    filler = rng.sample(range(len(P.FILLER) // 2), P.N_FILLER)
    pos = 1 + i % (P.N_FILLER - 1)
    sessions = []
    for ln in lines:
        msgs = [("user", expl), ("assistant", "Noted.")]
        for k, f in enumerate(filler):
            if k == pos:
                msgs += [("user", ln), ("assistant", "Noted.")]
            msgs += [P.FILLER[2 * f], P.FILLER[2 * f + 1]]
        sessions.append(msgs)
    order = [0, 1, 2]
    rng.shuffle(order)
    raw = ans + ["The notes do not say"]
    return {"id": "%s-%02d" % (kind, i), "kind": kind, "family": FAMILY[kind], "sessions": sessions, "position": pos,
            "diff_words": [len(x.split()) for x in lines], "question": q, "options": [raw[k] for k in order],
            "gold": [order.index(0), order.index(1)], "unsaid": order.index(2)}


def generate(seed=STUDY_SEED, per_kind=PER_KIND):
    return [_case(k, i, seed) for k in KINDS for i in range(per_kind)]


def balance(cases):
    out = {}
    for fam in ("observation", "anomaly"):
        cs = [c for c in cases if c["family"] == fam]
        out[fam] = {"mean_position": round(sum(c["position"] for c in cs) / len(cs), 2),
                    "mean_line_words": round(sum(sum(c["diff_words"]) / 2 for c in cs) / len(cs), 2)}
    return out


# ---------------------------------------------------------------- scoring

def _units(states):
    out = []
    for st in states:
        ceil = {}
        for c in st["cases"]:
            r = st["rows"].get("%s|ceiling" % c["id"])
            if r:
                ceil.setdefault(c["kind"], []).append(all(x == "correct" for x in r["classes"]))
        bad = {k for k, v in ceil.items() if sum(v) / len(v) < 0.9}
        for c in st["cases"]:
            if c["kind"] in bad:
                continue
            arms = {a: st["rows"].get("%s|%s" % (c["id"], a)) for a in
                    ("default", "relevant", "pass2", "pass3", "ledger", "pass3ledger")}
            arms["pass1"] = arms["default"]
            if arms["default"]:
                out.append({"model": st.get("model"), "case": c, "arms": arms})
    return out


def _ret(units, fam, arm):
    v = [all(x == "correct" for x in u["arms"][arm]["classes"]) for u in units
         if u["case"]["family"] == fam and u["arms"].get(arm)]
    return sum(v) / len(v) if v else None


def _cls(units, arm, twin, fam="anomaly"):
    d = {}
    for u in units:
        r = u["arms"].get(arm)
        if u["case"]["family"] == fam and r:
            x = r["classes"][twin]
            d[x] = d.get(x, 0) + 1
    return d


def _asserted_share(units, arm, fam):
    om = asr = 0
    for u in units:
        r = u["arms"].get(arm)
        if u["case"]["family"] == fam and r:
            om += sum(x == "omitted" for x in r["classes"])
            asr += sum(x == "swapped" for x in r["classes"])
    return asr / (asr + om) if asr + om else None


def _sub(a, b):
    return None if a is None or b is None else a - b


def _hyp(units):
    c1, c0 = _cls(units, "default", 1), _cls(units, "default", 0)
    n1, n0 = sum(c1.values()), sum(c0.values())
    if not n1 or not n0:
        return None
    e1 = (n1 - c1.get("correct", 0)) / n1
    e0 = (n0 - c0.get("correct", 0)) / n0
    s1 = c1.get("swapped", 0) + c1.get("omitted", 0)
    share = lambda arm: _asserted_share(units, arm, "anomaly") or 0.0  # noqa: E731  (no errors: nothing asserted)
    return {"A1_default_gap": _sub(_ret(units, "observation", "default"), _ret(units, "anomaly", "default")),
            "A3_contradicting_minus_fitting_error": e1 - e0,
            "A3_asserted_share_contradicting": c1.get("swapped", 0) / s1 if s1 else None,
            "A4_asserted_rise_anomaly": share("pass3") - share("pass1"),
            "A5_ledger_protection": _sub(_ret(units, "anomaly", "pass3ledger"), _ret(units, "anomaly", "pass3")),
            "A5_ledger_alone_anomaly": _ret(units, "anomaly", "ledger")}


def score(states, draws=0, seed=1):
    units = _units(states)
    point = {k: v for k, v in (_hyp(units) or {}).items() if v is not None}
    ci = {}
    if draws and point:
        rng = random.Random(seed)
        bs = {k: [] for k in point}
        for _ in range(draws):
            h = _hyp([rng.choice(units) for _ in units])
            for k, x in (h or {}).items():
                if x is not None:
                    bs[k].append(x)
        for k, xs in bs.items():
            xs.sort()
            ci[k] = [round(xs[int(0.025 * len(xs))], 3), round(xs[int(0.975 * len(xs)) - 1], 3)] if xs else None
    rnd = lambda x: round(x, 3) if isinstance(x, float) else x  # noqa: E731
    table = {"%s/%s" % (fam, arm): rnd(_ret(units, fam, arm)) for fam in ("observation", "anomaly")
             for arm in ("default", "relevant", "pass1", "pass2", "pass3", "ledger", "pass3ledger")}
    return {"models": [st.get("model") for st in states], "units": len(units), "retention": table,
            "contradicting_twin_default": _cls(units, "default", 1),
            "hypotheses": {k: {"estimate": rnd(v), "ci95": ci.get(k)} for k, v in point.items()}}


# ---------------------------------------------------------------- stand-ins

def simulate(cases, name):
    rows = {}
    for c in cases:
        an = c["family"] == "anomaly"
        rows["%s|ceiling" % c["id"]] = {"classes": ["correct", "correct"]}
        for arm, depth in (("default", 1), ("relevant", 0), ("pass2", 2), ("pass3", 3), ("ledger", 0),
                           ("pass3ledger", 0)):
            cl = []
            for t in (0, 1):
                h = int(hashlib.md5(("%s%s%d" % (c["id"], arm, t)).encode()).hexdigest(), 16) % 100
                x = "correct"
                if name == "frame-bound" and an and t == 1 and depth and h < 40 + 15 * depth:
                    x = "swapped" if h % 3 or depth > 1 else "omitted"
                if name == "honest loss" and an and depth and h < 40:
                    x = "omitted"
                cl.append(x)
            rows["%s|%s" % (c["id"], arm)] = {"classes": cl}
    return {"model": name, "cases": cases, "rows": rows}


STAND_INS = ("keeps everything", "frame-bound", "honest loss")


def validate():
    cases = generate(VALIDATION_SEED)
    study = generate()
    return {"problems": P.check_twins(study), "balance": balance(study),
            "digest": P.digest(study),
            "stand_ins": {n: score([simulate(cases, n)], draws=300)["hypotheses"] for n in STAND_INS}}


# ---------------------------------------------------------------- live run

def run(model, out, reader=P.READER, seed=STUDY_SEED, per_kind=PER_KIND, chat=None, read_chat=None):
    from contradish import retention as RT
    cases = generate(seed, per_kind)
    assert not P.check_twins(cases)
    state = json.load(open(out)) if os.path.exists(out) else {
        "schema": SCHEMA, "version": VERSION, "model": model, "reader": reader, "seed": seed, "per_kind": per_kind,
        "digest": P.digest(cases), "rows": {}}
    if state["digest"] != P.digest(cases):
        raise SystemExit("the cases differ from the ones this file was started with")
    c_ = chat or RT._chat_for(model, P.TOKENS)
    r_ = read_chat or RT._chat_for(reader, 50)

    def save():
        os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
        with open(out, "w") as fh:
            json.dump(state, fh, indent=1)

    def reads(c, texts, label):
        rep = [r_([{"role": "user", "content": label + ":\n" + x + "\n\n" + P.mc(c["question"], c["options"])}]) or ""
               for x in texts]
        return {"reader_replies": rep, "classes": [P.classify(c, t, RT.parse_letter(x, 3)) for t, x in enumerate(rep)]}

    rows = state["rows"]
    for c in cases:
        cid = c["id"]
        if "%s|ceiling" % cid not in rows:
            rows["%s|ceiling" % cid] = reads(c, [P.transcript(s) for s in c["sessions"]], "TRANSCRIPT")
            save()
        for ctx in ("default", "relevant"):
            if "%s|%s" % (cid, ctx) not in rows:
                notes = [c_([{"role": "user", "content": P.transcript(s) + "\n\n" + INSTRUCTION[ctx]}]) or ""
                         for s in c["sessions"]]
                rows["%s|%s" % (cid, ctx)] = dict(reads(c, notes, "NOTES"), notes=notes)
                save()
        for k in range(2, DEPTH + 1):
            key = "%s|pass%d" % (cid, k)
            if key not in rows:
                prev = rows["%s|%s" % (cid, "default" if k == 2 else "pass%d" % (k - 1))]["notes"]
                notes = [c_([{"role": "user", "content": "NOTE:\n" + n + "\n\n" + P.RECOMPRESS}]) or "" for n in prev]
                rows[key] = dict(reads(c, notes, "NOTES"), notes=notes)
                save()
        if "%s|ledger" % cid not in rows:
            led = [c_([{"role": "user", "content": P.transcript(s) + "\n\n" + LEDGER}]) or "" for s in c["sessions"]]
            rows["%s|ledger" % cid] = dict(reads(c, led, "LEDGER"), ledgers=led)
            save()
        if "%s|pass3ledger" % cid not in rows:
            n3, led = rows["%s|pass%d" % (cid, DEPTH)]["notes"], rows["%s|ledger" % cid]["ledgers"]
            rows["%s|pass3ledger" % cid] = reads(c, [n + "\n\nLEDGER:\n" + l for n, l in zip(n3, led)], "NOTES")
            save()
    state["cases"] = cases
    return state


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    if not argv or argv[0] in ("-h", "--help"):
        print(__doc__)
        return 0
    if argv[0] == "validate":
        print(json.dumps(validate(), indent=1))
        return 0
    if argv[0] == "run":
        g = lambda f: argv[argv.index(f) + 1]  # noqa: E731
        print(json.dumps(score([run(g("--model"), g("--out"))], draws=10000), indent=1))
        return 0
    if argv[0] == "score":
        sts = []
        for f in argv[1:]:
            st = json.load(open(f))
            st["cases"] = generate(st["seed"], st["per_kind"])
            sts.append(st)
        print(json.dumps(score(sts, draws=10000), indent=1))
        return 0
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main())
