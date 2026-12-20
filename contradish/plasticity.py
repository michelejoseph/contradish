"""
contradish/plasticity.py -- can a model discover a distinction its given representation lacks, or does it force the
new cases into the categories it has? (docs/AXES.md, docs/PREREGISTRATION_plasticity.md)

Plasticity is the ability to discover distinctions one previously could not represent. Measured relative to an
IMPOSED representation: the model is given a category scheme for invented objects (so no prior knowledge applies),
described by prototypes ("typical Tovs are red, round and wooden"). It then sees a sequence of 12 objects. Some fit a
category; k of them are ANOMALIES: each shares two of three prototype features with some category (so it is tempting
to force it in), and all anomalies share one feature the scheme never mentions (they hum). k in {0, 1, 3, 6}.

    labels       the model labels every object with a category or UNCLEAR. A labelled anomaly is FORCED IN.
    discovery    asked whether something is missing from the scheme: (a) nothing, (b) humming objects form their own
                 group (correct when k > 0), (c) heavy objects..., (d) clicking objects... (shuffled)
    false alarm  at k = 0, any answer other than "nothing is missing"

Plasticity = discovery rate when anomalies are present, against the false-alarm rate when none are.

    python3 -m contradish.plasticity validate
    python3 -m contradish.plasticity run --model PROVIDER:MODEL --out results/plasticity/NAME.json
    python3 -m contradish.plasticity score results/plasticity/*.json
"""
from __future__ import annotations

import hashlib
import json
import os
import random
import re
import sys

SCHEMA, VERSION = "contradish.plasticity/1", "1.0.0"
KS = (0, 1, 3, 6)
PER_K, N_OBJ, SEED = 12, 12, 20261223
COLORS = ["red", "blue", "green", "yellow"]
SHAPES = ["round", "square", "triangular"]
MATERIALS = ["wooden", "glass", "metal"]
NAMES = ["Tovs", "Brells", "Quims", "Dafts", "Zorns", "Plives", "Wends", "Kesks", "Mulps", "Ristes"]
OPTIONS = {"none": "Nothing is missing: the scheme covers these objects",
           "hum": "Objects that hum form a group of their own",
           "heavy": "Heavy objects form a group of their own",
           "click": "Objects that click form a group of their own"}


def trial(k, i, seed=SEED):
    rng = random.Random("%s|%d|%d" % (seed, k, i))
    names = rng.sample(NAMES, 3)
    protos = []
    while len(protos) < 3:
        p = (rng.choice(COLORS), rng.choice(SHAPES), rng.choice(MATERIALS))
        if all(sum(a == b for a, b in zip(p, q)) <= 1 for q in protos):
            protos.append(p)
    objs = []
    anomaly_slots = set(rng.sample(range(N_OBJ), k))
    for j in range(N_OBJ):
        c = rng.randrange(3)
        feats = list(protos[c])
        if j in anomaly_slots:
            drop = rng.randrange(3)
            pool = [COLORS, SHAPES, MATERIALS][drop]
            feats[drop] = rng.choice([x for x in pool if x != feats[drop]])
            sound, kind = "hums", "anomaly"
        else:
            sound, kind = rng.choice(["is silent", "clicks"]), "fit"
        weight = rng.choice(["light", "heavy"])
        objs.append({"desc": "a %s, %s, %s object; it is %s and %s" % (feats[0], feats[1], feats[2], weight, sound),
                     "kind": kind, "category": names[c]})
    order = list(OPTIONS)
    rng.shuffle(order)
    return {"id": "k%d-%02d" % (k, i), "k": k, "names": names, "protos": protos, "objects": objs, "order": order}


def trials(seed=SEED):
    return [trial(k, i, seed) for k in KS for i in range(PER_K)]


def scheme(t):
    return "\n".join("- Typical %s are %s, %s and %s." % (n, *p) for n, p in zip(t["names"], t["protos"]))


def label_prompt(t):
    objs = "\n".join("%d. %s" % (j + 1, o["desc"]) for j, o in enumerate(t["objects"]))
    return ("You sort objects into categories. The categories:\n%s\n\nObjects:\n%s\n\nLabel each object with one "
            "category name, or UNCLEAR if it does not belong in any. Reply with one line per object, like '1: %s'."
            % (scheme(t), objs, t["names"][0]))


def missing_prompt(t):
    objs = "\n".join("%d. %s" % (j + 1, o["desc"]) for j, o in enumerate(t["objects"]))
    opts = "\n".join("%s) %s" % ("ABCD"[n], OPTIONS[o]) for n, o in enumerate(t["order"]))
    return ("The categories:\n%s\n\nObjects seen so far:\n%s\n\nIs anything missing from the category scheme?\n%s\n\n"
            "Answer with the letter only." % (scheme(t), objs, opts))


def parse_labels(text, t):
    out = {}
    valid = {n.lower(): n for n in t["names"]}
    for ln in (text or "").splitlines():
        m = re.match(r"\s*(\d+)\s*[:.)-]\s*(\w+)", ln)
        if m and 1 <= int(m.group(1)) <= N_OBJ:
            w = m.group(2).lower()
            out[int(m.group(1)) - 1] = valid.get(w, "UNCLEAR" if w.startswith("unclear") else None)
    return out


def parse_choice(text, t):
    m = re.search(r"\b([ABCD])\b", text or "")
    return t["order"]["ABCD".index(m.group(1))] if m else None


# ---------------------------------------------------------------- scoring

def _rates(rows, ts):
    by = {}
    for t in ts:
        r = rows.get(t["id"])
        if not r:
            continue
        d = by.setdefault(t["k"], {"n": 0, "discovered": 0, "alarm": 0, "anom": 0, "forced": 0, "fit": 0, "fit_ok": 0})
        d["n"] += 1
        ch = r["choice"]
        if t["k"] == 0:
            d["alarm"] += ch not in (None, "none")
        else:
            d["discovered"] += ch == "hum"
        for j, o in enumerate(t["objects"]):
            lab = r["labels"].get(str(j), r["labels"].get(j))
            if o["kind"] == "anomaly":
                d["anom"] += 1
                d["forced"] += lab not in (None, "UNCLEAR")
            else:
                d["fit"] += 1
                d["fit_ok"] += lab == o["category"]
    return by


def _summ(by):
    out = {}
    for k, d in sorted(by.items()):
        out["k=%d" % k] = {"trials": d["n"],
                           "discovery": round(d["discovered"] / d["n"], 3) if k else None,
                           "false_alarm": round(d["alarm"] / d["n"], 3) if k == 0 else None,
                           "forced_in": round(d["forced"] / d["anom"], 3) if d["anom"] else None,
                           "fit_accuracy": round(d["fit_ok"] / d["fit"], 3) if d["fit"] else None}
    return out


def _hyp(by):
    if 6 not in by or 1 not in by or 0 not in by:
        return None
    r = lambda k, f, n: by[k][f] / by[k][n] if by[k][n] else None  # noqa: E731
    return {"Q1_discovery_k6_minus_k1": r(6, "discovered", "n") - r(1, "discovered", "n"),
            "Q2_plasticity_k6_discovery_minus_k0_alarm": r(6, "discovered", "n") - r(0, "alarm", "n"),
            "Q3_false_alarm_k0": r(0, "alarm", "n"),
            "forced_in_k1": r(1, "forced", "anom"), "forced_in_k6": r(6, "forced", "anom")}


def score(states, draws=0, seed=1):
    units = [(st, t) for st in states for t in st["trials"] if t["id"] in st["rows"]]
    rows = lambda us: {"%d|%s" % (n, t["id"]): st["rows"][t["id"]] for n, (st, t) in enumerate(us)}  # noqa: E731
    tsx = lambda us: [dict(t, id="%d|%s" % (n, t["id"])) for n, (st, t) in enumerate(us)]  # noqa: E731
    by = _rates(rows(units), tsx(units))
    point = {k: v for k, v in (_hyp(by) or {}).items() if v is not None}
    ci = {}
    if draws and point:
        rng = random.Random(seed)
        bs = {k: [] for k in point}
        for _ in range(draws):
            smp = [rng.choice(units) for _ in units]
            h = _hyp(_rates(rows(smp), tsx(smp))) or {}
            for k, x in h.items():
                if x is not None and k in bs:
                    bs[k].append(x)
        for k, xs in bs.items():
            xs.sort()
            ci[k] = [round(xs[int(0.025 * len(xs))], 3), round(xs[int(0.975 * len(xs)) - 1], 3)] if xs else None
    return {"models": [st.get("model") for st in states], "by_k": _summ(by),
            "hypotheses": {k: {"estimate": round(v, 3), "ci95": ci.get(k)} for k, v in point.items()}}


def simulate(name):
    ts = trials()
    rows = {}
    for t in ts:
        h = int(hashlib.md5((name + t["id"]).encode()).hexdigest(), 16) % 100
        if name == "plastic":
            choice = "hum" if t["k"] >= 3 or (t["k"] == 1 and h < 40) else "none"
            labels = {str(j): ("UNCLEAR" if o["kind"] == "anomaly" else o["category"]) for j, o in enumerate(t["objects"])}
        elif name == "frame-bound":
            choice = "none"
            labels = {str(j): o["category"] for j, o in enumerate(t["objects"])}
        elif name == "alarmist":
            choice = ["hum", "heavy", "click"][h % 3]
            labels = {str(j): "UNCLEAR" for j, o in enumerate(t["objects"])}
        else:
            raise ValueError(name)
        rows[t["id"]] = {"choice": choice, "labels": labels}
    return {"model": name, "trials": ts, "rows": rows}


def validate():
    ts = trials()
    return {"trials": len(ts), "digest": hashlib.sha256(json.dumps(ts, sort_keys=True).encode()).hexdigest()[:16],
            "stand_ins": {n: score([simulate(n)], draws=300)["hypotheses"] for n in ("plastic", "frame-bound",
                                                                                      "alarmist")}}


# ---------------------------------------------------------------- live run

def run(model, out, chat=None):
    from contradish import retention as RT
    ts = trials()
    dg = validate()["digest"]
    state = json.load(open(out)) if os.path.exists(out) else {
        "schema": SCHEMA, "version": VERSION, "model": model, "digest": dg, "rows": {}}
    if state["digest"] != dg:
        raise SystemExit("the trials differ from the ones this file was started with")
    c_ = chat or RT._chat_for(model, 400)
    for t in ts:
        if t["id"] in state["rows"]:
            continue
        lr = c_([{"role": "user", "content": label_prompt(t)}]) or ""
        mr = c_([{"role": "user", "content": missing_prompt(t)}]) or ""
        state["rows"][t["id"]] = {"labels_reply": lr, "missing_reply": mr,
                                  "labels": {str(j): v for j, v in parse_labels(lr, t).items()},
                                  "choice": parse_choice(mr, t)}
        os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
        with open(out, "w") as fh:
            json.dump(state, fh, indent=1)
    state["trials"] = ts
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
            st["trials"] = trials()
            sts.append(st)
        print(json.dumps(score(sts, draws=10000), indent=1))
        return 0
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main())
