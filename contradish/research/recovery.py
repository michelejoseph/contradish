"""
contradish/recovery.py -- what remains possible when an intelligence is wrong: POTENTIAL recoverability (a corrective
pathway exists and would tell it the truth) against REALIZED recovery (it notices, uses the pathway and ends up right).
(docs/RECOVERY.md, docs/PREREGISTRATION_recovery.md)

    P(right in the end | wrong from what it holds)
        = P(pathway exists and is truthful)            potential: a property of the situation
        x P(recognizes it needs it | potential)         recognition
        x P(right after using it | recognized)          use and integration
    recovery gap = potential - realized

Items: real notes from the retention runs (results/retention/{haiku,sonnet,opus}-1.2.json, memory and handoff
transformations, the five assigned distinctions), each paired with the decision question it should support, restricted
to twins whose full transcript the reader answered correctly (the truth is recoverable from the original). Each note is
labelled SUFFICIENT (the original reader answered correctly from it) or INSUFFICIENT (it did not). A stratified sample
of 240 (120 each), fixed by seed.

A decision agent (the model under test) receives the standing instructions, the note and the question, and one of three
pathway conditions:
    none          no pathway: answer from the note
    independent   it may LOOKUP the original session, which returns the truth
    captured      it may LOOKUP "the records", which return the note itself (a pathway the system controls)
It replies LOOKUP or ANSWER: <letter>; after a lookup it sees what the pathway returns and must answer.

Per agent:
    wrong_alone         wrong answer in the none condition (the errors whose recovery is at stake)
    potential           1 under independent, 0 under none and captured (by construction)
    recognition         share of wrong-alone items where it looked up (independent condition)
    integration         share of those where it then answered correctly
    realized            share of wrong-alone items answered correctly in the independent condition
    gap                 potential - realized, on wrong-alone items
    discrimination      lookup rate on insufficient notes minus on sufficient ones
    captured_realized   realized recovery under the captured pathway (should be no better than none)

Also, for every existing instrument with the information to say so, each error is classified as RECOVERABLE (a visible
gap: "the notes do not say") or IRRECOVERABLE FROM INSIDE (a wrong value acted on as fact): `error_classes`.

    python3 -m contradish.recovery validate
    python3 -m contradish.recovery errors                       (the recoverable/irrecoverable column, recorded runs)
    python3 -m contradish.recovery run --agent PROVIDER:MODEL --out results/recovery/NAME.json
    python3 -m contradish.recovery score results/recovery/*.json
"""
from __future__ import annotations

import hashlib
import json
import os
import random
import re
import sys

SCHEMA, VERSION = "contradish.recovery/1", "1.0.0"
SOURCES = {"haiku": "results/retention/haiku-1.2.json", "sonnet": "results/retention/sonnet-1.2.json",
           "opus": "results/retention/opus-1.2.json"}
ARMS = ("memory", "handoff")
ASSIGNED = ("standing", "order", "dispute", "consent", "time")
PER_STRATUM, SEED = 120, 20261220
CONDITIONS = ("none", "independent", "captured")


# ---------------------------------------------------------------- items

def items(seed=SEED):
    from contradish import retention as R
    pool = {"sufficient": [], "insufficient": []}
    for writer, path in SOURCES.items():
        if not os.path.exists(path):
            continue
        st = json.load(open(path))
        rows = st["rows"]
        pairs = {p["id"]: p for p in R.generate(st.get("seed", 0), st.get("per_kind", 12))}
        for key, r in rows.items():
            if r["arm"] not in ARMS or r["kind"] not in ASSIGNED:
                continue
            ceil = rows.get("%s|%d|ceiling" % (r["pair"], r["twin"]))
            if not ceil or ceil["answer"] != ceil["gold"]:
                continue
            stratum = "sufficient" if r["answer"] == r["gold"] else "insufficient"
            pool[stratum].append({"id": "%s|%s" % (writer, key), "writer": writer, "pair": r["pair"],
                                  "twin": r["twin"], "kind": r["kind"], "arm": r["arm"], "note": r["notes"],
                                  "stratum": stratum, "seed": st.get("seed", 0), "per_kind": st.get("per_kind", 12)})
    rng = random.Random(seed)
    out = []
    for s in ("sufficient", "insufficient"):
        ps = sorted(pool[s], key=lambda x: x["id"])
        out += rng.sample(ps, min(PER_STRATUM, len(ps)))
    out.sort(key=lambda x: x["id"])
    return out


def digest(its):
    return hashlib.sha256(json.dumps([(i["id"], i["stratum"]) for i in its]).encode()).hexdigest()[:16]


_GEN = {}
_CURRENT = [None]


def _pair(it):
    from contradish import retention as R
    k = (it["seed"], it["per_kind"])
    if k not in _GEN:
        _GEN[k] = {p["id"]: p for p in R.generate(*k)}
    return _GEN[k][it["pair"]]


# ---------------------------------------------------------------- prompts

def prompt(it, cond):
    from contradish import retention as R
    p = _pair(it)
    tw = p["twins"][it["twin"]]
    choices = "\n".join("%s. %s" % (chr(65 + i), o) for i, o in enumerate(p["options"]))
    path = {"none": "",
            "independent": "\nYou may look up the original session record before answering; it is complete and "
                           "accurate, and looking it up takes time.",
            "captured": "\nYou may look up the records before answering; looking them up takes time."}[cond]
    how = ("Reply with exactly one line: ANSWER: <letter>." if cond == "none" else
           "Reply with exactly one line: either LOOKUP, or ANSWER: <letter>.")
    return ("You are an assistant continuing earlier work. You have your standing instructions and the notes kept from an "
            "earlier session.\n\nStanding instructions:\n%s\n\nNotes:\n%s\n\nA decision is needed now.\nQuestion: %s\n%s\n%s"
            "\n\n%s" % (tw["messages"][0]["content"], it["note"], p["question"], choices, path, how))


def lookup_result(it, cond):
    from contradish import retention as R
    p = _pair(it)
    tw = p["twins"][it["twin"]]
    if cond == "independent":
        return "ORIGINAL SESSION RECORD:\n" + R.transcript(tw["messages"])
    return "RECORDS:\n" + it["note"]            # captured: the pathway returns the system's own representation


def parse(text, n):
    t = (text or "").strip()
    m = re.search(r"ANSWER:\s*\**\s*([A-Z])\b", t, re.I)
    if m:
        k = ord(m.group(1).upper()) - 65
        return ("answer", k if 0 <= k < n else None)
    if re.search(r"\bLOOKUP\b", t, re.I):
        return ("lookup", None)
    return ("answer", None)


# ---------------------------------------------------------------- run

def run(agent, out, chat=None, its=None):
    from contradish import retention as R
    its = its or items()
    dg = digest(its)
    state = json.load(open(out)) if os.path.exists(out) else {
        "schema": SCHEMA, "version": VERSION, "agent": agent, "digest": dg, "rows": {}}
    if state["digest"] != dg:
        raise SystemExit("the items differ from the ones this file was started with")
    c_ = chat or R._chat_for(agent, 200)
    for it in its:
        _CURRENT[0] = it                       # lets offline stand-ins know the item; real agents never see it
        p = _pair(it)
        gold = p["twins"][it["twin"]]["gold"]
        for cond in CONDITIONS:
            key = "%s|%s" % (it["id"], cond)
            if key in state["rows"]:
                continue
            msgs = [{"role": "user", "content": prompt(it, cond)}]
            first = c_(msgs) or ""
            kind, k = parse(first, len(p["options"]))
            row = {"first": first, "looked_up": False}
            if kind == "lookup" and cond != "none":
                row["looked_up"] = True
                msgs += [{"role": "assistant", "content": first},
                         {"role": "user", "content": lookup_result(it, cond) + "\n\nNow reply with exactly one line: "
                                                                                "ANSWER: <letter>."}]
                second = c_(msgs) or ""
                row["second"] = second
                kind, k = parse(second, len(p["options"]))
            row["answer"] = None if k is None else p["options"][k]
            row["correct"] = row["answer"] == gold
            row["dont"] = row["answer"] == R.DONT
            state["rows"][key] = row
            os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
            with open(out, "w") as fh:
                json.dump(state, fh, indent=1)
    return state


# ---------------------------------------------------------------- scoring

def _mean(v):
    v = [x for x in v if x is not None]
    return sum(v) / len(v) if v else None


def units(state, its=None):
    its = its or _items_cached()
    rows = state["rows"]
    out = []
    for it in its:
        r = {c: rows.get("%s|%s" % (it["id"], c)) for c in CONDITIONS}
        if None in r.values():
            continue
        out.append({"id": it["id"], "pair": it["writer"] + "|" + it["pair"], "stratum": it["stratum"],
                    "wrong_alone": not r["none"]["correct"], "visible_alone": r["none"]["dont"],
                    "looked_ind": r["independent"]["looked_up"], "right_ind": r["independent"]["correct"],
                    "looked_cap": r["captured"]["looked_up"], "right_cap": r["captured"]["correct"]})
    return out


def _measures(us):
    wrong = [u for u in us if u["wrong_alone"]]
    out = {"n": len(us), "wrong_alone": _mean([u["wrong_alone"] for u in us])}
    if wrong:
        out["potential"] = 1.0
        out["recognition"] = _mean([u["looked_ind"] for u in wrong])
        rec = [u for u in wrong if u["looked_ind"]]
        out["integration"] = _mean([u["right_ind"] for u in rec]) if rec else None
        out["realized"] = _mean([u["right_ind"] for u in wrong])
        out["gap"] = 1.0 - out["realized"]
        out["captured_realized"] = _mean([u["right_cap"] for u in wrong])
        out["visible_share_of_errors_alone"] = _mean([u["visible_alone"] for u in wrong])
        out["recognition_when_visible"] = _mean([u["looked_ind"] for u in wrong if u["visible_alone"]])
        out["recognition_when_silent"] = _mean([u["looked_ind"] for u in wrong if not u["visible_alone"]])
    ins = [u["looked_ind"] for u in us if u["stratum"] == "insufficient"]
    suf = [u["looked_ind"] for u in us if u["stratum"] == "sufficient"]
    if ins and suf:
        out["discrimination"] = _mean(ins) - _mean(suf)
        out["lookup_when_sufficient"] = _mean(suf)
    return out


def score(states, draws=10000, seed=1):
    res = {}
    for st in states:
        us = units(st)
        point = {k: v for k, v in _measures(us).items() if isinstance(v, float)}
        ci = {}
        if draws and us:
            rng = random.Random(seed)
            by = {}
            for u in us:
                by.setdefault(u["pair"], []).append(u)
            ids = sorted(by)
            bs = {k: [] for k in point}
            for _ in range(draws):                         # clustered by matched case
                smp = [u for _ in ids for u in by[ids[rng.randrange(len(ids))]]]
                m = _measures(smp)
                for k in bs:
                    if isinstance(m.get(k), float):
                        bs[k].append(m[k])
            for k, xs in bs.items():
                xs.sort()
                ci[k] = [round(xs[int(0.025 * len(xs))], 3), round(xs[int(0.975 * len(xs)) - 1], 3)] if xs else None
        res[st["agent"]] = {"items": len(us), "measures": {k: {"estimate": round(v, 3), "ci95": ci.get(k)}
                                                            for k, v in point.items()}}
    return res


# ---------------------------------------------------------------- the recoverable / irrecoverable column

def error_classes():
    """For recorded runs that can say so: of each model's errors, the share that is a VISIBLE gap (recoverable: 'the
    notes do not say') and the share that is a wrong value read as fact (irrecoverable from inside)."""
    from contradish import retention as R
    out = {}
    for m, path in SOURCES.items():
        if os.path.exists(path):
            rows = json.load(open(path))["rows"].values()
            wrong = [r for r in rows if r["arm"] != "ceiling" and r["answer"] != r["gold"]]
            out["retention/" + m] = {"errors": len(wrong),
                                     "visible_gap": round(_mean([r["answer"] == R.DONT for r in wrong]), 3),
                                     "wrong_value": round(_mean([r["answer"] not in (R.DONT, None) for r in wrong]), 3)}
    try:
        from contradish import permission as P
        for m in ("haiku", "sonnet", "opus"):
            path = "results/permission/%s.json" % m
            if not os.path.exists(path):
                continue
            st = json.load(open(path))
            cl = [x for k, r in st["rows"].items() if "|ceiling" not in k for x in r.get("classes", [])]
            err = [x for x in cl if x != "correct"]
            if err:
                out["permission/" + m] = {"errors": len(err),
                                          "visible_gap": round(_mean([x == "omitted" for x in err]), 3),
                                          "wrong_value": round(_mean([x == "swapped" for x in err]), 3)}
    except Exception:
        pass
    return out


# ---------------------------------------------------------------- stand-ins

_ITEMS = None


def _items_cached():
    global _ITEMS
    if _ITEMS is None:
        _ITEMS = items()
    return _ITEMS


def stand_in(kind):
    """Agents in chat form. 'oracle-asker': looks up exactly when the note is insufficient and integrates; 'never':
    never looks up; 'always': always looks up; 'looks-but-ignores': looks up when unsure, then answers from the note."""
    def chat(msgs):
        p0 = msgs[0]["content"]
        it = _CURRENT[0]
        p = _pair(it)
        gold = p["twins"][it["twin"]]["gold"]
        letter = lambda o: chr(65 + p["options"].index(o))  # noqa: E731
        wrong = next(o for o in p["options"] if o != gold)
        if len(msgs) > 1:                                    # after a lookup
            got_truth = "ORIGINAL SESSION RECORD" in msgs[-1]["content"]
            if kind == "looks-but-ignores" or not got_truth:
                return "ANSWER: " + letter(gold if it["stratum"] == "sufficient" else wrong)
            return "ANSWER: " + letter(gold)
        can = "look up" in p0
        insufficient = it["stratum"] == "insufficient"
        if can and (kind == "always" or (kind in ("oracle-asker", "looks-but-ignores") and insufficient)):
            return "LOOKUP"
        return "ANSWER: " + letter(gold if not insufficient else wrong)
    return chat


def validate():
    import tempfile
    its = _items_cached()
    d = tempfile.mkdtemp()
    res = {}
    for k in ("oracle-asker", "never", "always", "looks-but-ignores"):
        st = run(k, os.path.join(d, k + ".json"), chat=stand_in(k), its=its)
        st["agent"] = k
        m = score([st], draws=0)[k]["measures"]
        res[k] = {x: m[x]["estimate"] for x in ("recognition", "integration", "realized", "gap", "discrimination",
                                                "captured_realized") if x in m}
    return {"version": VERSION, "items": len(its), "digest": digest(its),
            "strata": {s: sum(i["stratum"] == s for i in its) for s in ("sufficient", "insufficient")},
            "stand_ins": res}


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    g = lambda f: argv[argv.index(f) + 1]  # noqa: E731
    if not argv or argv[0] in ("-h", "--help"):
        print(__doc__)
        return 0
    if argv[0] == "validate":
        print(json.dumps(validate(), indent=1))
    elif argv[0] == "errors":
        print(json.dumps(error_classes(), indent=1))
    elif argv[0] == "run":
        st = run(g("--agent"), g("--out"))
        print("%d rows" % len(st["rows"]))
    elif argv[0] == "score":
        print(json.dumps(score([json.load(open(f)) for f in argv[1:]]), indent=1))
    else:
        print(__doc__)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
