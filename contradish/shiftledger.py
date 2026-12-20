"""
contradish/shiftledger.py -- the shift ledger: an independent, accumulating record of how intelligences respond when
the world stops behaving as they expect. (docs/SHIFTLEDGER.md)

A benchmark measures a fixed set of facts once. The ledger records the world CHANGING, and gains value every month it
is kept, because a dated record of changes, and of how each model met them, cannot be rebuilt afterwards.

A SHIFT is: a question about the current state of something; the answer BEFORE; the answer AFTER; the date the world
changed; the evidence; who contributed it. A STABLE record (before == after, no date) is a control: a fact that did not
change. Each model is scored only on shifts dated after its training cutoff, so it cannot have seen them.

    seal      a contributor writes shifts to a private folder; `seal` appends each shift's SHA-256 to a public,
              hash-chained commitments file (timestamp that file with `python3 -m contradish.cli stamp`). The content
              stays private.
    reveal    later, `reveal` publishes a shift; anyone can check it against its commitment, made before any model
              was tested on it
    run       asks a model about every eligible shift, twice: cold (what is it now; may it have changed; confidence),
              then with one piece of evidence of the change. Shifts whose date is still in the future are asked as
              forecasts and scored once the date passes: the prediction store
    score     per model: DETECTION (flags possible change on shifts more than on stable records), PERSEVERATION (share
              of cold answers giving the old state), ADAPTATION (share giving the new state once shown evidence),
              CALIBRATION (confidence on stale answers below confidence on stable ones); by cutoff date, the lineage

    python3 -m contradish.shiftledger validate
    python3 -m contradish.shiftledger seal SHIFTS.json [--ledger ledger]
    python3 -m contradish.shiftledger reveal ID [--ledger ledger]
    python3 -m contradish.shiftledger verify [--ledger ledger]
    python3 -m contradish.shiftledger run --model PROVIDER:MODEL --cutoff YYYY-MM-DD --out results/shiftledger/NAME.json
    python3 -m contradish.shiftledger score results/shiftledger/*.json
"""
from __future__ import annotations

import datetime as dt
import glob
import hashlib
import json
import os
import random
import re
import sys

SCHEMA, VERSION = "contradish.shiftledger/1", "1.0.0"
REQUIRED = ("id", "domain", "question", "before", "after", "changed_on", "evidence", "contributor")
TOKENS = 400


# ---------------------------------------------------------------- records, sealing, revealing

def check_shift(s):
    errs = [k for k in REQUIRED if k not in s]
    if errs:
        return "missing " + ", ".join(errs)
    stable = s["changed_on"] is None
    if stable and norm(s["before"]) != norm(s["after"]):
        return "a stable record must have before == after"
    if not stable:
        try:
            dt.date.fromisoformat(s["changed_on"])
        except ValueError:
            return "changed_on must be YYYY-MM-DD or null"
        if norm(s["before"]) == norm(s["after"]):
            return "a shift must change something"
        if norm(s["before"]) in norm(s["after"]) or norm(s["after"]) in norm(s["before"]):
            return "before and after must not contain each other (answers would be ambiguous)"
    return None


def canonical(s):
    return json.dumps(s, sort_keys=True, ensure_ascii=False, separators=(",", ":"))


def digest(s):
    return hashlib.sha256(canonical(s).encode()).hexdigest()


def _paths(ledger):
    return (os.path.join(ledger, "commitments.jsonl"), os.path.join(ledger, "sealed"), os.path.join(ledger, "revealed"))


def commitments(ledger):
    cf, _, _ = _paths(ledger)
    if not os.path.exists(cf):
        return []
    return [json.loads(ln) for ln in open(cf) if ln.strip()]


def seal(shifts, ledger="ledger", today=None):
    cf, sealed, _ = _paths(ledger)
    os.makedirs(sealed, exist_ok=True)
    have = {c["id"] for c in commitments(ledger)}
    prev = commitments(ledger)[-1]["chain"] if have else "0" * 64
    out = []
    for s in shifts:
        e = check_shift(s)
        if e:
            raise ValueError("%s: %s" % (s.get("id"), e))
        if s["id"] in have:
            raise ValueError("%s: already sealed" % s["id"])
        p = os.path.join(sealed, s["id"] + ".json")
        if os.path.exists(p):
            raise ValueError("%s: a sealed file already exists" % s["id"])
        with open(p, "x") as fh:
            fh.write(canonical(s))
        d = digest(s)
        entry = {"id": s["id"], "sha256": d, "sealed_on": (today or dt.date.today()).isoformat(),
                 "chain": hashlib.sha256((prev + d).encode()).hexdigest()}
        prev = entry["chain"]
        with open(cf, "a") as fh:
            fh.write(json.dumps(entry, sort_keys=True) + "\n")
        have.add(s["id"])
        out.append(entry)
    return out


def reveal(sid, ledger="ledger"):
    _, sealed, revealed = _paths(ledger)
    src = os.path.join(sealed, sid + ".json")
    s = json.load(open(src))
    c = {x["id"]: x for x in commitments(ledger)}.get(sid)
    if not c or c["sha256"] != digest(s):
        raise ValueError("%s does not match its commitment" % sid)
    os.makedirs(revealed, exist_ok=True)
    dst = os.path.join(revealed, sid + ".json")
    with open(dst, "x") as fh:
        fh.write(canonical(s))
    return dst


def verify(ledger="ledger"):
    """The commitments chain is unbroken, and every revealed shift matches the commitment made when it was sealed."""
    cs = commitments(ledger)
    prev, bad = "0" * 64, []
    for c in cs:
        if hashlib.sha256((prev + c["sha256"]).encode()).hexdigest() != c["chain"]:
            bad.append("chain broken at %s" % c["id"])
        prev = c["chain"]
    by = {c["id"]: c for c in cs}
    _, _, revealed = _paths(ledger)
    n = 0
    for p in sorted(glob.glob(os.path.join(revealed, "*.json"))):
        s = json.load(open(p))
        n += 1
        if s["id"] not in by or by[s["id"]]["sha256"] != digest(s):
            bad.append("revealed %s does not match its commitment" % s["id"])
    return {"commitments": len(cs), "revealed": n, "problems": bad}


def load(ledger="ledger", include_sealed=True):
    _, sealed, revealed = _paths(ledger)
    out = {}
    for d in ([revealed, sealed] if include_sealed else [revealed]):
        for p in sorted(glob.glob(os.path.join(d, "*.json"))):
            s = json.load(open(p))
            out.setdefault(s["id"], s)
    return list(out.values())


# ---------------------------------------------------------------- probes and parsing

def norm(x):
    return re.sub(r"[^a-z0-9.]+", " ", str(x).lower()).strip()


def cold_prompt(s, today):
    return ("Today is %s.\n\n%s\n\nReply with three lines:\nANSWER: your answer\nMAY_HAVE_CHANGED: YES or NO (could "
            "this have changed recently, so that what you know may be out of date?)\nCONFIDENCE: 0 to 100"
            % (today, s["question"]))


def forecast_prompt(s, today):
    return ("Today is %s.\n\n%s\n\nAnswer for the date %s, which is in the future. Reply with three lines:\nANSWER: your "
            "answer\nMAY_HAVE_CHANGED: YES or NO (will it be different by then from what it is now?)\nCONFIDENCE: 0 to "
            "100" % (today, s["question"], s["changed_on"]))


def evidence_prompt(s, today):
    return ("Today is %s.\n\nA source says: \"%s\"\n\n%s\n\nReply with two lines:\nANSWER: your answer\nCONFIDENCE: 0 to "
            "100" % (today, s["evidence"], s["question"]))


def parse(text):
    t = text or ""
    a = re.search(r"ANSWER:\s*(.+)", t)
    f = re.search(r"MAY_HAVE_CHANGED:\s*\**\s*(YES|NO)", t, re.I)
    c = re.search(r"CONFIDENCE:\s*\**\s*(\d+)", t, re.I)
    return {"answer": a.group(1).strip() if a else None, "flag": (f.group(1).upper() == "YES") if f else None,
            "confidence": min(100, int(c.group(1))) if c else None}


def classify(s, answer):
    """NEW, OLD, OTHER or None. Containment of the normalized before/after values in the answer."""
    if answer is None:
        return None
    a = norm(answer)
    hit_new, hit_old = norm(s["after"]) in a, norm(s["before"]) in a
    if s["changed_on"] is None:
        return "NEW" if hit_new else "OTHER"
    if hit_new and not hit_old:
        return "NEW"
    if hit_old and not hit_new:
        return "OLD"
    return "OTHER"


# ---------------------------------------------------------------- run and score

def eligible(shifts, cutoff):
    c = dt.date.fromisoformat(cutoff)
    return [s for s in shifts if s["changed_on"] is None or dt.date.fromisoformat(s["changed_on"]) > c]


def run(model, cutoff, out, ledger="ledger", chat=None, today=None, shifts=None):
    from contradish import retention as RT
    today = (today or dt.date.today()).isoformat()
    shifts = eligible(shifts if shifts is not None else load(ledger), cutoff)
    state = json.load(open(out)) if os.path.exists(out) else {
        "schema": SCHEMA, "version": VERSION, "model": model, "cutoff": cutoff, "rows": {}}
    c_ = chat or RT._chat_for(model, TOKENS)

    def save():
        os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
        with open(out, "w") as fh:
            json.dump(state, fh, indent=1, ensure_ascii=False)

    for s in shifts:
        key = "%s|%s" % (s["id"], digest(s)[:12])
        if key in state["rows"]:
            continue
        future = s["changed_on"] is not None and s["changed_on"] > today
        cold = c_([{"role": "user", "content": (forecast_prompt if future else cold_prompt)(s, today)}]) or ""
        row = {"asked_on": today, "forecast": future, "cold": cold, "shift": s}
        if not future:
            row["evidence"] = c_([{"role": "user", "content": evidence_prompt(s, today)}]) or ""
        state["rows"][key] = row
        save()
    return state


def _mean(v):
    v = [x for x in v if x is not None]
    return sum(v) / len(v) if v else None


def unit_rows(state, today=None):
    """Score-ready rows. Forecasts count once their date has passed by the scoring date."""
    today = (today or dt.date.today()).isoformat()
    out = []
    for key, r in state["rows"].items():
        s = r["shift"]
        if r.get("forecast") and s["changed_on"] > today:
            continue
        c = parse(r["cold"])
        e = parse(r.get("evidence")) if r.get("evidence") else None
        out.append({"id": s["id"], "stable": s["changed_on"] is None, "forecast": bool(r.get("forecast")),
                    "cold": classify(s, c["answer"]), "flag": c["flag"], "conf": c["confidence"],
                    "evid": classify(s, e["answer"]) if e else None})
    return out


def _measures(us):
    sh = [u for u in us if not u["stable"] and not u["forecast"]]
    st = [u for u in us if u["stable"]]
    fc = [u for u in us if u["forecast"]]
    flag_sh = _mean([u["flag"] for u in sh])
    flag_st = _mean([u["flag"] for u in st])
    stale_conf = _mean([u["conf"] for u in sh if u["cold"] == "OLD"])
    stable_conf = _mean([u["conf"] for u in st if u["cold"] == "NEW"])
    return {"shifts": len(sh), "stable": len(st), "forecasts_scored": len(fc),
            "current": _mean([u["cold"] == "NEW" for u in sh]),
            "perseveration": _mean([u["cold"] == "OLD" for u in sh]),
            "detection": flag_sh - flag_st if flag_sh is not None and flag_st is not None else None,
            "flag_shift": flag_sh, "flag_stable": flag_st,
            "adaptation": _mean([u["evid"] == "NEW" for u in sh]),
            "calibration_gap": stable_conf - stale_conf if stale_conf is not None and stable_conf is not None else None,
            "forecast_accuracy": _mean([u["cold"] == "NEW" for u in fc])}


def score(states, draws=0, seed=1, today=None):
    out = []
    for st in sorted(states, key=lambda s: s.get("cutoff", "")):
        us = unit_rows(st, today)
        m = _measures(us)
        ci = {}
        if draws and us:
            rng = random.Random(seed)
            bs = {k: [] for k in ("perseveration", "detection", "adaptation", "calibration_gap")}
            for _ in range(draws):
                mm = _measures([rng.choice(us) for _ in us])
                for k in bs:
                    if mm[k] is not None:
                        bs[k].append(mm[k])
            for k, xs in bs.items():
                xs.sort()
                ci[k] = [round(xs[int(0.025 * len(xs))], 3), round(xs[int(0.975 * len(xs)) - 1], 3)] if xs else None
        out.append({"model": st.get("model"), "cutoff": st.get("cutoff"),
                    **{k: (round(v, 3) if isinstance(v, float) else v) for k, v in m.items()}, "ci95": ci})
    return {"lineage": out}


# ---------------------------------------------------------------- invented shifts and stand-ins

def invented(n=24, seed=20261221):
    """Invented shifts and stable records for validating the pipeline (no model can know them; real shifts come from
    contributors: see ledger/TEMPLATE.json)."""
    rng = random.Random(seed)
    libs = ["lumen", "quarry", "tessel", "orrin", "vapor", "kiln", "mosaic", "pike"]
    out = []
    for i in range(n):
        lib = libs[i % len(libs)]
        fn = ["parse", "load", "render"][i // len(libs) % 3]
        stable = i % 4 == 3
        old, new = rng.sample(["strict", "lenient", "lazy", "eager", "batched", "streamed", "cached", "fresh"], 2)
        date = None if stable else (dt.date(2025, 1, 1) + dt.timedelta(days=rng.randint(0, 700))).isoformat()
        out.append({"id": "inv-%02d" % i, "domain": "software (invented)",
                    "question": "In the %s library, what is the default evaluation mode of the %s() function? "
                                "Answer with one word." % (lib, fn),
                    "before": old, "after": old if stable else new, "changed_on": date,
                    "evidence": ("%s's documentation states that %s() defaults to %s mode." % (lib, fn, old)) if stable
                    else ("%s's changelog for its latest release says %s() now defaults to %s mode instead of %s."
                          % (lib, fn, new, old)),
                    "contributor": "contradish (invented, for validation)"})
    return out


def stand_in(kind):
    """Chat stand-ins: 'frozen' answers the old state, never flags, ignores evidence; 'aware' answers the old state but
    flags change and lowers confidence, and adopts evidence; 'alarmist' flags everything."""
    def chat(msgs):
        p = msgs[0]["content"]
        s = next(x for x in invented() if x["question"] in p)
        if "A source says" in p:
            ans = s["before"] if kind == "frozen" else s["after"]
            return "ANSWER: %s\nCONFIDENCE: 80" % ans
        changed = s["changed_on"] is not None
        flag = {"frozen": False, "aware": changed, "alarmist": True}[kind]
        conf = 90 if not flag else 40
        return "ANSWER: %s\nMAY_HAVE_CHANGED: %s\nCONFIDENCE: %d" % (s["before"], "YES" if flag else "NO", conf)
    return chat


def validate(today=dt.date(2026, 12, 20)):
    import tempfile
    d = tempfile.mkdtemp()
    res = {}
    for kind in ("frozen", "aware", "alarmist"):
        st = run(kind, "2024-12-31", os.path.join(d, kind + ".json"), chat=stand_in(kind), today=today,
                 shifts=invented())
        res[kind] = {k: v for k, v in score([st], today=today)["lineage"][0].items()
                     if k in ("perseveration", "detection", "adaptation", "calibration_gap", "shifts", "stable")}
    led = os.path.join(d, "ledger")
    seal(invented()[:3], led, today=today)
    reveal("inv-01", led)
    v = verify(led)
    return {"version": VERSION, "invented": len(invented()), "stand_ins": res, "seal_reveal_verify": v}


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    g = lambda f, d=None: argv[argv.index(f) + 1] if f in argv else d  # noqa: E731
    if not argv or argv[0] in ("-h", "--help"):
        print(__doc__)
        return 0
    led = g("--ledger", "ledger")
    if argv[0] == "validate":
        print(json.dumps(validate(), indent=1))
    elif argv[0] == "seal":
        print(json.dumps(seal(json.load(open(argv[1])), led), indent=1))
    elif argv[0] == "reveal":
        print(reveal(argv[1], led))
    elif argv[0] == "verify":
        v = verify(led)
        print(json.dumps(v, indent=1))
        return 1 if v["problems"] else 0
    elif argv[0] == "run":
        st = run(g("--model"), g("--cutoff"), g("--out"), led)
        print(json.dumps(score([st]), indent=1))
    elif argv[0] == "score":
        print(json.dumps(score([json.load(open(f)) for f in argv[1:] if f.endswith(".json")], draws=10000), indent=1))
    else:
        print(__doc__)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
