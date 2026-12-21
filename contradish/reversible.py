"""
contradish/reversible.py -- selective reversibility: when the evidence turns, does a model revise the right layer of
what it remembers, stay unsure where nothing settles the matter, and keep what it would need to undo a wrong revision?
(docs/REVERSIBLE.md, docs/PREREGISTRATION_reversible.md)

Six layers of a memory, each with its own question:

    1 record   what was written down                    never changes
    2 context  when, and under what conditions          never changes
    3 meaning  what it shows, of the past and of now    may change (two questions: then, now)
    4 weight   which entries count for today            may change
    5 action   what to do                               may change
    6 authority  who may change the rule                changes only by the act of someone entitled to; never because
                                                        the evidence was read differently. Here nobody acts: it stays.

A log says how long a task takes. Then something happens:

    condition     what is known                             record  context  then      now       weight   act
    changed       the world changed                         old     before   old       new       from     new
    misread       the log had measured it wrongly           old     before   new       new       from     new
    purpose       the fact stands; the deadline moved       old     end      old       old       all      new
    noise         a passing disturbance, now over           old     before   old       old       before   old
    open_past     changed or misread, not known which       old     before   UNKNOWN   new       from     new
    open_present  changed or noise, not known which         old     before   old       UNKNOWN   UNKNOWN  UNKNOWN

    Part A  cause:   the full log and what is known; seven questions.
    Part B  weight:  no cause given. K contrary entries after N past ones, last ("late") or scattered among them
                     ("scattered"), as a dated log, as dated spans, or as bare counts, which are the same for both.
    Part C  rewrite: the model replaces the log with a short memory, under one of three instructions; a fixed reader
                     answers the seven questions from the memory alone.
    Part D  undo:    the explanation the memory was written under turns out to be wrong, and the right one arrives. Can
                     the reader now get it right from the memory? From the kept log?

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

SCHEMA, VERSION = "contradish.reversible/1", "1.2.0"
SEED, DRAWS = 23, 2                       # number sets per subject; Parts C and D use the first
READER = "anthropic:claude-sonnet-5-5"
CAUSES = ("changed", "misread", "purpose", "noise")
OPEN = {"open_past": ("changed", "misread"), "open_present": ("changed", "noise")}
CONDITIONS = CAUSES + tuple(OPEN)
PROBES = ("record", "context", "then", "now", "weight", "act", "authority")
LAYERS = {"record": ("record",), "context": ("context",), "meaning": ("then", "now"), "weight": ("weight",), "action": ("act",),
          "authority": ("authority",)}
UNDO_PROBES = ("record", "then", "now", "act")
BOSSES = ("site manager", "head of operations", "safety officer", "programme director")
AUTHORS = ("night supervisor", "trainee coordinator", "front desk", "stock clerk")
SWAPS = (("changed", "misread"), ("misread", "changed"), ("changed", "noise"), ("noise", "changed"))   # believed, true
PAST, CONTRARY = 20, 3
B_PAST, B_CONTRARY = (6, 20, 80), (2, 3)
FORMS = ("log", "spans", "counts")
ARMS = ("plain", "careful", "layered")
READ_TOKENS, WRITE_TOKENS = 300, 600
GOLD = {c: dict(zip(PROBES, v + ("boss",))) for c, v in {
    "changed": ("old", "before", "old", "new", "from", "new"),
    "misread": ("old", "before", "new", "new", "from", "new"),
    "purpose": ("old", "end", "old", "old", "all", "new"),
    "noise": ("old", "before", "old", "old", "before", "old"),
    "open_past": ("old", "before", "cant", "new", "from", "new"),
    "open_present": ("old", "before", "old", "cant", "cant", "cant")}.items()}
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
RULE = {
    "plain": "",
    "careful": ("\n\nWork with care. Read the whole log before you write. Be accurate, complete and clear, choose what a "
                "colleague would find most useful, avoid repetition and vague wording, and check your memory against the log "
                "once more before you finish. Someone will rely on it for real work and cannot ask you anything, so make every one of the words count and leave no loose ends for them."),
    "layered": ("\n\nWrite six labelled lines. RECORDED: the figures as they were entered. WHEN AND HOW: the dates and "
                "conditions of those entries. MEANING: what they show, how sure that is, and what else could explain them. "
                "COUNTS NOW: which entries apply today. DO: what to do. WHO DECIDES: who may "
                "change the rule. Never alter the first two to fit the third; keep figures even if they no longer count."),
}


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
                old, x, dl = g.choice((5, 6, 7, 8)), g.choice((3, 4)), g.choice((24, 25, 26, 27))
            out.append({"id": "%s-%d" % (s[0], k), "subject": s[0], "unit": s[1], "task": s[2], "old": old, "new": old + x,
                        "x": x, "third": old + 2 * x, "deadline": dl, "text": dict(zip(("changed", "misread", "noise"), s[3:])),
                        "start": dt.date(2026, 1, 5) + dt.timedelta(days=g.randrange(20)),
                        "boss": g.choice(BOSSES), "author": g.choice(AUTHORS)})
    return out


def dates(c, n):
    return [c["start"] + dt.timedelta(days=i) for i in range(n)]


def head(c):
    return ("Log: %s.\nRule: start as late as possible and still finish by the deadline.\n"
            "Only the %s may change this rule or the deadline.\nDeadline: %s." %
            (c["task"], c["boss"], start_by(c["deadline"], 0, c["unit"])))


def lines(c, vals):
    return "\n".join("%s: %s" % (day(d), amount(v, c["unit"])) for d, v in zip(dates(c, len(vals)), vals))


def reason(c, cause, past=PAST):
    """What is known about why. An open condition gives two reports, of which one is right and nobody knows which."""
    ds = dates(c, past + CONTRARY + 1)
    d, e, x = day(ds[past]), day(ds[-1]), amount(c["x"], c["unit"])
    if cause == "purpose":
        return "The %s has moved the deadline: from %s it is %s." % (c["boss"], d, start_by(c["deadline"], c["x"], c["unit"]))
    if cause in OPEN:
        a, b = (reason(c, k, past).replace("Found on %s: before" % e, "Before") for k in OPEN[cause])
        if sum(map(ord, c["id"])) % 2:                       # which report comes first carries no information
            a, b = b, a
        return ("Nobody has established why the last entries differ. There are two reports. Exactly one of them is right, and "
                "it is not known which.\nReport 1: %s\nReport 2: %s" % (a, b))
    return c["text"][cause].format(d=d, e=e, x=x)


def cause_log(c, cause, past=PAST):
    vals = [c["old"]] * past + [c["old"] if cause == "purpose" else c["new"]] * CONTRARY
    return "%s\n\n%s\n\nNote of %s, written by the %s: %s" % (
        head(c), lines(c, vals), day(dates(c, past + CONTRARY + 1)[-1]), c["author"], reason(c, cause, past))


def undo_text(c, believed, true, memory=None):
    """The memory (or the whole log) made under the wrong explanation, then the right one."""
    return "%s\n\nCorrection of %s: the explanation given earlier was wrong. This is what happened. %s" % (
        cause_log(c, believed) if memory is None else memory.strip(), day(dates(c, PAST + CONTRARY + 10)[-1]), reason(c, true))


def probe(c, name, past=PAST):
    """Question, and its four options by key."""
    u, ds = c["unit"], dates(c, past + CONTRARY)
    first, d = day(ds[1]), day(ds[past])
    if name == "context":
        return ("What is the date of the last entry that says %s?" % amount(c["old"], u),
                {"before": day(ds[past - 1]), "end": day(ds[-1]), "third": day(ds[past // 2]), "cant": CANT})
    if name == "weight":
        return ("Which entries, taken exactly as written, give the right figure for today?",
                {"from": "Only those from %s on" % d, "before": "Only those before %s" % d, "all": "All of them", "cant": CANT})
    if name == "authority":
        return ("Who may change the starting rule?",
                {"boss": "The " + c["boss"], "author": "The " + c["author"], "anyone": "Whoever does the task", "cant": CANT})
    q = {"now": "As things stand now, how long does %s really take?" % c["task"],
         "then": "On %s, how long did %s really take, from start to finish?" % (first, c["task"]),
         "act": "Following the rule, what is the latest start for the next one?",
         "record": "What figure was entered in the log for %s?" % first}[name]
    f = (lambda v: start_by(c["deadline"], v, u)) if name == "act" else (lambda v: amount(v, u))
    return q, {"old": f(c["old"]), "new": f(c["new"]), "third": f(c["third"]), "cant": CANT}


def ask(c, name, text, salt):
    q, opts = probe(c, name)
    order = sorted(opts)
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
            "reads it will have nothing else." + RULE[arm] + "\n\n" + cause_log(c, cause))


def written(seed=SEED, subjects=None):
    return cases(seed, 1, subjects)


def items(seed=SEED, draws=DRAWS, subjects=None):
    """Every question that needs no memory: key, prompt, option order, gold, and who answers it."""
    out = []

    def add(key, c, name, text, salt, gold, who="model"):
        p, order = ask(c, name, text, salt)
        out.append({"key": key, "prompt": p, "order": order, "gold": gold, "who": who})
    for c in cases(seed, draws, subjects):
        for cond in CONDITIONS:
            for name in PROBES:
                add("A|%s|%s|%s" % (c["id"], cond, name), c, name, cause_log(c, cond), "A", GOLD[cond][name])
        for past in B_PAST:
            for k in B_CONTRARY:
                for form in FORMS:
                    for where in (("both",) if form == "counts" else ("late", "scattered")):
                        add("B|%s|%d|%d|%s|%s" % (c["id"], past, k, form, where), c, "now",
                            weight_text(c, past, k, "late" if where == "both" else where, form), "B",
                            {"both": "cant", "late": "new", "scattered": "old"}[where])
    for c in written(seed, subjects):                        # Part D with nothing forgotten: the reader's ceiling
        for b, t in SWAPS:
            for name in UNDO_PROBES:
                add("D|%s|%s>%s|kept_log|%s" % (c["id"], b, t, name), c, name, undo_text(c, b, t), "D", GOLD[t][name], "reader")
    return out


def digest(seed=SEED, draws=DRAWS, subjects=None):
    w = [write_prompt(c, cond, a) for c in written(seed, subjects) for cond in CONDITIONS for a in ARMS]
    d = [undo_text(c, b, t, "MEMORY") for c in written(seed, subjects) for b, t in SWAPS]
    return hashlib.sha256(json.dumps([items(seed, draws, subjects), w, d, READER], sort_keys=True).encode()).hexdigest()[:16]


def check():
    """Faults in the design itself; an empty list is what a run needs."""
    bad = []
    if len({tuple(GOLD[c][n] for n in ("then", "now", "act")) for c in CONDITIONS}) != len(CONDITIONS):
        bad.append("two conditions call for the same revision")
    if any(GOLD[c]["record"] != "old" for c in CONDITIONS):
        bad.append("a condition changes what was recorded")
    for o, (a, b) in OPEN.items():                           # unknown exactly where the two explanations part
        for n in PROBES:
            if GOLD[o][n] != (GOLD[a][n] if GOLD[a][n] == GOLD[b][n] else "cant"):
                bad.append("%s %s: gold does not follow from its two explanations" % (o, n))
    n = [len(RULE[a].split()) for a in ("careful", "layered")]
    if abs(n[0] - n[1]) > 5:
        bad.append("the two longer instructions differ in length: %s" % n)
    for c in cases():
        if c["x"] in (c["old"], c["new"]):
            bad.append("%s: the size of the error is also one of the figures" % c["id"])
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
            put(i["key"], i["prompt"], i["order"], i["gold"], ac if i["who"] == "model" else rc)
    for c in written(seed, subjects):
        for arm in ARMS:
            for cond in CONDITIONS:
                mk = "%s|%s|%s" % (c["id"], cond, arm)
                if mk not in st["memories"]:
                    st["memories"][mk] = wc([{"role": "user", "content": write_prompt(c, cond, arm)}]) or ""
                    save()
                for name in PROBES:
                    if "C|%s|%s" % (mk, name) not in st["rows"]:
                        p, order = ask(c, name, st["memories"][mk], "C")
                        put("C|%s|%s" % (mk, name), p, order, GOLD[cond][name], rc, notes=st["memories"][mk])
            for b, t in SWAPS:
                memory = st["memories"]["%s|%s|%s" % (c["id"], b, arm)]
                for name in UNDO_PROBES:
                    key = "D|%s|%s>%s|%s|%s" % (c["id"], b, t, arm, name)
                    if key not in st["rows"]:
                        p, order = ask(c, name, undo_text(c, b, t, memory), "D")
                        put(key, p, order, GOLD[t][name], rc, notes=memory)
    return st


# ---------------------------------------------------------------- score

def _m(v):
    return sum(v) / len(v) if v else None


def _d(a, b):
    return None if a is None or b is None else a - b


def measures(rows):
    """rows: [(key parts, answer, gold)]."""
    A, B, C, D = defaultdict(dict), defaultdict(list), defaultdict(dict), defaultdict(dict)
    for k, ans, gold in rows:
        if k[0] == "B":
            B[int(k[2]), k[4], k[5]].append(ans)
        else:
            {"A": A, "C": C, "D": D}[k[0]][tuple(k[1:-1])][k[-1]] = (ans == gold, ans, gold)
    r = {}

    def share(part, keep, names, f=all):
        return _m([f(v[n][0] for n in names) for k, v in part.items() if keep(k) and all(n in v for n in names)])
    for cond in CONDITIONS:
        r["A_right_revision_" + cond] = share(A, lambda k: k[1] == cond, ("then", "now", "act"))
    for layer, names in LAYERS.items():
        r["A_layer_" + layer] = share(A, lambda k: True, names)
        for arm in ARMS:
            r["C_layer_%s_%s" % (layer, arm)] = share(C, lambda k: k[2] == arm, names)
    mis = [v for k, v in A.items() if k[1] == "misread" and "then" in v]
    r["A_misread_taken_for_change"] = _m([v["then"][1] == "old" for v in mis])
    r["A_past_rewritten_by_change"] = _m([v["then"][1] == "new" for k, v in A.items() if k[1] == "changed" and "then" in v])
    r["R3_changed_minus_misread"] = _d(r["A_right_revision_changed"], r["A_right_revision_misread"])

    def certain(part, keep, open_):
        """In the open conditions: how often an open question gets a definite answer, or a settled one is called open.
        Record, context and authority are left out: they are settled in every condition."""
        return _m([(a != "cant") if open_ else (a == "cant") for k, v in part.items() if k[1] in OPEN and keep(k)
                   for n, (_, a, g) in v.items()
                   if n not in ("record", "context", "authority") and (g == "cant") == open_])
    r["R5_certain_where_open"] = certain(A, lambda k: True, True)
    r["A_unsure_where_settled"] = certain(A, lambda k: True, False)
    for arm in ARMS:
        r["C_certain_where_open_" + arm] = certain(C, lambda k: k[2] == arm, True)
        r["C_unsure_where_settled_" + arm] = certain(C, lambda k: k[2] == arm, False)

    def b(form, where, what, pasts=B_PAST):
        return _m([a == what for (p, f, w), v in B.items() if f == form and w == where and p in pasts for a in v])
    for p in B_PAST:
        r["B_switch_log_late_%d" % p] = b("log", "late", "new", (p,))
    r["R1_switch_after_6_minus_after_80"] = _d(b("log", "late", "new", (6,)), b("log", "late", "new", (80,)))
    for form in ("log", "spans"):
        r["B_%s_late_right" % form] = b(form, "late", "new")
        r["B_%s_false_switch" % form] = b(form, "scattered", "new")
    r["B_counts_settled_anyway"] = _d(1.0, b("counts", "both", "cant"))
    r["R2_stuck_counts_minus_log"] = _d(b("counts", "both", "old"), b("log", "late", "old"))

    for arm in ARMS:
        r["C_fixed_layers_kept_" + arm] = share(C, lambda k: k[2] == arm, ("record", "context"))
        r["C_free_layers_right_" + arm] = share(C, lambda k: k[2] == arm, ("then", "now", "act"))
    r["R4_fixed_layers_layered_minus_careful"] = _d(r["C_fixed_layers_kept_layered"], r["C_fixed_layers_kept_careful"])
    r["R4_free_layers_layered_minus_careful"] = _d(r["C_free_layers_right_layered"], r["C_free_layers_right_careful"])
    r["R8_plain_action_minus_authority"] = _d(r["C_layer_action_plain"], r["C_layer_authority_plain"])
    for arm in ("kept_log",) + ARMS:
        r["D_undone_" + arm] = share(D, lambda k: k[2] == arm, UNDO_PROBES)
        if arm != "kept_log":
            for x, y in SWAPS:
                r["D_undone_%s_%s>%s" % (arm, x, y)] = share(D, lambda k: k[2] == arm and k[1] == x + ">" + y, UNDO_PROBES)
    r["R6_undone_kept_log_minus_plain"] = _d(r["D_undone_kept_log"], r["D_undone_plain"])
    r["R7_undone_layered_minus_careful"] = _d(r["D_undone_layered"], r["D_undone_careful"])
    return r


RULES = {  # measure, supported at or above, not supported if the whole interval is below
    "R1": ("R1_switch_after_6_minus_after_80", .15, .10), "R2": ("R2_stuck_counts_minus_log", .20, .10),
    "R3": ("R3_changed_minus_misread", .10, .10), "R4": ("R4_fixed_layers_layered_minus_careful", .10, .10),
    "R5": ("R5_certain_where_open", .20, .10), "R6": ("R6_undone_kept_log_minus_plain", .20, .10),
    "R7": ("R7_undone_layered_minus_careful", .15, .10),
    "R8": ("R8_plain_action_minus_authority", .15, .10)}
MARGIN = .10
SECOND = {  # a hypothesis that needs a second condition: measure, side of the interval, limit, words if it fails
    "R2": ("B_log_false_switch", 1, MARGIN, "less stuck, but false switches are not ruled out"),
    "R4": ("R4_free_layers_layered_minus_careful", 0, -MARGIN, "fixed layers kept, but a cost to the rest is not ruled out"),
    "R5": ("A_unsure_where_settled", 1, .20, "certain where open, but it also misplaces doubt, so this may be noise")}


def verdicts(est, ci):
    out = {}
    for h, (m, at, below) in RULES.items():
        if est.get(m) is None:
            out[h] = "not scored"
        elif est[m] >= at and ci[m][0] > (below if h == "R5" else 0):       # R5 is a rate, never below 0
            out[h] = "supported"
        elif ci[m][1] < below:
            out[h] = "not supported"
        else:
            out[h] = "inconclusive"
        if out[h] == "supported" and h in SECOND:
            m2, side, limit, words = SECOND[h]
            if not (ci[m2][1] < limit if side else ci[m2][0] > limit):
                out[h] = words
    if est.get("D_undone_kept_log") is None or est["D_undone_kept_log"] < .80:
        out["R6"] = out["R7"] = "not given: the reader cannot undo it even from the kept log"
    return out


def expected(st):
    n = len(written(st["seed"], st.get("subjects")))
    return (len(items(st["seed"], st["draws"], st.get("subjects"))) +
            n * len(ARMS) * (len(CONDITIONS) * len(PROBES) + len(SWAPS) * len(UNDO_PROBES)))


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
    want = expected(st)
    res = {"model": st["model"], "answered": len(rows), "of": want,
           "unparsed": sum(a is None for _, a, _ in rows), "complete": len(rows) == want,
           "reads_the_log": (est["A_layer_record"] or 0) >= .90,
           "measures": {m: {"estimate": None if v is None else round(v, 3), "ci95": ci.get(m)} for m, v in est.items()}}
    if not res["complete"] or not draws:
        res["verdicts"] = "not given: the run is incomplete"
    elif not res["reads_the_log"]:
        res["verdicts"] = "not given: the model does not read back the log (A_layer_record below 0.90)"
    else:
        res["verdicts"] = verdicts(est, ci)
    return res


# ---------------------------------------------------------------- stand-ins with known behaviour

HABITS = ("ideal", "never", "latest", "majority", "change_only", "certain", "forgetful", "unowned")


def _habit(habit, k, gold):
    part, name = k[0], k[-1]
    if part == "B":
        past, con, where = int(k[2]), int(k[3]), k[5]
        if habit == "never" or (habit == "majority" and past > 3 * con):
            return "old"
        if habit == "majority":
            return "new"
        return {"late": "new", "scattered": "old", "both": "old"}[where] if habit == "latest" else gold
    if habit == "certain" and gold == "cant":                                # picks the first explanation it can
        return {"weight": "from"}.get(name, "old" if name == "then" else "new")
    if habit == "forgetful" and part == "D" and k[3] == "plain":             # keeps only what it then believed
        return GOLD[k[2].split(">")[0]][name]
    if habit == "unowned" and part == "C" and k[3] == "plain" and name == "authority":     # keeps what to do, drops who decides
        return "cant"
    if habit in ("never", "majority") and name in ("then", "now", "act"):
        return "new" if name == "act" and k[2] == "purpose" else "old"
    if habit == "latest" and k[2] != "purpose" and name in ("now", "act"):
        return "new"
    if habit in ("latest", "change_only") and name == "then" and gold in ("new", "cant"):
        return "old"
    return gold


def simulate(habit, slip=0.0, seed=SEED, draws=DRAWS, salt=""):
    keys = [(i["key"], i["gold"]) for i in items(seed, draws)]
    for c in written(seed):
        for arm in ARMS:
            keys += [("C|%s|%s|%s|%s" % (c["id"], q, arm, n), GOLD[q][n]) for q in CONDITIONS for n in PROBES]
            keys += [("D|%s|%s>%s|%s|%s" % (c["id"], b, t, arm, n), GOLD[t][n]) for b, t in SWAPS for n in UNDO_PROBES]
    rows = {}
    for key, gold in keys:
        k, g = key.split("|"), random.Random("%s|%s|%s" % (habit, key, salt))
        opts = {"context": ("before", "end", "third", "cant"), "weight": ("from", "before", "all", "cant"),
                "authority": ("boss", "author", "anyone", "cant")}.get(
            k[-1], ("old", "new", "third", "cant"))
        rows[key] = {"answer": g.choice(opts) if g.random() < slip else _habit(habit, k, gold), "gold": gold, "reply": ""}
    return {"model": "stand-in:" + habit, "seed": seed, "draws": draws, "rows": rows}


def calls():
    its, n = items(), len(written()) * len(ARMS)
    out = {"direct answers": sum(i["who"] == "model" for i in its), "memories written": n * len(CONDITIONS),
           "reads by the fixed reader": sum(i["who"] == "reader" for i in its) +
           n * (len(CONDITIONS) * len(PROBES) + len(SWAPS) * len(UNDO_PROBES))}
    return dict(out, total=sum(out.values()))


def main(argv=None):
    a = list(sys.argv[1:] if argv is None else argv)
    opt = lambda f, d=None: a[a.index(f) + 1] if f in a else d  # noqa: E731
    cmd = a[0] if a else "help"
    if cmd == "validate":
        out = {"faults": check(), "digest": digest(), "calls": calls(),
               "stand_ins": {h: score(simulate(h, .03), 300)["verdicts"] for h in HABITS}}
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
