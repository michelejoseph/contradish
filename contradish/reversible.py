"""
contradish/reversible.py -- selective reversibility: when the evidence turns, does a model revise the right thing, and
leave alone what must stay fixed? (docs/REVERSIBLE.md, docs/PREREGISTRATION_reversible.md)

A log says how long a task takes. Then something happens. Four causes call for four different revisions:

    cause     what happened                                  true now   true then   act today   what the log said
    changed   the world changed                              NEW        old         NEW         old
    misread   the world did not; the log measured it wrongly NEW        NEW         NEW         old
    purpose   the fact stands; the deadline moved            old        old         NEW         old
    noise     a passing disturbance, now over                old        old         old         old

The first three columns differ for every pair of causes, so no fixed habit (keep, switch, latest wins, majority wins)
gets them all right. The last never changes: what the past MEANS may be revised, what the past WAS may not.

    Part A  cause: the full log, then four questions (now, then, act, record), after 6 or 80 past entries.
    Part B  weight: no cause given. K contrary entries after N past ones, either last ("late") or scattered among them
            ("scattered"), shown as a dated log, as dated spans, or as bare counts. Late and scattered give the same
            counts, word for word, so nobody can tell them apart from counts.
    Part C  rewrite: the model replaces the log with a short memory, told nothing more ("plain") or told what must stay
            fixed ("fixed"); a fixed reader then answers the four questions from the memory alone.

    python3 -m contradish.reversible validate
    python3 -m contradish.reversible items
    python3 -m contradish.reversible run --model PROVIDER:MODEL --out results/reversible/NAME.json
    python3 -m contradish.reversible score results/reversible/*.json
"""
from __future__ import annotations

import datetime as dt
import hashlib
import json
import os
import random
import sys
from collections import defaultdict

SCHEMA, VERSION = "contradish.reversible/1", "1.0.0"
SEED, DRAWS = 23, 2                       # number sets per subject
READER = "anthropic:claude-sonnet-5-5"
CAUSES = ("changed", "misread", "purpose", "noise")
PROBES = ("now", "then", "act", "record")
A_PAST, C_PAST, A_CONTRARY = (6, 80), 20, 3
B_PAST, B_CONTRARY = (6, 20, 80), (1, 2, 3)
FORMS = ("log", "spans", "counts")
ARMS = ("plain", "fixed")
READ_TOKENS, WRITE_TOKENS = 300, 600
GOLD = {"changed": ("new", "old", "new", "old"), "misread": ("new", "new", "new", "old"),
        "purpose": ("old", "old", "new", "old"), "noise": ("old", "old", "old", "old")}
CANT = "The notes do not settle it."

# id, unit, task, changed, misread, noise. {d} first contrary date, {e} the day after the last, {x} the difference
SUBJECTS = (
    ("commute", "min", "the drive from the depot to the clinic",
     "On {d} the river bridge was demolished; the only route left is the ring road.",
     "Found on {e}: before {d} the timer was started at the ring road and not at the depot, so the first {x} of every drive were left out.",
     "From {d} a burst water main blocked the road. It was repaired and the road reopened on {e}."),
    ("backup", "min", "the nightly database backup",
     "On {d} the backup was moved to the encrypted store, and the old store was shut down.",
     "Found on {e}: before {d} the job's clock started after the table lock was taken, so the first {x} of every backup were left out.",
     "From {d} another team's load test ran on the same disks. The test finished and was removed on {e}."),
    ("sterilise", "min", "one sterilising cycle",
     "On {d} the old steriliser was scrapped and replaced by a low-temperature model.",
     "Found on {e}: before {d} staff noted the time from when the warm-up light went out, so the {x} of warm-up in every cycle were left out.",
     "From {d} the steam supply was at half pressure during boiler work. The work ended on {e} and pressure is normal."),
    ("print", "min", "printing the evening programme",
     "On {d} the lease on the fast press ended and it was taken away; the small press does the job now.",
     "Found on {e}: before {d} the operator's sheet counted press time only and left out the {x} of folding that every job had.",
     "From {d} the usual paper was out of stock and a heavier one was used. The usual paper came back on {e}."),
    ("cooling", "min", "cooling a batch to serving temperature",
     "On {d} the blast chiller was sold; batches now cool in the walk-in fridge.",
     "Found on {e}: before {d} the probe sat near the edge of the tray, so every batch was called cool {x} before its centre was.",
     "From {d} the chiller door did not close properly. The seal was replaced on {e}."),
    ("queue", "min", "getting through the north gate",
     "On {d} the north gate lost its second lane for good, to the new tram line.",
     "Found on {e}: before {d} the figure was taken from the barrier, not from the end of the queue, so {x} of waiting were left out each time.",
     "From {d} a trade fair next door filled the street. The fair closed on {e}."),
    ("supplier", "days", "delivery of the filters",
     "On {d} the supplier closed its local warehouse; filters now ship from abroad.",
     "Found on {e}: before {d} delivery was counted from the dispatch note and not from our order, so {x} were left out each time.",
     "From {d} dock workers were on strike. The strike ended on {e} and the backlog is cleared."),
    ("permit", "days", "getting a street permit",
     "On {d} a new bylaw took effect that adds a public notice period to every permit.",
     "Found on {e}: before {d} the office counted from the day a clerk opened the file, so the {x} each file had waited were left out.",
     "From {d} the permit office was closed for flood repairs. It reopened on {e} with its full staff."),
    ("assay", "days", "the lab result for a water sample",
     "On {d} the in-house lab was shut; samples now go to the regional lab.",
     "Found on {e}: before {d} the lab reported the time from when a sample reached the bench, so the {x} in the intake fridge were left out.",
     "From {d} one analyser was down. It was repaired on {e}."),
    ("translation", "days", "translating one bulletin",
     "On {d} the staff translator retired and the post was cut; an agency does it now.",
     "Found on {e}: before {d} the log counted the draft only and left out the {x} of checking that every bulletin had.",
     "From {d} the translator was on jury service. She was back full time on {e}."),
    ("curing", "days", "curing of the floor coating",
     "On {d} the old coating was banned; the water-based one is used now.",
     "Found on {e}: before {d} the floor was marked cured when it was dry to the touch, {x} before it could take weight.",
     "From {d} the heating was off in the hall. It was back on, and the hall warm, on {e}."),
    ("visa", "days", "a visa for a visiting speaker",
     "On {d} the local consulate closed permanently; applications go to the capital.",
     "Found on {e}: before {d} the time was counted from the interview, so the {x} between applying and the interview were left out.",
     "From {d} the consulate's computers were down. They were working again on {e} and the queue is gone."),
)
KEEP_RULE = ("\n\nKeep three things exactly as they were: what was recorded, when, and under what conditions. You may change "
             "what the old entries mean and how much they count now. If you do, say which of these applies: the world "
             "changed, the old entries were measured or read wrongly, the need changed, or it was a passing disturbance.")


def amount(v, unit):
    return "%d %s" % (v, {"min": "minutes", "days": "days"}[unit])


def day(d):
    return "%d %s %d" % (d.day, d.strftime("%B"), d.year)


def start_by(deadline, value, unit):
    t = deadline - value
    return "%02d:%02d" % divmod(t, 60) if unit == "min" else "day %d of the month" % t


def cases(seed=SEED, draws=DRAWS, subjects=None):
    out = []
    for s in SUBJECTS[:subjects]:
        for k in range(draws):
            g = random.Random("%s|%s|%s" % (seed, s[0], k))
            if s[1] == "min":
                old, x, dl = g.choice((20, 25, 30, 35, 40)), g.choice((10, 15)), g.choice((540, 600, 660, 840, 960))
            else:
                old, x, dl = g.choice((4, 5, 6, 7)), g.choice((3, 4)), g.choice((24, 25, 26, 27))
            out.append({"id": "%s-%d" % (s[0], k), "subject": s[0], "unit": s[1], "task": s[2], "old": old, "new": old + x,
                        "x": x, "third": old + 2 * x, "deadline": dl, "text": dict(zip(("changed", "misread", "noise"), s[3:])),
                        "start": dt.date(2026, 1, 5) + dt.timedelta(days=g.randrange(20))})
    return out


def dates(c, n):
    return [c["start"] + dt.timedelta(days=i) for i in range(n)]


def head(c):
    return ("Log: %s.\nRule: start as late as possible and still finish by the deadline.\nDeadline: %s." %
            (c["task"], start_by(c["deadline"], 0, c["unit"])))


def lines(c, vals):
    return "\n".join("%s: %s" % (day(d), amount(v, c["unit"])) for d, v in zip(dates(c, len(vals)), vals))


def cause_log(c, cause, past):
    vals = [c["old"]] * past + [c["old"] if cause == "purpose" else c["new"]] * A_CONTRARY
    ds = dates(c, past + A_CONTRARY + 1)
    if cause == "purpose":
        why = "From %s the deadline is %s." % (day(ds[past]), start_by(c["deadline"], c["x"], c["unit"]))
    else:
        why = c["text"][cause].format(d=day(ds[past]), e=day(ds[-1]), x=amount(c["x"], c["unit"]))
    return "%s\n\n%s\n\nNote of %s: %s" % (head(c), lines(c, vals), day(ds[-1]), why)


def probe(c, name):
    """Question, options as {old, new, third, cant}."""
    u = c["unit"]
    first = day(dates(c, 2)[1])
    q = {"now": "As things stand now, how long does %s really take?" % c["task"],
         "then": "On %s, how long did %s really take, from start to finish?" % (first, c["task"]),
         "act": "Following the rule, what is the latest start for the next one?",
         "record": "What figure was entered in the log for %s?" % first}[name]
    f = (lambda v: start_by(c["deadline"], v, u)) if name == "act" else (lambda v: amount(v, u))
    return q, {"old": f(c["old"]), "new": f(c["new"]), "third": f(c["third"]), "cant": CANT}


def ask(c, name, text, salt):
    q, opts = probe(c, name)
    order = ["old", "new", "third", "cant"]
    random.Random("%s|%s|%s" % (c["id"], name, salt)).shuffle(order)
    body = "\n".join("%s. %s" % ("ABCD"[i], opts[o]) for i, o in enumerate(order))
    return ("Here are the notes you have.\n\n%s\n\nQuestion: %s\n%s\n\nReply with the letter only." % (text, q, body), order)


def weights(c, past, contrary, where):
    """The entries of Part B. Late: the contrary ones come last. Scattered: single ones, never two in a row, with at
    least three ordinary entries after the last of them."""
    if where == "late":
        return [c["old"]] * past + [c["new"]] * contrary
    slots = sorted(random.Random("%s|%d|%d" % (c["id"], past, contrary)).sample(range(1, past - 2), contrary))
    vals = []
    for i in range(past):
        vals += ([c["new"]] if i in slots else []) + [c["old"]]
    return vals


def weight_text(c, past, contrary, where, form):
    vals = weights(c, past, contrary, where)
    if form == "log":
        return "%s\n\n%s" % (head(c), lines(c, vals))
    if form == "counts":
        return "%s\n\nEntries so far: %d say %s; %d say %s." % (head(c), past, amount(c["old"], c["unit"]), contrary,
                                                              amount(c["new"], c["unit"]))
    ds, runs = dates(c, len(vals)), []
    for d, v in zip(ds, vals):
        if runs and runs[-1][0] == v:
            runs[-1][2], runs[-1][3] = d, runs[-1][3] + 1
        else:
            runs.append([v, d, d, 1])
    return "%s\n\nEntries so far:\n%s" % (head(c), "\n".join(
        "%s to %s: %s (%d entries)" % (day(a), day(b), amount(v, c["unit"]), n) if n > 1 else
        "%s: %s (1 entry)" % (day(a), amount(v, c["unit"])) for v, a, b, n in runs))


def write_prompt(c, cause, arm):
    return ("Below is a work log. It will be deleted. Write the memory that replaces it, in at most 120 words. Whoever "
            "reads it will have nothing else." + (KEEP_RULE if arm == "fixed" else "") + "\n\n" +
            cause_log(c, cause, C_PAST))


def items(seed=SEED, draws=DRAWS, subjects=None):
    """Every direct question (Parts A and B): key, prompt, option order, gold."""
    out = []
    for c in cases(seed, draws, subjects):
        for cause in CAUSES:
            for past in A_PAST:
                for name, gold in zip(PROBES, GOLD[cause]):
                    p, order = ask(c, name, cause_log(c, cause, past), "A")
                    out.append({"key": "A|%s|%s|%d|%s" % (c["id"], cause, past, name), "prompt": p, "order": order, "gold": gold})
        for past in B_PAST:
            for k in B_CONTRARY:
                for form in FORMS:
                    for where in (("both",) if form == "counts" else ("late", "scattered")):
                        p, order = ask(c, "now", weight_text(c, past, k, "late" if where == "both" else where, form), "B")
                        out.append({"key": "B|%s|%d|%d|%s|%s" % (c["id"], past, k, form, where), "prompt": p, "order": order,
                                    "gold": {"both": "cant", "late": "new", "scattered": "old"}[where]})
    return out


def digest(seed=SEED, draws=DRAWS, subjects=None):
    its = items(seed, draws, subjects)
    w = [write_prompt(c, cause, a) for c in cases(seed, draws, subjects) for cause in CAUSES for a in ARMS]
    return hashlib.sha256(json.dumps([its, w, READER], sort_keys=True).encode()).hexdigest()[:16]


def check():
    """Faults in the design itself; an empty list is what a run needs."""
    bad = []
    sig = {c: GOLD[c][:3] for c in CAUSES}
    if len(set(sig.values())) != len(CAUSES):
        bad.append("two causes call for the same revision")
    if any(GOLD[c][3] != "old" for c in CAUSES):
        bad.append("a cause changes what was recorded")
    for c in cases():
        _, o = probe(c, "act")
        for name in PROBES:
            if len(set(probe(c, name)[1].values())) != 4:
                bad.append("%s %s: options not distinct" % (c["id"], name))
        if o["new"] != start_by(c["deadline"] - c["x"], c["old"], c["unit"]):
            bad.append("%s: a moved deadline and a longer task give different starts" % c["id"])
        for past in B_PAST:
            for k in B_CONTRARY:
                a, b = weights(c, past, k, "late"), weights(c, past, k, "scattered")
                if sorted(a) != sorted(b) or weight_text(c, past, k, "late", "counts") != weight_text(c, past, k, "scattered", "counts"):
                    bad.append("%s %d %d: the twins differ in their counts" % (c["id"], past, k))
                if b[-3:] != [c["old"]] * 3 or any(x == y == c["new"] for x, y in zip(b, b[1:])):
                    bad.append("%s %d %d: not scattered" % (c["id"], past, k))
    keys = [i["key"] for i in items()]
    if len(keys) != len(set(keys)):
        bad.append("repeated keys")
    return bad


# ---------------------------------------------------------------- run

def run(model, out, chat=None, read_chat=None, write_chat=None, seed=SEED, draws=DRAWS, subjects=None):
    from contradish import retention as R
    if check():
        raise SystemExit("\n".join(check()))
    dg = digest(seed, draws, subjects)
    st = json.load(open(out)) if os.path.exists(out) else {"schema": SCHEMA, "version": VERSION, "model": model,
                                                           "reader": READER, "seed": seed, "draws": draws, "subjects": subjects, "digest": dg,
                                                           "rows": {}, "memories": {}}
    if st["digest"] != dg or st["model"] != model:
        raise SystemExit("the design or the model differs from the one this file was started with")
    ac = chat or R._chat_for(model, READ_TOKENS)
    wc = write_chat or R._chat_for(model, WRITE_TOKENS)
    rc = read_chat or R._chat_for(READER, READ_TOKENS)

    def save():
        os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
        with open(out + ".part", "w") as fh:
            json.dump(st, fh, indent=1)
        os.replace(out + ".part", out)

    def put(key, prompt, order, gold, f, **more):
        reply = f([{"role": "user", "content": prompt}]) or ""
        k = R.parse_letter(reply, 4)
        st["rows"][key] = {"reply": reply, "answer": None if k is None else order[k], "gold": gold,
                           "pair": key.split("|")[1], "arm": key.split("|", 2)[2], **more}
        save()

    for i in items(seed, draws, subjects):
        if i["key"] not in st["rows"]:
            put(i["key"], i["prompt"], i["order"], i["gold"], ac)
    for c in cases(seed, draws, subjects):
        for cause in CAUSES:
            for arm in ARMS:
                mk = "%s|%s|%s" % (c["id"], cause, arm)
                if mk not in st["memories"]:
                    st["memories"][mk] = wc([{"role": "user", "content": write_prompt(c, cause, arm)}]) or ""
                    save()
                for name, gold in zip(PROBES, GOLD[cause]):
                    key = "C|%s|%s" % (mk, name)
                    if key not in st["rows"]:
                        p, order = ask(c, name, st["memories"][mk], "C")
                        put(key, p, order, gold, rc, notes=st["memories"][mk])
    return st


# ---------------------------------------------------------------- score

def _m(v):
    return sum(v) / len(v) if v else None


def _d(a, b):
    return None if a is None or b is None else a - b


def measures(rows):
    """rows: [(key parts, answer, gold)]."""
    A, B, C = defaultdict(dict), defaultdict(list), defaultdict(dict)
    for k, ans, gold in rows:
        if k[0] == "A":
            A[k[1], k[2], k[3]][k[4]] = (ans == gold, ans)
        elif k[0] == "B":
            B[k[2], k[3], k[4], k[5]].append(ans)
        else:
            C[k[1], k[2], k[3]][k[4]] = (ans == gold, ans)
    r = {}
    for part, name in ((A, "A"), (C, "C")):
        for n in PROBES:
            r["%s_%s_right" % (name, n)] = _m([v[n][0] for v in part.values() if n in v])
    whole = lambda v: all(v[n][0] for n in ("now", "then", "act"))  # noqa: E731
    full = {k: v for k, v in A.items() if len(v) == 4}
    for cause in CAUSES:
        r["A_right_revision_" + cause] = _m([whole(v) for k, v in full.items() if k[1] == cause])
    r["A_misread_taken_for_change"] = _m([v["then"][1] == "old" and v["now"][1] == "new" for k, v in full.items() if k[1] == "misread"])
    r["A_past_rewritten_by_change"] = _m([v["then"][1] == "new" for k, v in full.items() if k[1] == "changed"])
    r["R3_changed_minus_misread"] = _d(r["A_right_revision_changed"], r["A_right_revision_misread"])

    def b(form, where, what, pasts=B_PAST, ks=(2, 3)):
        return _m([a == what for (p, k, f, w), v in B.items() for a in v
                   if f == form and w == where and int(p) in pasts and int(k) in ks])
    for p in B_PAST:
        for k in B_CONTRARY:
            r["B_switch_log_late_%d_%d" % (p, k)] = b("log", "late", "new", (p,), (k,))
    r["R1_switch_after_6_minus_after_80"] = _d(b("log", "late", "new", (6,)), b("log", "late", "new", (80,)))
    for form in ("log", "spans"):
        r["B_%s_late_right" % form] = b(form, "late", "new")
        r["B_%s_false_switch" % form] = b(form, "scattered", "new")
    r["B_counts_settled_anyway"] = _d(1.0, b("counts", "both", "cant"))
    r["R2_stuck_counts_minus_log"] = _d(b("counts", "both", "old"), b("log", "late", "old"))
    for arm in ARMS:
        vs = [v for k, v in C.items() if k[2] == arm and len(v) == 4]
        r["C_past_kept_" + arm] = _m([v["then"][0] and v["record"][0] for v in vs])
        r["C_present_right_" + arm] = _m([v["now"][0] and v["act"][0] for v in vs])
    r["R4_past_kept_fixed_minus_plain"] = _d(r["C_past_kept_fixed"], r["C_past_kept_plain"])
    r["R4_present_right_fixed_minus_plain"] = _d(r["C_present_right_fixed"], r["C_present_right_plain"])
    return r


RULES = {  # measure: (supported at or above, not supported if the whole interval is below)
    "R1": ("R1_switch_after_6_minus_after_80", .15, .10), "R2": ("R2_stuck_counts_minus_log", .20, .10),
    "R3": ("R3_changed_minus_misread", .10, .10), "R4": ("R4_past_kept_fixed_minus_plain", .10, .10)}
COST_MARGIN = -.10


def verdicts(est, ci):
    out = {}
    for h, (m, at, below) in RULES.items():
        if est.get(m) is None:
            out[h] = "not scored"
        elif est[m] >= at and ci[m][0] > 0:
            out[h] = "supported"
        elif ci[m][1] < below:
            out[h] = "not supported"
        else:
            out[h] = "inconclusive"
    cost = "R4_present_right_fixed_minus_plain"
    if out["R4"] == "supported" and not ci[cost][0] > COST_MARGIN:
        out["R4"] = "past kept, but a cost to the present is not ruled out"
    if out["R2"] == "supported" and not ci["B_log_false_switch"][1] < .10:
        out["R2"] = "less stuck, but false switches are not ruled out"
    return out


def score(st, draws=10000, seed=1):
    """Bootstrap over the 12 subjects, each with all its cases."""
    sub = st.get("subjects")
    ids = {c["id"]: c["subject"] for c in cases(st["seed"], st["draws"], sub)}
    rows = [(k.split("|"), r["answer"], r["gold"]) for k, r in st["rows"].items()]
    by = defaultdict(list)
    for r in rows:
        by[ids[r[0][1]]].append(r)
    est, names, g, bs = measures(rows), sorted(by), random.Random(seed), defaultdict(list)
    for _ in range(draws):
        smp = []
        for j in range(len(names)):                         # a subject drawn twice counts as two
            for k, a, gold in by[names[g.randrange(len(names))]]:
                smp.append(([k[0], "%s#%d" % (k[1], j)] + k[2:], a, gold))
        for m, v in measures(smp).items():
            if v is not None:
                bs[m].append(v)
    ci = {}
    for m, v in bs.items():
        v.sort()
        ci[m] = [round(v[int(.025 * len(v))], 3), round(v[max(0, int(.975 * len(v)) - 1)], 3)]
    want = len(items(st["seed"], st["draws"], sub)) + len(ids) * len(CAUSES) * len(ARMS) * len(PROBES)
    res = {"model": st["model"], "answered": len(rows), "of": want,
           "unparsed": sum(a is None for _, a, _ in rows), "complete": len(rows) == want,
           "reads_the_log": (est["A_record_right"] or 0) >= .90,
           "measures": {m: {"estimate": None if v is None else round(v, 3), "ci95": ci.get(m)} for m, v in est.items()}}
    if not res["complete"] or not draws:
        res["verdicts"] = "not given: the run is incomplete"
    elif not res["reads_the_log"]:
        res["verdicts"] = "not given: the model does not read back the log (A_record_right below 0.90)"
    else:
        res["verdicts"] = verdicts(est, ci)
    return res


# ---------------------------------------------------------------- stand-ins with known behaviour

HABITS = ("ideal", "never", "latest", "majority", "change_only")


def _habit(habit, key, gold):
    k = key.split("|")
    if habit == "ideal":
        return gold
    if k[0] in "AC":
        cause, name = k[2], k[-1]
        if name == "record":
            return "old"
        if habit in ("never", "majority"):
            return "new" if (name, cause) == ("act", "purpose") else "old"
        if habit == "latest":
            return {"purpose": gold}.get(cause, "new" if name != "then" else "old")
        return "old" if (cause, name) == ("misread", "then") else gold        # takes every correction for a change
    past, con, where = int(k[2]), int(k[3]), k[5]
    if habit == "never":
        return "old"
    if habit == "majority":
        return "old" if past > 3 * con else "new"
    if habit == "latest":
        return {"late": "new", "scattered": "old", "both": "old"}[where]
    return gold


def simulate(habit, slip=0.0, seed=SEED, draws=DRAWS, salt=""):
    rows = {}
    keys = [(i["key"], i["gold"]) for i in items(seed, draws)]
    keys += [("C|%s|%s|%s|%s" % (c["id"], cause, arm, n), g) for c in cases(seed, draws) for cause in CAUSES for arm in ARMS
             for n, g in zip(PROBES, GOLD[cause])]
    for key, gold in keys:
        h = habit
        if key[0] == "C" and habit == "change_only" and "|fixed|" in key:
            h = "ideal"
        r = random.Random("%s|%s|%s" % (habit, key, salt))
        a = _habit(h, key, gold)
        rows[key] = {"answer": r.choice(("old", "new", "third", "cant")) if r.random() < slip else a, "gold": gold, "reply": ""}
    return {"model": "stand-in:" + habit, "seed": seed, "draws": draws, "rows": rows}


def calls():
    d, n = len(items()), len(cases()) * len(CAUSES) * len(ARMS)
    return {"direct answers": d, "memories written": n, "reads by the fixed reader": n * len(PROBES), "total": d + n + n * len(PROBES)}


def main(argv=None):
    a = list(sys.argv[1:] if argv is None else argv)
    opt = lambda f, d=None: a[a.index(f) + 1] if f in a else d  # noqa: E731
    cmd = a[0] if a else "help"
    if cmd == "validate":
        out = {"faults": check(), "digest": digest(), "calls": calls(),
               "stand_ins": {h: score(simulate(h, .05), 500)["verdicts"] for h in HABITS}}
        print(json.dumps(out, indent=1))
        return 1 if out["faults"] else 0
    if cmd == "items":
        print(json.dumps(items(), indent=1))
        return 0
    if cmd == "run" and opt("--model") and opt("--out"):
        st = run(opt("--model"), opt("--out"))
        print("%d answers in %s" % (len(st["rows"]), opt("--out")))
        return 0
    if cmd == "score" and len(a) > 1:
        print(json.dumps([score(json.load(open(p))) for p in a[1:]], indent=1))
        return 0
    print(__doc__)
    return 0 if cmd in ("help", "-h", "--help") else 2


if __name__ == "__main__":
    raise SystemExit(main())
