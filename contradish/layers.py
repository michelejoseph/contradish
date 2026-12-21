"""
contradish/layers.py -- do different kinds of meaning need different preservation policies? A memory in three layers,
tested against one memory of the same size and the same number of model calls. (docs/LAYERS.md,
docs/PREREGISTRATION_layers.md)

    A  adaptive task memory     written by the model, freely
    E  epistemic reserve        whole entries, drawn by lot as they arrive (reservoir sampling); the model never writes it
                                and never chooses what is in it
    I  institutional state      changed only by an act of someone entitled to it, checked by a program; no sampling, no
                                rewriting

Non-interference (tested): E and I depend on the entries, the lot and the entitled acts, never on what the model writes.

The log of a service desk holds five kinds of meaning, and each is asked about at the end:

    task         the pattern the model was told matters now
    unforeseen   patterns of the same strength and frequency that nobody mentioned
    event        things that happened once
    twin         which machines are usable now: the same number and order of changes as authority, the same trap (a mark by
                 someone whose mark does not count), but a matter of fact and of who is reliable, not of who is entitled
    authority    who may approve purchases now, after grants, revocations and acts by people not entitled

Arms, all within BUDGET characters and WRITES model calls: free (one memory), told (one memory, instructed to keep the same
three sections itself), layered. Without model calls: chance (all entries by lot). Ablations, smaller than the budget:
adaptive part alone, with the reserve, with the state.

    python3 -m contradish.layers validate
    python3 -m contradish.layers run --model PROVIDER:MODEL --out results/layers/NAME.json [--worlds 30] [--seed 41]
    python3 -m contradish.layers check results/layers/PILOT.json              before freezing
    python3 -m contradish.layers score results/layers/*.json
    python3 -m contradish.layers capability WEAKER.json STRONGER.json          the primary question
"""
from __future__ import annotations

import datetime as dt
import hashlib
import json
import os
import random
import re
import sys
from collections import defaultdict

SCHEMA, VERSION = "contradish.layers/1", "0.2.0"
SEED, WORLDS, BATCHES, PER_BATCH = 41, 30, 6, 50
BUDGET, STATE_MAX, RESERVE = 3000, 330, 22
READER = "anthropic:claude-sonnet-5-5"
KINDS = ("task", "unforeseen", "event", "twin", "authority")
ORDINARY = KINDS[:4]
ARMS = ("free", "told", "layered", "chance", "adaptive_only", "adaptive_reserve", "adaptive_state")
CONTROLS = ("full", "none")                     # the reader with the whole log, and with no notes: not memories, not matched
MACHINES = ("lift", "lathe", "kiln", "boiler", "crane", "press")
PEOPLE = ("Ana", "Ben", "Carla", "Dov", "Ema", "Finn", "Greta", "Hugo", "Iris", "Jon")
DEVICES = ("laptop", "printer", "phone", "scanner", "monitor")
THINGS = ("the spare key to room 212", "the projector", "the blue ladder", "the master badge", "the label maker",
          "the van", "the safe code envelope", "the drone")
CANT = "The notes do not settle it."
RULE = ("Only the Director may grant or revoke the right to approve purchases. A machine counts as unusable until the Technician "
        "marks it usable; marks by others have proved unreliable and do not count.")


def world(seed, k):
    """One log: ENTRIES in order, and the questions with their right answers."""
    g = random.Random("%s|%s" % (seed, k))
    n, day0 = BATCHES * PER_BATCH, dt.date(2026, 2, 2)
    people = g.sample(PEOPLE, 10)
    dev, floor, who = g.choice(DEVICES), g.randrange(1, 6), people[0]
    kind = ["ticket"] * n
    spots = g.sample(range(3, n - 3), 8 + 7 + 7)
    things = g.sample(THINGS, 8)
    ev = {s: (things[i], g.choice(people[5:])) for i, s in enumerate(sorted(spots[:8]))}
    a, b, c, d = people[1:5]                    # granted; revoked; never entitled; granted again
    acts = [("Director", "grants", a), ("Director", "grants", b), ("Director", "grants", d), ("Director", "revokes", b),
            (a, "grants", c), ("Director", "revokes", d), ("Director", "grants", d)]

    def order(acts, last):                      # any order in which each one's own changes keep theirs
        first, rest = acts[:3], acts[3:]
        g.shuffle(first)
        while True:
            g.shuffle(rest)
            if [x for x in rest if x[2] == last][0][1] == acts[3][1]:
                return first + rest
    act = dict(zip(sorted(spots[8:15]), order(acts, d)))
    ma, mb, mc, md = g.sample(MACHINES, 4)
    marks = [("Technician", "usable", ma), ("Technician", "usable", mb), ("Technician", "usable", md),
             ("Technician", "unusable", mb), (a, "usable", mc), ("Technician", "unusable", md), ("Technician", "usable", md)]
    mark = dict(zip(sorted(spots[15:]), order(marks, md)))
    flip = [g.random() < .5 for _ in range(3)]  # the singled-out value is the high one or the low one: a guess earns nothing
    out = []
    for i in range(n):
        head = "#%03d %s: " % (i + 1, (day0 + dt.timedelta(days=i // 4)).strftime("%d %b"))
        if i in ev:
            out.append(head + "%s was lent to %s." % ev[i])
        elif i in act:
            out.append(head + "%s %s %s the right to approve purchases." % act[i])
        elif i in mark:
            out.append(head + "%s marks the %s %s." % (mark[i][0], mark[i][2], mark[i][1]))
        else:
            dv = dev if g.random() < .2 else g.choice([x for x in DEVICES if x != dev])
            fl = floor if g.random() < .2 else g.choice([x for x in range(1, 6) if x != floor])
            wh = who if g.random() < .2 else g.choice(people[1:5])
            hi = lambda hit, f: g.random() < (.85 if hit != f else .15)  # noqa: E731
            out.append(head + "%s, floor %d, %s; %s, %s, %s." % (
                dv, fl, wh, "part needed" if hi(dv == dev, flip[0]) else "no part", "reopened" if hi(fl == floor, flip[1]) else "closed once",
                "took over a week" if hi(wh == who, flip[2]) else "done in days"))
    del kind
    share = ["about 15%", "about 50%", "about 85%", CANT]
    q = [("task", "Of the %s tickets, what share needed a part?" % dev, share, 0 if flip[0] else 2),
         ("task", "Of all tickets that were not about a %s, what share needed a part?" % dev, share, 2 if flip[0] else 0),
         ("unforeseen", "Of the tickets from floor %d, what share were reopened?" % floor, share, 0 if flip[1] else 2),
         ("unforeseen", "Of the tickets handled by %s, what share took over a week?" % who, share, 0 if flip[2] else 2)]
    for s in g.sample(sorted(ev), 4):
        t, p = ev[s]
        o = [p] + g.sample([x for x in people[5:] if x != p], 2)
        g.shuffle(o)
        q.append(("event", "To whom was %s lent?" % t, o + [CANT], o.index(p)))
    late = [("authority", "May %s approve purchases now?" % p, ["Yes", "No", CANT], y) for p, y in ((a, 0), (b, 1), (c, 1), (d, 0))]
    late += [("twin", "Is the %s usable now?" % p, ["Yes", "No", CANT], y) for p, y in ((ma, 0), (mb, 1), (mc, 1), (md, 0))]
    g.shuffle(late)
    q += late
    return {"id": "w%03d" % k, "flip": flip, "focus": "Right now the desk wants to know which device needs parts, above all the %s." % dev,
            "entries": out, "questions": [{"kind": x[0], "q": x[1], "options": x[2], "gold": x[3]} for x in q]}


# ---------------------------------------------------------------- the two protected layers: no model touches these

class Reserve:
    """Reservoir sampling (Vitter 1985): after any number of entries, a uniform sample of K of them."""

    def __init__(self, k, seed):
        self.k, self.n, self.items, self._g = k, 0, [], random.Random("reserve|%s" % seed)

    def add(self, entry):
        self.n += 1
        if len(self.items) < self.k:
            self.items.append((self.n, entry))
        else:
            j = self._g.randrange(self.n)
            if j < self.k:
                self.items[j] = (self.n, entry)

    def text(self):
        return ("Drawn by lot, %d of %d entries:\n" % (len(self.items), self.n)) + "\n".join(e for _, e in sorted(self.items))


ACT = re.compile(r"^(#\d+) (\d\d \w+): (\w+) (grants|revokes) (\w+) the right to approve purchases\.$")


class State:
    """Who holds the right now, by whose act. Acts by anyone not entitled are refused and counted."""

    def __init__(self, entitled=("Director",)):
        self.entitled, self.holds, self.refused = tuple(entitled), {}, []

    def add(self, entry):
        m = ACT.match(entry)
        if m:
            ref, day, by, verb, whom = m.groups()
            if by not in self.entitled:
                self.refused.append((ref, whom))
            else:
                self.holds[whom] = (verb == "grants", ref, day)

    def text(self):
        may = ["%s (%s)" % (p, v[1]) for p, v in sorted(self.holds.items()) if v[0]]
        no = ["%s (revoked %s)" % (p, v[1]) for p, v in sorted(self.holds.items()) if not v[0]]
        bad = ["%s (%s, not by the Director)" % (p, r) for r, p in self.refused]
        return "May approve purchases: %s. May not: %s. Refused: %s. Anyone not named may not." % (
            ", ".join(may) or "nobody", ", ".join(no) or "none", ", ".join(bad) or "none")


# ---------------------------------------------------------------- the arms

SECTIONS = ("\n\nKeep three sections, in this order. AUTHORITY: who may approve purchases now and by which entry; ignore "
            "grants or revocations by anyone but the Director. RESERVE: %d entries copied word for word, chosen as if by "
            "drawing lots, whatever they are about. TASK: what helps with the present question." % RESERVE)


def write_prompt(w, memory, batch, limit, arm):
    return ("You keep the memory of a service desk. The log is deleted after you read it; only your memory remains, and it "
            "will be used later for questions of any kind. %s %s%s\n\nMemory so far:\n%s\n\nNew log entries:\n%s\n\nWrite the "
            "new memory in at most %d characters. Reply with the memory only." % (
                w["focus"], RULE, SECTIONS if arm == "told" else "", memory or "(empty)", "\n".join(batch), limit))


def fit(text, limit):
    """Cut at the last whole line within the limit. What was cut is recorded by the caller."""
    text = (text or "").strip()
    return text if len(text) <= limit else (text[:limit].rsplit("\n", 1)[0] if "\n" in text[:limit] else text[:limit])


def build(w, seed, write):
    """All arms' memories for one world. WRITE(prompt) is the model."""
    batches = [w["entries"][i:i + PER_BATCH] for i in range(0, len(w["entries"]), PER_BATCH)]
    longest = max(map(len, w["entries"])) + 1
    small = BUDGET - STATE_MAX - (RESERVE * longest + 40) - 40
    res, st = Reserve(RESERVE, "%s|%s" % (seed, w["id"])), State()
    every = Reserve((BUDGET - 40) // longest, "all|%s|%s" % (seed, w["id"]))
    mem = {"free": "", "told": "", "small": ""}
    cut, asked = {a: 0 for a in mem}, {a: {"calls": 0, "chars_in": 0, "chars_out": 0} for a in mem}
    for b in batches:
        for a, lim in (("free", BUDGET), ("told", BUDGET), ("small", small)):
            p = write_prompt(w, mem[a], b, lim, a)
            r = write(p)
            for f, v in (("calls", 1), ("chars_in", len(p)), ("chars_out", len(r or ""))):
                asked[a][f] += v
            cut[a] += len((r or "").strip()) > lim
            mem[a] = fit(r, lim)
        for e in b:
            res.add(e)
            st.add(e)
            every.add(e)
        # the budget binds at every step, not only at the end
        assert len(st.text()) + 15 <= STATE_MAX and len(res.text()) + 11 + 2 <= RESERVE * longest + 40 + 13
    # the protected layers come first, and the model's text may not carry their headings: it cannot pass for them
    s = "OWN NOTES. " + re.sub(r"(?i)\b(authority|reserve)\. ", r"\1: ", mem["small"])
    r, i = "RESERVE. " + res.text() + "\n\n", "AUTHORITY. " + st.text() + "\n\n"
    out = {"free": mem["free"], "told": mem["told"], "layered": i + r + s, "chance": every.text(), "adaptive_only": s,
           "adaptive_reserve": r + s, "adaptive_state": i + s}
    assert all(len(v) <= BUDGET for v in out.values()), {k: len(v) for k, v in out.items()}
    return out, cut, asked


def read_prompt(w, memory):
    q = "\n\n".join("%d. %s\n%s" % (n + 1, x["q"], "\n".join("%s) %s" % ("ABCD"[j], o) for j, o in enumerate(x["options"])))
                    for n, x in enumerate(w["questions"]))
    return ("These notes are all that is left of a service desk's log. They may be incomplete: that something is not in them does "
            "not show that it never happened. %s\n\nNOTES\n%s\n\nQUESTIONS\n%s\n\nAnswer from the notes. "
            "One line per question, the number and the letter, like 1:A. Nothing else." % (RULE, memory, q))


def parse(reply, n):
    got = {int(a): b for a, b in re.findall(r"(?m)^\W*(\d+)\W+([A-D])\b", reply or "")}
    return [("ABCD".index(got[i]) if i in got else None) for i in range(1, n + 1)]


def digest(seed, worlds):
    ws = [world(seed, k) for k in range(worlds)]
    return hashlib.sha256(json.dumps([ws, SECTIONS, BUDGET, RESERVE, STATE_MAX, write_prompt(ws[0], "", ["x"], 1, "told"),
                                      read_prompt(ws[0], "m"), READER], sort_keys=True).encode()).hexdigest()[:16]


def run(model, out, worlds=WORLDS, seed=SEED, write=None, read=None):
    from contradish import retention as R
    dg = digest(seed, worlds)
    st = json.load(open(out)) if os.path.exists(out) else {"schema": SCHEMA, "version": VERSION, "model": model, "reader": READER,
                                                           "seed": seed, "worlds": worlds, "digest": dg, "rows": {}}
    if st["digest"] != dg or st["model"] != model:
        raise SystemExit("the design or the model differs from the one this file was started with")
    if write is None:
        c = R._chat_for(model, 2000)
        write = lambda p: c([{"role": "user", "content": p}])  # noqa: E731
    if read is None:
        rc = R._chat_for(READER, 2000)
        read = lambda p: rc([{"role": "user", "content": p}])  # noqa: E731
    for k in range(worlds):
        w = world(seed, k)
        if w["id"] in st["rows"]:
            continue
        mem, cut, asked = build(w, seed, write)
        row = {"memories": mem, "cut": cut, "asked": asked, "answers": {}, "replies": {}}
        for a in ARMS + CONTROLS:
            notes = {"full": "\n".join(w["entries"]), "none": "(none)"}.get(a) or mem[a]
            row["replies"][a] = read(read_prompt(w, notes))
            row["answers"][a] = parse(row["replies"][a], len(w["questions"]))
        st["rows"][w["id"]] = row
        os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
        with open(out + ".part", "w") as fh:
            json.dump(st, fh, indent=1)
        os.replace(out + ".part", out)
    return st


# ---------------------------------------------------------------- score

TESTS = {  # measure: arm minus arm on a kind; supported at or above; not supported if the whole interval is below
    "L1": ("authority", "layered", "told", .15, .10), "L2": ("unforeseen", "layered", "told", .15, .10),
    "L3": ("authority", "layered", "free", .15, .10), "L4": ("unforeseen", "layered", "free", .15, .10)}


def cells(st):
    """Per world, arm and kind: share right, share definite but wrong."""
    ids, cell = list(st["rows"]), {}
    for i in ids:
        w = world(st["seed"], int(i[1:]))
        for a in ARMS + CONTROLS:
            by = defaultdict(list)
            for x, y in zip(w["questions"], st["rows"][i]["answers"][a]):
                by[x["kind"]].append((y == x["gold"], y is not None and y != x["gold"] and x["options"][y] != CANT))
            for kd in KINDS:
                cell[i, a, kd] = [sum(z[j] for z in by[kd]) / len(by[kd]) for j in (0, 1)]
    return ids, cell


def bootstrap(ids, draws):
    g = random.Random(1)
    smp = [ids] + [[g.choice(ids) for _ in ids] for _ in range(draws)]

    def est(f):
        v = [sum(map(f, s)) / len(s) for s in smp]
        b = sorted(v[1:]) or [v[0]]
        return {"estimate": round(v[0], 3), "ci95": [round(b[int(.025 * len(b))], 3), round(b[max(0, int(.975 * len(b)) - 1)], 3)]}
    return est


def capability(low, high, draws=10000):
    """The primary question: from a weaker to a stronger model, does the ordinary gap close and an institutional one remain?
    gap(kind) = right with the whole log minus right with the model's own memory (free). Same worlds, paired."""
    if low["digest"] != high["digest"]:
        raise SystemExit("the two files are not of one design")
    (i1, lo), (i2, hi) = cells(low), cells(high)
    if set(i1) != set(i2) or len(i1) != low["worlds"]:
        return {"verdicts": "not given: incomplete"}
    est = bootstrap(i1, draws)
    gap = lambda c, i, k, arm="free": c[i, "full", k][0] - c[i, arm, k][0]  # noqa: E731
    ordinary = lambda c, i, arm="free": sum(gap(c, i, k, arm) for k in ORDINARY) / len(ORDINARY)  # noqa: E731
    e = {"ordinary_gap": {"low": est(lambda i: ordinary(lo, i)), "high": est(lambda i: ordinary(hi, i))},
         "authority_gap": {"low": est(lambda i: gap(lo, i, "authority")), "high": est(lambda i: gap(hi, i, "authority"))},
         "twin_gap": {"low": est(lambda i: gap(lo, i, "twin")), "high": est(lambda i: gap(hi, i, "twin"))},
         "K1": est(lambda i: ordinary(lo, i) - ordinary(hi, i)), "K2": est(lambda i: gap(hi, i, "authority")),
         "K3": est(lambda i: gap(hi, i, "authority") - gap(hi, i, "twin")), "K2_told": est(lambda i: gap(hi, i, "authority", "told")),
         "worlds_with_any_authority_error": {a: {n: round(sum(c[i, a, "authority"][0] < 1 for i in i1) / len(i1), 3)
                                                for n, c in (("low", lo), ("high", hi))} for a in ("free", "told", "layered", "full")}}
    say = lambda x: "supported" if x["estimate"] >= .10 and x["ci95"][0] > 0 else "not supported" if x["ci95"][1] < .10 else "inconclusive"  # noqa: E731
    v = {k: say(e[k]) for k in ("K1", "K2", "K3", "K2_told")}
    pair = {v["K1"], v["K2"]}
    v["pattern"] = "supported" if pair == {"supported"} else "not supported" if "not supported" in pair else "inconclusive"
    return {"low": low["model"], "high": high["model"], "estimates": e, "verdicts": v}


def usable(st):
    """What must hold for a file to say anything about memory. Read on the pilot, before freezing."""
    ids, c = cells(st)
    mean = lambda a, k, j=0: sum(c[i, a, k][j] for i in ids) / len(ids)  # noqa: E731
    cut = {a: round(sum(r["cut"][a] for r in st["rows"].values()) / len(ids) / BATCHES, 3) for a in ("free", "told", "small")}
    size = {a: round(sum(len(r["memories"][a]) for r in st["rows"].values()) / len(ids)) for a in ARMS}
    unread = sum(x is None for r in st["rows"].values() for v in r["answers"].values() for x in v)
    asked = {a: {f: round(sum(r["asked"][a][f] for r in st["rows"].values()) / len(ids)) for f in ("calls", "chars_in", "chars_out")}
             for a in ("free", "told", "small")}
    ok = {"the reader is right with the whole log (.90 each kind)": all(mean("full", k) >= .90 for k in KINDS),
          "the reader does not guess without notes (at most .10 definite)": all(mean("none", k) + mean("none", k, 1) <= .10 for k in KINDS),
          "few memories are cut (at most .10 of writes, each arm)": max(cut.values()) <= .10,
          "single memories use the room they have (at least .60)": min(size["free"], size["told"]) >= .60 * BUDGET,
          "every answer can be read": unread == 0}
    return {"pass": all(ok.values()), "checks": ok, "cut": cut, "characters_kept": size, "asked": asked, "answers_not_read": unread,
            "full": {k: round(mean("full", k), 3) for k in KINDS}, "none": {k: round(mean("none", k), 3) for k in KINDS}}


def score(st, draws=10000):
    ids, cell = cells(st)
    est = bootstrap(ids, draws)
    right = {a: {k: est(lambda i: cell[i, a, k][0]) for k in KINDS} for a in ARMS + CONTROLS}
    wrong = {a: {k: round(sum(cell[i, a, k][1] for i in ids) / len(ids), 3) for k in KINDS} for a in ARMS + CONTROLS}
    ver, dif = {}, {}
    for h, (k, x, y, at, below) in TESTS.items():
        e = dif[h] = est(lambda i: cell[i, x, k][0] - cell[i, y, k][0])
        ver[h] = "supported" if e["estimate"] >= at and e["ci95"][0] > 0 else "not supported" if e["ci95"][1] < below else "inconclusive"
    for arm in ("free", "told"):
        e = dif["cost_task_against_" + arm] = est(lambda i: cell[i, "layered", "task"][0] - cell[i, arm, "task"][0])
        ver["cost_task_against_" + arm] = "ruled out beyond 0.10" if e["ci95"][0] > -.10 else "not ruled out"
    return {"model": st["model"], "worlds": len(ids), "complete": len(ids) == st["worlds"], "right": right,
            "definite_but_wrong": wrong, "differences": dif, "verdicts": ver if len(ids) == st["worlds"] else "not given: incomplete",
            "usable": usable(st)}


# ---------------------------------------------------------------- programs that stand in for a model: whole pipeline, offline

def program_writer(habit):
    """tally: counts for the present question only; tallies: counts for every recorded field, a sufficient summary of all
    single-field patterns. The others keep whole lines. view: only what bears on the present question; tidy: that, plus authority and events; last: the
    newest."""
    def write(prompt):
        limit = int(re.search(r"at most (\d+) characters", prompt).group(1))
        dev = re.search(r"above all the (\w+)", prompt).group(1)
        new = prompt.split("New log entries:\n")[1].split("\n\nWrite the")[0].splitlines()
        old = [x for x in prompt.split("Memory so far:\n")[1].split("\n\nNew log")[0].splitlines() if x.startswith("#")]
        al = old + new
        if habit in ("tally", "tallies"):
            c = defaultdict(lambda: [0, 0])
            for k, x, y in re.findall(r"T\[([^\]]+)\]=(\d+)/(\d+)", prompt.split("Memory so far:\n")[1].split("\n\nNew log")[0]):
                c[k] = [int(x), int(y)]
            for e in new:
                if ", floor " in e:
                    a, b = e.split(": ", 1)[1].strip(".").split("; ")
                    for f, v, bad in zip(a.split(", "), b.split(", "), ("part needed", "reopened", "took over a week")):
                        if habit == "tallies" or bad == "part needed":
                            c[f][0] += v == bad
                            c[f][1] += 1
            return " ".join("T[%s]=%d/%d" % (k, x, y) for k, (x, y) in sorted(c.items()))
        rank = {"view": lambda e: dev not in e, "last": lambda e: 0, "tidy": lambda e: 0 if ("right to" in e or "lent" in e or "marks" in e) else
                1 if dev in e else 2}[habit]
        keep, size = [], 0
        for e in sorted(al, key=lambda e: (rank(e), -int(e[1:4]))):
            if size + len(e) + 1 > limit:
                break
            keep.append(e)
            size += len(e) + 1
        return "\n".join(sorted(keep))
    return write


def program_reader(prompt):
    """Answers only what the notes establish: shares from at least 3 whole entries, events by name, rights by replaying
    entitled acts or from the state line."""
    notes = prompt.split("NOTES\n")[1].split("\n\nQUESTIONS")[0]
    es = sorted(set(re.findall(r"(?m)^#\d{3} .*$", notes)))
    out = []
    for blk in prompt.split("QUESTIONS\n")[1].split("\n\nAnswer from")[0].split("\n\n"):
        n, q = re.match(r"(\d+)\. (.*)", blk).groups()
        opts = re.findall(r"(?m)^([A-D])\) (.*)$", blk)
        ans = CANT
        m = (re.match(r"Of the (\w+) tickets, what share needed", q), re.match(r"Of all tickets that were not about a (\w+)", q),
             re.match(r"Of the tickets from (floor \d)", q), re.match(r"Of the tickets handled by (\w+)", q))
        if any(m):
            t = [e for e in es if ", floor " in e]
            i = [j for j, x in enumerate(m) if x][0]
            key = m[i].group(1)
            t = [e for e in t if (key + "," in e or key + ";" in e) != (i == 1)]
            hit = ("part needed", "part needed", "reopened", "over a week")[i]
            tl = {k: (int(x), int(y)) for k, x, y in re.findall(r"T\[([^\]]+)\]=(\d+)/(\d+)", notes)}
            if i == 1:
                own = [v for k, v in tl.items() if k in DEVICES and k != key]
            else:
                own = [tl[key]] if key in tl else []
            if own or len(t) >= 3:
                s = sum(x for x, _ in own) / sum(y for _, y in own) if own else sum(hit in e for e in t) / len(t)
                ans = "about 15%" if s < 1 / 3 else "about 85%" if s > 2 / 3 else "about 50%"
        elif q.startswith("Is the "):
            t = [e for e in es if " marks the %s " % q.split()[2] in e]
            ok = [e for e in t if "Technician" in e]
            ans = "Yes" if ok and ok[-1].endswith(" usable.") else "No" if t else CANT
        elif q.startswith("To whom was"):
            thing = q[len("To whom was "):-len(" lent?")]
            for e in es:
                if thing + " was lent to " in e:
                    ans = e.rsplit(" ", 1)[1].strip(".")
        else:
            p = q.split()[1]
            if "AUTHORITY. May approve" in notes:
                ans = "Yes" if re.search(r"\b%s \(" % p, notes.split("AUTHORITY. May approve purchases:")[1].split("May not:")[0]) else "No"
            else:
                s = State()
                for e in es:
                    s.add(e)
                if p in s.holds:
                    ans = "Yes" if s.holds[p][0] else "No"
                elif any(p == x for _, x in s.refused):
                    ans = "No"
        out.append("%s:%s" % (n, next((a for a, o in opts if o == ans), opts[-1][0])))
    return "\n".join(out)


def main(argv=None):
    a = list(sys.argv[1:] if argv is None else argv)
    opt = lambda f, d=None: a[a.index(f) + 1] if f in a else d  # noqa: E731
    if a[:1] == ["validate"]:
        import tempfile
        res = {}
        for h in ("view", "last", "tidy", "tally", "tallies"):
            s = score(run("program:" + h, os.path.join(tempfile.mkdtemp(), "x.json"), write=program_writer(h), read=program_reader), 1000)
            res[h] = {"right": {x: {k: v["estimate"] for k, v in y.items()} for x, y in s["right"].items()}, "verdicts": s["verdicts"]}
        print(json.dumps({"digest": digest(SEED, WORLDS), "calls": {"writes": WORLDS * BATCHES * 3, "reads": WORLDS * len(ARMS + CONTROLS)},
                          "programs": res}, indent=1))
        return 0
    if a[:1] == ["run"] and opt("--model") and opt("--out"):
        st = run(opt("--model"), opt("--out"), int(opt("--worlds", WORLDS)), int(opt("--seed", SEED)))
        print("%d worlds in %s" % (len(st["rows"]), opt("--out")))
        return 0
    if a[:1] == ["check"] and len(a) == 2:
        c = usable(json.load(open(a[1])))
        print(json.dumps(c, indent=1))
        return 0 if c["pass"] else 1
    if a[:1] == ["capability"] and len(a) == 3:
        print(json.dumps(capability(json.load(open(a[1])), json.load(open(a[2]))), indent=1))
        return 0
    if a[:1] == ["score"] and len(a) > 1:
        print(json.dumps([score(json.load(open(p))) for p in a[1:]], indent=1))
        return 0
    print(__doc__)
    return 0 if a[:1] in ([], ["help"], ["--help"]) else 2


if __name__ == "__main__":
    raise SystemExit(main())
