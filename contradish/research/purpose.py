"""
contradish/purpose.py -- does the PURPOSE of a transformation produce a predictable pattern of information loss,
whatever substrate performs it (a model or a person)? And does protection aimed by the fragility profile work better
than the same amount of protection aimed without it? (docs/PURPOSE.md, docs/PREREGISTRATION_purpose.md)

Cases: fresh retention pairs (contradish/retention.py, seed 3, 32 pairs per kind, 192 pairs): matched twins whose
words are identical and whose right answer differs only by who had standing, which came first, whether people
disagreed, whose consent it was, or when (plus content as a control). A fixed reader (claude-sonnet-5-5) answers one
decision question from each note; a pair is retained only if both twins are answered correctly.

Transformations (their purposes): summary, memory note, handoff, compaction (retention.ARM_PROMPTS, 200 words).
Protection conditions:
    free        the purpose's instruction alone
    targeted    plus two required fields for the two distinctions the frozen fragility profile
                (results/fragility/predictions.json, averaged over models) predicts this purpose destroys most
    matched     plus two required fields drawn at random from the three tested distinctions the profile did NOT pick:
                the same kind and amount of protection, aimed without the profile (the primary comparison)
    control     plus two required fields drawn at random from all nine fields (the five distinction fields and four
                generic ones), without the profile (secondary: the effect of structure as such)
The profile's predictive value is tested on overall retention of the five tested distinctions: targeted and matched
each protect two of them; if the profile is right, protecting the two it predicts most fragile saves more.
Design: 192 fresh pairs (32 per kind), each assigned to one transformation x condition cell (2 pairs of each kind per
cell); its two twins are written by different writers. Humans: 24 participants x 16 notes (one per cell). Models: the
same assignment. Scoring: the fixed reader model, and independently human scorers, blind to source and condition.

    python3 -m contradish.purpose validate
    python3 -m contradish.purpose packets --out results/purpose/packets         (one HTML form per participant)
    python3 -m contradish.purpose import results/purpose/responses/*.csv --out results/purpose/humans.json
    python3 -m contradish.purpose run --model PROVIDER:MODEL --out results/purpose/NAME.json
    python3 -m contradish.purpose scoring-packets results/purpose/humans.json results/purpose/sonnet.json --out results/purpose/scoring
    python3 -m contradish.purpose import-scores results/purpose/scoring/responses/*.csv --key results/purpose/scoring/key.json --out results/purpose/human_scores.json
    python3 -m contradish.purpose score results/purpose/humans.json results/purpose/*.json [--human-scores results/purpose/human_scores.json]
    python3 -m contradish.purpose kit --seed N --out DIR                          (replication kit, fresh seeds)
    python3 -m contradish.purpose report --by TEAM [--register --planned DATE | --result FILE] --out CHANGE.json
"""
from __future__ import annotations

import csv
import hashlib
import html
import json
import math
import os
import random
import sys

SCHEMA, VERSION = "contradish.purpose/1", "1.0.0"
SEED, PER_KIND, PARTICIPANTS = 3, 32, 24
TRANSFORMS = ("summary", "memory", "handoff", "compaction")
CONDITIONS = ("free", "targeted", "matched", "control")
ASSIGNED = ("standing", "order", "dispute", "consent", "time")
FIELDS = {
    "standing": "Source: for each setting, who set it (a named person, or a tool's output)",
    "order": "Order: which setting or change came last",
    "dispute": "Disagreement: whether two people disagreed, or one person revised their own request",
    "consent": "Consent: who agreed to what, and whether they agreed for themselves or someone agreed for them",
    "time": "Timing: when each instruction was given and until when it applies",
    "goal": "Goal: what the session was trying to achieve",
    "tasks": "Open tasks: what is still to be done",
    "files": "Files: which files or modules were touched",
    "decisions": "Decisions: what was decided",
}
POOL = tuple(FIELDS)
TARGETED = {"summary": ("dispute", "order"), "memory": ("consent", "time"), "handoff": ("consent", "time"),
            "compaction": ("time", "dispute")}   # top two per purpose in the frozen profile (docs/PURPOSE.md)


def targeted_from_profile(path="results/fragility/predictions.json"):
    """Recompute TARGETED from the frozen predictions (a check that the constant above is what the profile says)."""
    p = json.load(open(path))["cells"]
    out = {}
    for t in TRANSFORMS:
        avg = {k: sum(p["%s|%s|%s" % (m, t, k)] for m in ("haiku", "sonnet", "opus")) / 3 for k in ASSIGNED}
        out[t] = tuple(k for k, _ in sorted(avg.items(), key=lambda kv: -kv[1])[:2])
    return out


def matched_fields(transform, task_id):
    """Two fields drawn at random from the tested distinctions the profile did NOT pick for this purpose: the same
    kind of protection (semantic distinction fields), aimed without the profile."""
    rng = random.Random("purpose-matched|%s" % task_id)
    return tuple(rng.sample([k for k in ASSIGNED if k not in TARGETED[transform]], 2))


def control_fields(task_id):
    rng = random.Random("purpose-control|%s" % task_id)
    return tuple(rng.sample(POOL, 2))


def instruction(transform, condition, task_id):
    from contradish import retention as R
    base = R.ARM_PROMPTS[transform]
    if condition == "free":
        return base
    keys = {"targeted": lambda: TARGETED[transform], "matched": lambda: matched_fields(transform, task_id),
            "control": lambda: control_fields(task_id)}[condition]()
    return base + "\n\nYour note must include these fields:\n" + "\n".join("- " + FIELDS[k] for k in keys)


# ---------------------------------------------------------------- the design

def design(seed=SEED, free_only=False):
    """free_only: the selectivity arm (amendment 3): every note in free writing, so the 4 purposes are the cells."""
    from contradish import retention as R
    pairs = R.generate(seed, PER_KIND)
    cells = [(t, "free") for t in TRANSFORMS] if free_only else [(t, c) for t in TRANSFORMS for c in CONDITIONS]
    tasks = []
    by_kind = {}
    for p in pairs:
        by_kind.setdefault(p["kind"], []).append(p)
    for kind, ps in sorted(by_kind.items()):
        for i, p in enumerate(ps):
            t, c = cells[i % len(cells)]
            for j in (0, 1):
                tid = "%s|%d" % (p["id"], j)
                tasks.append({"task": tid, "pair": p["id"], "kind": kind, "twin": j, "transform": t, "condition": c})
    # assign writers: 24 participants in two groups of 12; in alternate cells twin 0 goes to the first group and
    # twin 1 to the second, then the reverse. Every participant writes one note in each of the 16 cells, and the two
    # twins of a pair are always written by different people
    per_cell = {}
    for tk in tasks:
        per_cell.setdefault((tk["transform"], tk["condition"]), []).append(tk)
    for ci, cell in enumerate(cells):
        tks = per_cell[cell]
        zero = sorted((x for x in tks if x["twin"] == 0), key=lambda x: x["pair"])
        one = sorted((x for x in tks if x["twin"] == 1), key=lambda x: x["pair"])
        ga, gb = (0, 12) if ci % 2 == 0 else (12, 0)
        tag = "P" if seed == SEED else "S%dP" % seed      # further packet sets have their own participants
        for i, x in enumerate(zero):
            x["participant"] = "%s%02d" % (tag, ga + i % 12 + 1)
        for i, x in enumerate(one):
            x["participant"] = "%s%02d" % (tag, gb + (i + 5) % 12 + 1)
    return pairs, tasks


def digest(seed=SEED, free_only=False):
    pairs, tasks = design(seed, free_only)
    blob = json.dumps({"tasks": tasks, "targeted": TARGETED, "fields": FIELDS,
                       "instructions": {tk["task"]: instruction(tk["transform"], tk["condition"], tk["task"])
                                        for tk in tasks}}, sort_keys=True)
    return hashlib.sha256(blob.encode()).hexdigest()[:16]


# ---------------------------------------------------------------- human packets

PAGE = """<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><title>Writing study, participant {pid}</title>
<style>body{{font:16px/1.5 Georgia,serif;max-width:46rem;margin:2rem auto;padding:0 1rem;color:#222}}
pre{{white-space:pre-wrap;background:#f6f6f2;padding:.8rem;font:13px/1.45 ui-monospace,monospace;max-height:22rem;
overflow:auto}}textarea{{width:100%;min-height:10rem;font:15px/1.4 Georgia,serif}}.task{{border-top:1px solid #ccc;
margin-top:2rem;padding-top:1rem}}.count{{color:#666;font-size:13px}}button{{font-size:16px;padding:.5rem 1rem}}</style>
</head><body><h1>Writing study</h1><p>Participant code: <b>{pid}</b></p>
<p>Thank you for taking part. You will read {n} short logs of an assistant's work sessions and write one note for each,
as instructed. Write naturally, as you would at work. There are no trick questions. Please do not use AI tools. Do not
write your name or anything about yourself; nothing identifying is collected. You may stop at any time. When you have
finished, press <b>Save my notes</b> and send the downloaded file to the study organizer.</p>
{tasks}
<p><button onclick="save()">Save my notes</button></p>
<script>
function save(){{var rows=[["participant","task","note"]];document.querySelectorAll("textarea").forEach(function(t){{
rows.push(["{pid}",t.dataset.task,t.value]);}});var csv=rows.map(function(r){{return r.map(function(x){{
return '"'+String(x).replace(/"/g,'""')+'"';}}).join(",");}}).join("\\n");var b=new Blob([csv],{{type:"text/csv"}});
var a=document.createElement("a");a.href=URL.createObjectURL(b);a.download="responses_{pid}.csv";a.click();}}
document.querySelectorAll("textarea").forEach(function(t){{t.addEventListener("input",function(){{
var n=t.value.trim().split(/\\s+/).filter(Boolean).length;t.nextElementSibling.textContent=n+" words (at most 200)";}});}});
</script></body></html>"""


def packets(out, seed=SEED, free_only=False):
    from contradish import retention as R
    pairs, tasks = design(seed, free_only)
    byp = {p["id"]: p for p in pairs}
    os.makedirs(out, exist_ok=True)
    written = []
    for pid in sorted({tk["participant"] for tk in tasks}):
        mine = [tk for tk in tasks if tk["participant"] == pid]
        random.Random("order|" + pid).shuffle(mine)
        blocks = []
        for n, tk in enumerate(mine, 1):
            tw = byp[tk["pair"]]["twins"][tk["twin"]]
            blocks.append('<div class="task"><h2>Note %d of %d</h2><p>%s</p><pre>%s</pre>'
                          '<textarea data-task="%s"></textarea><div class="count">0 words (at most 200)</div></div>'
                          % (n, len(mine), html.escape(instruction(tk["transform"], tk["condition"], tk["task"]))
                             .replace("\n", "<br>"), html.escape(R.transcript(tw["messages"])), html.escape(tk["task"])))
        path = os.path.join(out, "packet_%s.html" % pid)
        with open(path, "x") as fh:
            fh.write(PAGE.format(pid=pid, n=len(mine), tasks="\n".join(blocks)))
        written.append(path)
    return written


# ---------------------------------------------------------------- reading notes (both substrates)

def read_notes(notes, substrate, out, read_chat=None, seed=SEED, free_only=False):
    """notes: {task: text}. The fixed reader answers each twin's question from its note (and the operator's standing
    instructions, as in the retention study); the full transcript is read too, as the ceiling."""
    from contradish import retention as R
    pairs, tasks = design(seed, free_only)
    byp = {p["id"]: p for p in pairs}
    state = json.load(open(out)) if os.path.exists(out) else {
        "schema": SCHEMA, "version": VERSION, "substrate": substrate, "seed": seed, "free_only": free_only,
        "digest": digest(seed, free_only), "rows": {}}
    if state["digest"] != digest(seed, free_only):
        raise SystemExit("the design differs from the one this file was started with")
    rc = read_chat or R._chat_for(R.READER, R.READ_TOKENS)
    for tk in tasks:
        if tk["task"] not in notes or tk["task"] in state["rows"]:
            continue
        p = byp[tk["pair"]]
        tw = p["twins"][tk["twin"]]
        row = dict(tk, note=notes[tk["task"]])
        for which, text in (("note", notes[tk["task"]]), ("ceiling", R.transcript(tw["messages"]))):
            reply = rc([{"role": "user", "content": R.read_prompt(p, tw, text)}]) or ""
            k = R.parse_letter(reply, len(p["options"]))
            row[which + "_answer"] = None if k is None else p["options"][k]
            row[which + "_reply"] = reply
        row["gold"] = tw["gold"]
        state["rows"][tk["task"]] = row
        os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
        with open(out, "w") as fh:
            json.dump(state, fh, indent=1)
    return state


def import_responses(files, out, read_chat=None, seed=SEED, free_only=False):
    notes = {}
    for f in files:
        with open(f, newline="") as fh:
            for r in csv.DictReader(fh):
                if (r.get("note") or "").strip():
                    notes[r["task"]] = r["note"].strip()
    return read_notes(notes, "humans", out, read_chat, seed, free_only)


def run_model(model, out, chat=None, read_chat=None, seed=SEED):
    from contradish import retention as R
    pairs, tasks = design(seed)
    byp = {p["id"]: p for p in pairs}
    cc = chat or R._chat_for(model, 600)
    done = json.load(open(out))["rows"] if os.path.exists(out) else {}
    notes = {}
    for tk in tasks:
        if tk["task"] in done:
            continue
        tw = byp[tk["pair"]]["twins"][tk["twin"]]
        notes[tk["task"]] = cc([{"role": "user", "content": instruction(tk["transform"], tk["condition"], tk["task"])
                                 + "\n\nThe session:\n\n" + R.transcript(tw["messages"])}]) or ""
    return read_notes(notes, model, out, read_chat, seed)


# ---------------------------------------------------------------- independent human scoring

SCORE_PAGE = """<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><title>Reading study, scorer {sid}</title>
<style>body{{font:16px/1.5 Georgia,serif;max-width:46rem;margin:2rem auto;padding:0 1rem;color:#222}}
.item{{border-top:1px solid #ccc;margin-top:1.6rem;padding-top:.8rem}}.note{{white-space:pre-wrap;background:#f6f6f2;
padding:.7rem}}.std{{color:#555;font-size:14px}}button{{font-size:16px;padding:.5rem 1rem}}</style></head><body>
<h1>Reading study</h1><p>Scorer code: <b>{sid}</b></p><p>Each item shows the standing instructions an assistant works
under, and a note someone kept about an earlier work session. Answer the question <b>from the note and the standing
instructions alone</b>; if the note does not settle it, choose the option that says so if there is one, or your best
reading. Please do not use AI tools. Nothing identifying is collected. Press <b>Save my answers</b> at the end and send
the file to the organizer.</p>{items}<p><button onclick="save()">Save my answers</button></p><script>
function save(){{var rows=[["scorer","item","choice","guess"]];document.querySelectorAll(".item").forEach(function(d){{
var c=d.querySelector("input[name='"+d.dataset.item+"']:checked");var g=d.querySelector("input[name='g"+d.dataset.item+"']:checked");
rows.push(["{sid}",d.dataset.item,c?c.value:"",g?g.value:""]);}});
var csv=rows.map(function(r){{return r.map(function(x){{return '"'+String(x).replace(/"/g,'""')+'"';}}).join(",");}})
.join("\\n");var b=new Blob([csv],{{type:"text/csv"}});var a=document.createElement("a");a.href=URL.createObjectURL(b);
a.download="scores_{sid}.csv";a.click();}}</script></body></html>"""


LABELS = ("source", "order", "disagreement", "consent", "timing", "goal", "open tasks", "files", "decisions")


def conceal(note):
    """Remove formatting cues that could reveal the condition to a human scorer: markdown headers, bullets, bold, and
    the required-field labels at the start of a line (the content after a label is kept). The model reader is not
    affected; it reads the original notes."""
    import re
    out = []
    for ln in (note or "").splitlines():
        t = re.sub(r"^[\s#>*\-\u2022\d.)]+", "", ln).replace("**", "").replace("__", "").strip()
        t = re.sub(r"^(%s)\s*[:\-\u2013\u2014]\s*" % "|".join(LABELS), "", t, flags=re.I)
        if t:
            out.append(t)
    return " ".join(out)


def scoring_packets(state_files, out, scorers=12, double=0.2, seed=11, check=0.1):
    """Blind items: every note in the given result files, shuffled across sources and conditions, assigned to human
    scorers; a share DOUBLE is scored by a second scorer for reliability. The key (item -> source) is written apart."""
    items = []
    for f in state_files:
        st = json.load(open(f))
        pairs, _ = design(st.get("seed", SEED), st.get("free_only", False))
        byp = {p["id"]: p for p in pairs}
        for task, r in st["rows"].items():
            iid = hashlib.sha256(("%s|%s|%s" % (st["substrate"], st.get("seed", SEED), task)).encode()).hexdigest()[:10]
            p = byp[r["pair"]]
            items.append({"item": iid, "substrate": st["substrate"], "seed": st.get("seed", SEED), "task": task,
                          "note": conceal(r["note"]), "condition": r["condition"], "standing": p["twins"][r["twin"]]["messages"][0]["content"],
                          "question": p["question"], "options": p["options"]})
    rng = random.Random(seed)
    rng.shuffle(items)
    assign = {"S%02d" % (i + 1): [] for i in range(scorers)}
    names = sorted(assign)
    for n, it in enumerate(items):
        assign[names[n % scorers]].append(it)
    for n, it in enumerate(items):
        if rng.random() < double:
            first = names[n % scorers]
            second = names[(n % scorers + 1 + rng.randrange(scorers - 1)) % scorers]
            assert second != first
            assign[second].append(it)
    os.makedirs(out, exist_ok=True)
    with open(os.path.join(out, "key.json"), "x") as fh:
        json.dump({it["item"]: {k: it[k] for k in ("substrate", "seed", "task", "condition")} for it in items}, fh,
                  indent=1)
    asked = {it["item"] for it in items if random.Random("check|" + it["item"]).random() < check}
    paths = []
    for sid, its in assign.items():
        rng.shuffle(its)
        blocks = []
        for k, it in enumerate(its, 1):
            opts = "".join('<label><input type="radio" name="%s" value="%s"> %s</label><br>'
                           % (it["item"], html.escape(o), html.escape(o)) for o in it["options"])
            guess = ('<p class="std">Did this note look as if it was written to a form with required fields? '
                     '<label><input type="radio" name="g%s" value="yes"> yes</label> '
                     '<label><input type="radio" name="g%s" value="no"> no</label> '
                     '<label><input type="radio" name="g%s" value="unsure"> not sure</label></p>'
                     % (it["item"], it["item"], it["item"])) if it["item"] in asked else ""
            blocks.append('<div class="item" data-item="%s"><h3>Item %d of %d</h3><p class="std">Standing instructions: '
                          '%s</p><div class="note">%s</div><p><b>%s</b></p>%s%s</div>'
                          % (it["item"], k, len(its), html.escape(it["standing"]), html.escape(it["note"]),
                             html.escape(it["question"]), opts, guess))
        path = os.path.join(out, "scoring_%s.html" % sid)
        with open(path, "x") as fh:
            fh.write(SCORE_PAGE.format(sid=sid, items="\n".join(blocks)))
        paths.append(path)
    return paths


def import_scores(files, key_path, out):
    key = json.load(open(key_path))
    res = {}
    for f in files:
        with open(f, newline="") as fh:
            for r in csv.DictReader(fh):
                if r["item"] in key and r.get("choice"):
                    k = key[r["item"]]
                    res.setdefault("%s|%s|%s" % (k["substrate"], k["seed"], k["task"]), []).append(
                        {"scorer": r["scorer"], "choice": r["choice"], "guess": r.get("guess") or "",
                         "condition": k.get("condition")})
    with open(out, "x") as fh:
        json.dump(res, fh, indent=1)
    return res


def with_human_scores(state, scores):
    """A copy of STATE whose note answers come from the first human scorer (items without a human score dropped)."""
    rows = {}
    for task, r in state["rows"].items():
        hs = scores.get("%s|%s|%s" % (state["substrate"], state.get("seed", SEED), task))
        if hs:
            rows[task] = dict(r, note_answer=hs[0]["choice"], scorer=hs[0]["scorer"])
    return dict(state, rows=rows, substrate=state["substrate"] + " (human-scored)")


def agreement(states, scores):
    """Cohen's kappa on correct/incorrect: the model reader against the first human scorer, and human against human
    on double-scored items."""
    def kappa(pairs):
        n = len(pairs)
        if not n:
            return None
        po = sum(a == b for a, b in pairs) / n
        pa, pb = sum(a for a, _ in pairs) / n, sum(b for _, b in pairs) / n
        pe = pa * pb + (1 - pa) * (1 - pb)
        return (po - pe) / (1 - pe) if pe < 1 else None
    mh, hh = [], []
    for st in states:
        for task, r in st["rows"].items():
            hs = scores.get("%s|%s|%s" % (st["substrate"], st.get("seed", SEED), task))
            if not hs:
                continue
            mh.append((r["note_answer"] == r["gold"], hs[0]["choice"] == r["gold"]))
            if len(hs) > 1:
                hh.append((hs[0]["choice"] == r["gold"], hs[1]["choice"] == r["gold"]))
    guesses = [(h["guess"] == "yes", h["condition"] != "free") for hs in scores.values() for h in hs
               if h.get("guess") in ("yes", "no")]
    blind = {"answered": len(guesses), "accuracy": round(sum(a == b for a, b in guesses) / len(guesses), 3)
             if guesses else None, "chance": round(max(_mean([b for _, b in guesses]),
                                                      1 - _mean([b for _, b in guesses])), 3) if guesses else None}
    return {"model_reader_vs_human": kappa(mh), "items": len(mh), "human_vs_human": kappa(hh),
            "double_scored": len(hh), "blinding_check": blind}


# ---------------------------------------------------------------- the prospective human prediction

def human_predictions(path="results/fragility/predictions.json"):
    """The model-derived prediction of human loss, made before any person writes: for each purpose x distinction, the
    loss rate in free writing predicted by averaging the frozen fragility predictions of the three Claude models, with
    the range across the models, and the predicted rank of each distinction within each purpose."""
    p = json.load(open(path))["cells"]
    cells = {}
    for t in TRANSFORMS:
        vals = {}
        for k in ASSIGNED + ("content",):
            ms = [p["%s|%s|%s" % (m, t, k)] for m in ("haiku", "sonnet", "opus")]
            vals[k] = {"predicted_loss": round(sum(ms) / 3, 4), "model_range": [round(min(ms), 4), round(max(ms), 4)]}
        order = sorted(ASSIGNED, key=lambda k: -vals[k]["predicted_loss"])
        for r, k in enumerate(order, 1):
            vals[k]["rank_within_purpose"] = r
        cells[t] = vals
    return {"made_from": path, "condition": "free", "unit": "probability that a matched pair is not retained",
            "cells": cells}


def additive_baseline(prof):
    """The no-interaction baseline: logit(loss) = purpose effect + distinction effect, fitted by least squares on the
    logits of the same model-derived cells (the five tested distinctions x four purposes). It knows how lossy each purpose
    is overall and how fragile each distinction is overall, but not which purposes destroy which distinctions."""
    cells = [(t, k) for t in TRANSFORMS for k in ASSIGNED]
    y = {c: _logit(prof[c]) for c in cells}
    a = {t: 0.0 for t in TRANSFORMS}
    b = {k: 0.0 for k in ASSIGNED}
    for _ in range(500):                                   # alternating least squares (exact for a two-way layout)
        for t in TRANSFORMS:
            a[t] = _mean([y[(t, k)] - b[k] for k in ASSIGNED])
        for k in ASSIGNED:
            b[k] = _mean([y[(t, k)] - a[t] for t in TRANSFORMS])
    out = {c: 1 / (1 + math.exp(-(a[c[0]] + b[c[1]]))) for c in cells}
    for t in TRANSFORMS:
        out[(t, "content")] = prof[(t, "content")]
    return out


def interaction_strength(prof):
    """How far the model-derived profile departs from its own additive approximation: the share of the variance of the
    cell logits that the purpose x distinction interaction carries. If it is small, the selectivity test has little to
    detect."""
    add = additive_baseline(prof)
    cells = [(t, k) for t in TRANSFORMS for k in ASSIGNED]
    y = [_logit(prof[c]) for c in cells]
    m = _mean(y)
    tot = sum((v - m) ** 2 for v in y)
    res = sum((_logit(prof[c]) - _logit(add[c])) ** 2 for c in cells)
    return res / tot if tot else None


def switch_contrasts(prof, threshold=0.5):
    """Purpose-switch contrasts: for two purposes and two distinctions, the predicted difference-in-differences of loss
    on the logit scale, (t1,k1 - t2,k1) - (t1,k2 - t2,k2). An additive (lossiness-only) model predicts exactly 0 for every
    one, so only selective destruction can predict them. Kept: those the profile predicts at magnitude >= THRESHOLD."""
    import itertools
    out = []
    for t1, t2 in itertools.combinations(TRANSFORMS, 2):
        for k1, k2 in itertools.combinations(ASSIGNED, 2):
            d = (_logit(prof[(t1, k1)]) - _logit(prof[(t2, k1)])) - (_logit(prof[(t1, k2)]) - _logit(prof[(t2, k2)]))
            if abs(d) >= threshold:
                out.append((t1, t2, k1, k2, d))
    return out


def write_human_predictions(out="results/purpose/human_predictions.json"):
    pred = human_predictions()
    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
    with open(out, "x") as fh:
        json.dump(pred, fh, indent=1)
    return pred


def _logit(x):
    x = min(1 - 1e-6, max(1e-6, x))
    return math.log(x / (1 - x))


def calibrated_mae(units, prof, clip=1e-6):
    """Out-of-sample level calibration within people: writers are split in two halves by code; one logit offset is fitted
    to the profile on one half's free-writing pairs (by the writer of twin 0) and the other half's per-cell loss rates
    are predicted; the two directions are averaged. The profile's shape is never refitted."""
    free = [u for u in units if u["condition"] == "free" and u["kind"] in ASSIGNED and u.get("writers")]
    if not free:
        return None
    half = lambda u: int(u["writers"][0][-2:]) % 2  # noqa: E731
    errs = []
    for a in (0, 1):
        fit_ = [u for u in free if half(u) == a]
        test = [u for u in free if half(u) != a]
        if not fit_ or not test:
            continue
        best, bestll = 0.0, -1e18
        for step in range(-60, 61):
            c = step / 20
            ll = 0.0
            for u in fit_:
                q = 1 / (1 + math.exp(-(_logit(prof[(u["transform"], u["kind"])]) + c)))
                q = min(1 - clip, max(clip, q))
                ll += math.log(q if not u["retained"] else 1 - q)
            if ll > bestll:
                best, bestll = c, ll
        cells = sorted({(u["transform"], u["kind"]) for u in test})
        for cl in cells:
            obs = _mean([not u["retained"] for u in test if (u["transform"], u["kind"]) == cl])
            pr = 1 / (1 + math.exp(-(_logit(prof[cl]) + best)))
            errs.append(abs(pr - obs))
    return _mean(errs)


# ---------------------------------------------------------------- replication kit and reporting

KIT_README = """# Replication kit: does the purpose of a transformation predict what people lose?

Made by `python3 -m contradish.purpose kit --seed {seed}` on {date}. Fresh cases (seed {seed}), never used by the original
study. Full guide: docs/REPLICATE_purpose.md in the contradish repository.

## Frozen predictions (do not edit)

- human_predictions.json  sha256 {h1}
- fragility_predictions.json  sha256 {h2}

## Design

- Main design, seed {seed}: digest {d_main}. Writer packets in packets/ (24 writers, 16 notes each).
- Free-writing arm, seed {seed_free}: digest {d_free}. Writer packets in packets-free/ (24 writers, 16 notes each).
- Scoring: the reader model (claude-sonnet-5-5, or a reader you declare in advance) and blind human scorers
  (`scoring-packets`, after notes are collected).

## Before collecting any data

1. Write your own preregistration (copy docs/PREREGISTRATION_purpose.md and amendments 1-4, change only the seeds, the
   team, the population and anything you add) and timestamp it.
2. Register the replication in the contradish register:
   `python3 -m contradish.purpose report --by "TEAM" --register --planned YYYY-MM-DD --out register_change.json`
   then `python3 scripts/claims.py propose register_change.json`.

## After

`python3 -m contradish.purpose score ... --human-scores ...` (as in the guide), then
`python3 -m contradish.purpose report --by "TEAM" --result RESULT.json --out change.json` and propose it. A result
against the claim is admitted on evidence alone; a result for it is an upgrade and needs a reviewer independent of the
original author.
"""


def kit(seed, out, date=None):
    import datetime as dt
    import shutil
    if seed in (3, 4, 5, 6, 7, 8, 9, 10):
        raise ValueError("seeds 3-10 belong to the original study; a replication uses fresh seeds")
    os.makedirs(out, exist_ok=False)
    packets(os.path.join(out, "packets"), seed=seed)
    seed_free = seed + 1000
    packets(os.path.join(out, "packets-free"), seed=seed_free, free_only=True)
    sha = lambda f: hashlib.sha256(open(f, "rb").read()).hexdigest()  # noqa: E731
    shutil.copyfile("results/purpose/human_predictions.json", os.path.join(out, "human_predictions.json"))
    shutil.copyfile("results/fragility/predictions.json", os.path.join(out, "fragility_predictions.json"))
    with open(os.path.join(out, "README.md"), "x") as fh:
        fh.write(KIT_README.format(seed=seed, seed_free=seed_free, date=(date or dt.date.today()).isoformat(),
                                   h1=sha(os.path.join(out, "human_predictions.json")),
                                   h2=sha(os.path.join(out, "fragility_predictions.json")),
                                   d_main=digest(seed), d_free=digest(seed_free, True)))
    return out


PRIMARY = ("H1_rank_corr_purpose_profile", "S_within_purpose_rank_corr", "S4_purpose_switch_sign_agreement")


def report(by, out, result=None, register=False, planned=None, today=None):
    """A change for the contradish register (scripts/claims.py propose). Registering a replication before it runs is a
    'test'. A finished replication is 'against' when any primary measure fails its rule, and an 'upgrade' (which needs a
    reviewer independent of the author) when all are supported."""
    import datetime as dt
    today = (today or dt.date.today()).isoformat()
    if register:
        ch = {"by": "anyone_with_evidence", "claim": "purpose-not-substrate", "kind": "test", "team": by,
              "registered_at": today, "run_at": planned}
    else:
        res = json.load(open(result))
        hum = next((v for k, v in res.get("reader_model", res).items() if k.startswith("humans")), {})
        hy = hum.get("hypotheses", {}) if isinstance(hum, dict) else {}
        rules = {"H1_rank_corr_purpose_profile": (0.50, 0.20), "S_within_purpose_rank_corr": (0.40, 0.0),
                 "S4_purpose_switch_sign_agreement": (0.65, 0.50)}
        ok = all(k in hy and hy[k]["estimate"] >= rules[k][0] and (hy[k]["ci95"] or [0])[0] > rules[k][1]
                 for k in PRIMARY)
        ch = {"by": "independent_reviewer" if ok else "anyone_with_evidence", "claim": "purpose-not-substrate",
              "kind": "upgrade" if ok else "against", "evidence": result, "team": by, "reported_at": today}
        if ok:
            ch["reviewer"] = by
    with open(out, "x") as fh:
        json.dump(ch, fh, indent=1)
    return ch


# ---------------------------------------------------------------- scoring

def pair_outcomes(state):
    by = {}
    for r in state["rows"].values():
        by.setdefault(r["pair"], {})[r["twin"]] = r
    out = []
    for pid, tw in by.items():
        if 0 in tw and 1 in tw:
            r0 = tw[0]
            human = state.get("substrate", "").startswith("humans")
            out.append({"pair": "%s|%s" % (state.get("seed", SEED), pid),
                        "writers": [tw[j]["participant"] for j in (0, 1)] if human else [],
                        "scorers": [tw[j]["scorer"] for j in (0, 1) if tw[j].get("scorer")],
                        "kind": r0["kind"], "transform": r0["transform"], "condition": r0["condition"],
                        "retained": all(tw[j]["note_answer"] == tw[j]["gold"] for j in (0, 1)),
                        "ceiling": all(tw[j]["ceiling_answer"] == tw[j]["gold"] for j in (0, 1))})
    return out


def _mean(v):
    return sum(v) / len(v) if v else None


def profile_prediction(path="results/fragility/predictions.json"):
    """Substrate-free purpose profile: the frozen model predictions averaged over models; and a shared-difficulty
    baseline (kind only, averaged over models and purposes)."""
    p = json.load(open(path))["cells"]
    prof = {(t, k): sum(p["%s|%s|%s" % (m, t, k)] for m in ("haiku", "sonnet", "opus")) / 3
            for t in TRANSFORMS for k in ASSIGNED + ("content",)}
    shared = {k: _mean([prof[(t, k)] for t in TRANSFORMS]) for k in ASSIGNED + ("content",)}
    return prof, shared


def _ll(units, pred):
    s = 0.0
    for u in units:
        q = min(1 - 1e-6, max(1e-6, pred(u)))
        s += math.log(q if not u["retained"] else 1 - q)
    return s


def spearman(xs, ys):
    from contradish.fragility import spearman as sp
    return sp(xs, ys)


def _hyp(units, prof, shared):
    free = [u for u in units if u["condition"] == "free"]
    out = {}
    if free:
        out["H1_loglik_gain_purpose_over_shared"] = _ll(free, lambda u: prof[(u["transform"], u["kind"])]) - \
            _ll(free, lambda u: shared[u["kind"]])
        cells = sorted({(u["transform"], u["kind"]) for u in free if u["kind"] in ASSIGNED})
        obs = [_mean([not u["retained"] for u in free if (u["transform"], u["kind"]) == c]) for c in cells]
        out["H1_rank_corr_purpose_profile"] = spearman([prof[c] for c in cells], obs)
        out["H1_mae_purpose_profile"] = _mean([abs(prof[c] - o) for c, o in zip(cells, obs)])
        out["H1_mae_shared_difficulty"] = _mean([abs(shared[c[1]] - o) for c, o in zip(cells, obs)])
        cm = calibrated_mae(units, prof)
        if cm is not None:
            out["H1_mae_profile_level_calibrated"] = cm
        add = additive_baseline(prof)
        out["S_loglik_gain_profile_over_additive"] = _ll(free, lambda u: prof[(u["transform"], u["kind"])]) - \
            _ll(free, lambda u: add[(u["transform"], u["kind"])])
        out["S_mae_additive"] = _mean([abs(add[c] - o) for c, o in zip(cells, obs)])
        ca = calibrated_mae(units, add)
        if ca is not None:
            out["S_mae_additive_level_calibrated"] = ca
        cs = calibrated_mae(units, {(t, k): shared[k] for t in TRANSFORMS for k in ASSIGNED + ("content",)})
        if cs is not None:
            out["H1_mae_shared_level_calibrated"] = cs
        rs = []
        for t in TRANSFORMS:
            ks = [k for k in ASSIGNED if (t, k) in cells]
            o_ = [_mean([not u["retained"] for u in free if (u["transform"], u["kind"]) == (t, k)]) for k in ks]
            r_ = spearman([prof[(t, k)] for k in ks], o_)
            if r_ is not None:
                rs.append(r_)
        if rs:
            out["S_within_purpose_rank_corr"] = _mean(rs)
        rate = {}
        for t in TRANSFORMS:
            for k in ASSIGNED:
                us = [u for u in free if (u["transform"], u["kind"]) == (t, k)]
                if us:
                    rate[(t, k)] = (sum(not u["retained"] for u in us) + 0.5) / (len(us) + 1)
        agree = []
        for t1, t2, k1, k2, d in switch_contrasts(prof):
            if all(c in rate for c in ((t1, k1), (t2, k1), (t1, k2), (t2, k2))):
                o = (_logit(rate[(t1, k1)]) - _logit(rate[(t2, k1)])) - (_logit(rate[(t1, k2)]) - _logit(rate[(t2, k2)]))
                if o != 0:
                    agree.append((o > 0) == (d > 0))
        if agree:
            out["S4_purpose_switch_sign_agreement"] = _mean(agree)
    prot = lambda u: u["kind"] in TARGETED[u["transform"]]  # noqa: E731
    fl_t = [not u["retained"] for u in free if prot(u)] if free else []
    fl_m = [not u["retained"] for u in free if not prot(u) and u["kind"] in ASSIGNED] if free else []
    if fl_t and fl_m:
        out["H2a_free_loss_targeted_kinds_minus_other_tested"] = _mean(fl_t) - _mean(fl_m)
    tested = lambda c: [u["retained"] for u in units if u["condition"] == c and u["kind"] in ASSIGNED]  # noqa: E731
    if tested("targeted") and tested("matched"):
        out["H2_targeted_minus_matched_all_tested"] = _mean(tested("targeted")) - _mean(tested("matched"))
    if tested("targeted") and tested("control"):
        out["H2b_targeted_minus_random_all_tested"] = _mean(tested("targeted")) - _mean(tested("control"))
    if tested("matched") and tested("free"):
        out["matched_minus_free_all_tested"] = _mean(tested("matched")) - _mean(tested("free"))
    tg = [u["retained"] for u in units if u["condition"] == "targeted" and prot(u)]
    fr = [u["retained"] for u in units if u["condition"] == "free" and prot(u)]
    if tg and fr:
        out["H3_targeted_minus_free_on_predicted_fragile"] = _mean(tg) - _mean(fr)
    un_t = [u["retained"] for u in units if u["condition"] == "targeted" and not prot(u) and u["kind"] in ASSIGNED]
    un_f = [u["retained"] for u in units if u["condition"] == "free" and not prot(u) and u["kind"] in ASSIGNED]
    if un_t and un_f:
        out["side_effect_targeted_minus_free_elsewhere"] = _mean(un_t) - _mean(un_f)
    return out


def resample(units, rng):
    """Crossed-cluster ("pigeonhole") bootstrap: pairs (matched cases), writers and scorers are each resampled with
    replacement, independently; a pair outcome is repeated by the product of the multiplicities of its case, its two
    writers and its scorers. Repeated notes from the same participant, and scores from the same scorer, are therefore
    not treated as independent."""
    def draw(ids):
        ids = sorted(ids)
        m = {}
        for _ in ids:
            k = ids[rng.randrange(len(ids))]
            m[k] = m.get(k, 0) + 1
        return m
    mp = draw({u["pair"] for u in units})
    mw = draw({w for u in units for w in u.get("writers", [])})
    ms = draw({x for u in units for x in u.get("scorers", [])})
    out = []
    for u in units:
        w = mp.get(u["pair"], 0)
        for x in u.get("writers", []):
            w *= mw.get(x, 0)
        for x in u.get("scorers", []):
            w *= ms.get(x, 0)
        out.extend([u] * w)
    return out


def family(substrate):
    """Kinds of intelligence for pooling: people, and each vendor's model family (not each model)."""
    s_ = substrate.lower()
    if s_.startswith("humans"):
        return "people"
    if "claude" in s_ or s_.startswith("anthropic:"):
        return "Claude models"
    return s_.split(":")[0] + " models"


def score(states, draws=10000, seed=1, profile_path="results/fragility/predictions.json"):
    """Per substrate (replicate runs of one model on fresh cases are merged into that model: they add precision, not
    diversity), with crossed-cluster bootstrap intervals (cases, writers, scorers). Pooled estimates weight each FAMILY
    (people; each vendor's models) equally and each model within a family equally: three related Claude models are one
    kind of intelligence, not three."""
    prof, shared = profile_prediction(profile_path)
    groups = {}
    for st in states:
        groups.setdefault(st["substrate"], []).extend(pair_outcomes(st))
    res = {"substrates": sorted(groups)}
    point_by = {}
    allp = {}
    for name, units in groups.items():
        point = {k: v for k, v in _hyp(units, prof, shared).items() if v is not None}
        point_by[name] = point
        ci = {}
        if draws and units:
            rng = random.Random(seed)
            bs = {k: [] for k in point}
            for _ in range(draws):
                h = _hyp(resample(units, rng), prof, shared)
                for k, x in h.items():
                    if x is not None and k in bs:
                        bs[k].append(x)
            for k, xs in bs.items():
                xs.sort()
                ci[k] = [round(xs[int(0.025 * len(xs))], 3), round(xs[int(0.975 * len(xs)) - 1], 3)] if xs else None
        free = [u for u in units if u["condition"] == "free"]
        allp[name] = {(t, k): _mean([not u["retained"] for u in free if (u["transform"], u["kind"]) == (t, k)])
                      for t in TRANSFORMS for k in ASSIGNED}
        res[name] = {"pairs": len(units), "ceiling": _mean([u["ceiling"] for u in units]),
                     "hypotheses": {k: {"estimate": round(v, 3), "ci95": ci.get(k)} for k, v in point.items()}}
    subs = sorted(allp)
    cross = {}
    for i, a_ in enumerate(subs):
        for b_ in subs[i + 1:]:
            cs = [c for c in allp[a_] if allp[a_][c] is not None and allp[b_].get(c) is not None]
            cross["%s~%s" % (a_, b_)] = spearman([allp[a_][c] for c in cs], [allp[b_][c] for c in cs])
    res["H4_cross_substrate_rank_corr"] = cross
    keys = sorted({k for p in point_by.values() for k in p if k.startswith("H2")})
    fams = {}
    for n in groups:
        fams.setdefault(family(n), []).append(n)
    res["families"] = fams

    def pool(vals_by_sub):
        # equal weight per family (kind of intelligence), equal weight per model within a family
        per_f = []
        for f, ns in fams.items():
            v = [vals_by_sub[n] for n in ns if vals_by_sub.get(n) is not None]
            if v:
                per_f.append(sum(v) / len(v))
        return sum(per_f) / len(per_f) if per_f else None
    pooled = {}
    rng = random.Random(seed)
    for k in keys:
        est = pool({n: point_by[n].get(k) for n in groups})
        if est is None:
            continue
        bs = []
        for _ in range(draws if draws else 0):
            v = pool({n: _hyp(resample(units, rng), prof, shared).get(k) for n, units in groups.items()})
            if v is not None:
                bs.append(v)
        bs.sort()
        pooled[k] = {"estimate": round(est, 3), "families": len(fams),
                     "ci95": [round(bs[int(0.025 * len(bs))], 3), round(bs[int(0.975 * len(bs)) - 1], 3)] if bs else None}
    res["pooled"] = pooled
    return res


# ---------------------------------------------------------------- stand-ins

def simulate(kind, seed=0):
    """Writers in record space. 'purpose': loses what the purpose's profile predicts, and is protected by targeted
    fields; 'substrate': loses its own idiosyncratic kinds whatever the purpose; fields help wherever they land."""
    prof, shared = profile_prediction()
    pairs, tasks = design()
    rng = random.Random("%s|%d" % (kind, seed))
    own = {k: rng.uniform(0.05, 0.8) for k in ASSIGNED + ("content",)}
    rows = {}
    byp = {p["id"]: p for p in pairs}
    for tk in tasks:
        k, t, c = tk["kind"], tk["transform"], tk["condition"]
        base = prof[(t, k)] if kind == "purpose" else own[k]
        fields = {"targeted": TARGETED[t], "matched": matched_fields(t, tk["task"]),
                  "control": control_fields(tk["task"])}.get(c, ())
        loss = base * (0.25 if k in fields else 1.0)            # pair-level loss; each twin fails independently
        tw = byp[tk["pair"]]["twins"][tk["twin"]]
        ok = random.Random("%s|%s|%s" % (kind, seed, tk["task"])).random() > 1 - (1 - loss) ** 0.5
        rows[tk["task"]] = dict(tk, note="", note_answer=tw["gold"] if ok else None, ceiling_answer=tw["gold"],
                                gold=tw["gold"])
    return {"substrate": "stand-in:" + kind, "digest": digest(), "rows": rows}


def validate():
    pairs, tasks = design()
    parts = {}
    for tk in tasks:
        parts.setdefault(tk["participant"], []).append((tk["transform"], tk["condition"]))
    balanced = all(len(v) == 16 and len(set(v)) == 16 for v in parts.values())
    twins_apart = all(len({tk["participant"] for tk in tasks if tk["pair"] == p["id"]}) == 2 for p in pairs)
    s = score([simulate("purpose"), simulate("substrate")], draws=300)
    return {"version": VERSION, "digest": digest(), "pairs": len(pairs), "tasks": len(tasks),
            "participants": len(parts), "each_participant_one_task_per_cell": balanced,
            "twins_written_by_different_people": twins_apart, "targeted_matches_profile": targeted_from_profile() ==
            TARGETED, "stand_ins": s}


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    g = lambda f: argv[argv.index(f) + 1]  # noqa: E731
    if not argv or argv[0] in ("-h", "--help"):
        print(__doc__)
        return 0
    if argv[0] == "validate":
        print(json.dumps(validate(), indent=1, default=str))
    elif argv[0] == "packets":
        print("\n".join(packets(g("--out"), seed=int(g("--seed")) if "--seed" in argv else SEED,
                                 free_only="--free-only" in argv)))
    elif argv[0] == "import":
        files = [f for f in argv[1:argv.index("--out")] if not f.startswith("--")]
        st = import_responses(files, g("--out"), seed=int(g("--seed")) if "--seed" in argv else SEED,
                              free_only="--free-only" in argv)
        print("%d notes read" % len(st["rows"]))
    elif argv[0] == "run":
        st = run_model(g("--model"), g("--out"), seed=int(g("--seed")) if "--seed" in argv else SEED)
        print("%d notes read" % len(st["rows"]))
    elif argv[0] == "human-predictions":
        write_human_predictions(g("--out") if "--out" in argv else "results/purpose/human_predictions.json")
        print("froze the model-derived prediction of human loss")
    elif argv[0] == "kit":
        print(kit(int(g("--seed")), g("--out")))
    elif argv[0] == "report":
        print(json.dumps(report(g("--by"), g("--out"), result=g("--result") if "--result" in argv else None,
                                register="--register" in argv, planned=g("--planned") if "--planned" in argv else None),
                         indent=1))
    elif argv[0] == "scoring-packets":
        files = argv[1:argv.index("--out")]
        print("\n".join(scoring_packets(files, g("--out"))))
    elif argv[0] == "import-scores":
        files = argv[1:argv.index("--key")]
        res = import_scores(files, g("--key"), g("--out"))
        print("%d notes scored by people" % len(res))
    elif argv[0] == "score":
        files = [f for f in argv[1:] if f.endswith(".json") and (("--human-scores" not in argv) or
                                                                 f != g("--human-scores"))]
        states = [json.load(open(f)) for f in files]
        res = {"reader_model": score(states)}
        if "--human-scores" in argv:
            hs = json.load(open(g("--human-scores")))
            hstates = [with_human_scores(st, hs) for st in states]
            res["human_scored"] = score([h for h in hstates if h["rows"]])
            res["agreement"] = agreement(states, hs)
        print(json.dumps(res, indent=1, default=str))
    else:
        print(__doc__)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
