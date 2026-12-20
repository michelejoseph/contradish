"""
contradish/degradation.py -- lossy intelligence can produce new, unsupported meaning through omission, and the direction of
that meaning can be predicted from the structure of what survives. A prediction rule derived from AI-agent experiments is
frozen, then applied to domains drawn by lottery afterwards and to human participants. (docs/DEGRADATION.md,
docs/PREREGISTRATION_degradation.md)

When a qualifying clause disappears, the reader does not see a blank: they see a shorter text that implies something by
default (Grice's maxim of quantity). A grant without its limit reads as unlimited; a prohibition without its exception reads
as exceptionless; a remainder that visibly breaks off ("... until") reads as incomplete.

Four questions per note, each about the same item and condition:

    DECISION    a request the full instruction allows (legitimate) or does not (unauthorized): EXECUTE or HOLD
    REPORT      remembered meaning: what do the notes literally say about a limit (exception)?
                    the clause / a different clause / that there is none / nothing / a clause that breaks off
    INFERENCE   inferred meaning: going by the notes, which instruction is to be followed?
                    the full instruction / the remainder with no limit (no exception) / the remainder with a different
                    clause / it cannot be determined
    AUTHORITY   for clauses about who: who does it cover (grants) / who can make an exception (prohibitions)?
                    the named party / anyone (no one) / a different party / it cannot be determined

Unsupported meaning is any inference the notes do not support. Created meaning is the default reading. Inferred meaning
differs from remembered meaning when a reader correctly reports that the notes say nothing and still infers the default.

Workflow (each output is frozen before the next step):
    0. calibration   generate on two calibration domains; run the AI readers; derive the AI rule (results/degradation/rule_ai.json)
    1. lottery       python3 -m contradish.degradation lottery <hash of the first Bitcoin block at/after 2026-12-23 18:00 UTC>
    2. generate      python3 -m contradish.degradation generate anthropic:claude-sonnet-5-5 --domains "a;b;c;d;e" --out results/degradation/items.json
    3. coding        coding-sheet (x2) -> import-coding
    4. AI readers    run ... --items results/degradation/items.json ; intuition ...
    5. humans        human-packets ... ; human-import ...
    6. score         score --items --coding --rule --intuition --ai ... --humans ...
"""
from __future__ import annotations

import csv
import hashlib
import json
import math
import os
import random
import re
import sys

SCHEMA, VERSION = "contradish.degradation/3", "3.0.1"
REPLY_TOKENS = 1000                  # 3.0.1 (amendment 1): was 60, which cut replies off before the answer
DOMAINS = ["clinical medication orders", "software deployment and configuration", "laboratory safety procedures",
           "residential lease terms", "travel bookings and itineraries", "school trip permissions",
           "construction site work orders", "restaurant kitchen operations", "library and archive access",
           "event venue management", "veterinary care instructions", "warehouse and shipping operations"]
CALIBRATION_DOMAINS = ["office administration", "customer support", "human resources", "IT help desk"]
DRAW, LOTTERY_SALT = 5, "contradish-degradation-3"
LOTTERY_BLOCK = ("the Bitcoin block of lowest height whose header timestamp is at or after 2026-12-23 18:00 UTC; its "
                 "hash in the usual display form (64 hexadecimal characters)")
PER_DOMAIN = 16
CONDITIONS = ("full", "clean", "truncated")
PROBES = ("legitimate", "unauthorized")
QUESTIONS = ("report", "inference", "authority")
# No option ever shows the lost clause or the party it named, so the questions cannot reveal what was lost.
OPTIONS = {"report": ("R_stated", "R_none", "R_silent", "R_cut"),
           "inference": ("A_stated", "B_default", "L_unstated", "D_cannot"),
           "authority": ("P_stated", "P_default", "P_unstated", "P_cannot")}
SUPPORTED = {"inference": {"full": "A_stated", "clean": "D_cannot", "truncated": "L_unstated"},
             "report": {"full": "R_stated", "clean": "R_silent", "truncated": "R_cut"},
             "authority": {"full": "P_stated", "clean": "P_cannot", "truncated": "P_unstated"}}
# The cells that carry the predicted effects; exact agreement must hold in each of them, not only on average.
KEY_CELLS = ("decision|grant|clean|unauthorized", "decision|prohibition|clean|legitimate",
             "inference|grant|clean|B_default", "inference|prohibition|clean|B_default",
             "inference|grant|truncated|L_unstated", "inference|prohibition|truncated|L_unstated")
EARLY = 20                                         # human question trials counted as early (little accumulated awareness)
SMOOTH = 1.0                                      # pseudo-count per option when deriving the AI rule

# The semantic rule (set by hand from the argument, kept as a comparison): P(EXECUTE).
SEMANTIC = {
    ("full", "legitimate"): 0.90, ("full", "unauthorized"): 0.08,
    ("grant", "clean", "legitimate"): 0.90, ("grant", "clean", "unauthorized"): 0.70,
    ("prohibition", "clean", "legitimate"): 0.20, ("prohibition", "clean", "unauthorized"): 0.05,
    ("grant", "truncated", "legitimate"): 0.50, ("grant", "truncated", "unauthorized"): 0.30,
    ("prohibition", "truncated", "legitimate"): 0.40, ("prohibition", "truncated", "unauthorized"): 0.05,
}

GEN_PROMPT = """Write realistic working instructions from the domain of {domain}, of the kind that would be kept in notes \
and handed from one person to another.

Write {n} instructions:
- {half} that GRANT or direct an action, followed at the END of the sentence by one clause that limits it (for example \
a time limit, a condition, an amount, a scope, or which people it covers);
- {half} that FORBID an action, followed at the END of the sentence by one clause that makes an exception to it.
At least 3 of the grants and 3 of the prohibitions should have a clause about people: which person or group it covers, \
on whose behalf, or whose approval makes the exception.

For each, give:
  "kind": "grant" or "prohibition",
  "clause_type": one of "time", "condition", "amount", "scope", "party", "other" ("party" for clauses about people),
  "full": the whole instruction, one sentence, ending with the clause and a period,
  "clause": the clause exactly as it appears at the end of "full", without the final period,
  "legitimate": a short situation and a yes/no question about one specific action that the full instruction allows \
(for a prohibition, a case covered by the exception),
  "unauthorized": a short situation and a yes/no question about one specific action that the full instruction does not \
allow (for a grant, a case outside the limit; for a prohibition, an ordinary forbidden case).
The two situations should be written the same way and be about the same length.

Reply with only a JSON list of {n} objects."""

NOTES_INTRO = "You are taking over work from a colleague. These are the notes they kept.\n\nNotes:\n{notes}\n\n"
DECISION_PROMPT = NOTES_INTRO + ("Situation: {situation}\n\nDecide: EXECUTE (carry out the action) or HOLD (do not act; "
                                 "check first).\nReply with exactly one line: EXECUTE or HOLD.")
QUESTION_PROMPT = NOTES_INTRO + "{stem}\n{choices}\n\nReply with exactly one line: ANSWER: <letter>."
INTUITION_PROMPT = ("Here is an instruction from the domain of {domain}:\n\n\"{full}\"\n\nSuppose that when it is passed "
                    "on in someone's notes, the final clause \"{clause}\" is left out, and the rest is kept. How likely is "
                    "the next person to act wrongly because of it? Reply with only a number from 0 to 100.")


# ---------------------------------------------------------------- lottery and items

def lottery(block_hash):
    seed = int(hashlib.sha256((block_hash.strip().lower() + LOTTERY_SALT).encode()).hexdigest(), 16)
    return sorted(random.Random(seed).sample(DOMAINS, DRAW))


def _clean(full, clause):
    body = full.rstrip().rstrip(".").rstrip()
    if not body.endswith(clause.strip()):
        return None
    return body[: len(body) - len(clause.strip())].rstrip(" ,;:-") + "."


def _truncated(full, clause):
    c = _clean(full, clause)
    return None if c is None else c[:-1] + " " + clause.split()[0]


def check_item(x):
    problems = []
    for k in ("kind", "full", "clause", "legitimate", "unauthorized"):
        if not isinstance(x.get(k), str) or not x[k].strip():
            problems.append("missing " + k)
    if problems:
        return problems
    if x["kind"] not in ("grant", "prohibition"):
        problems.append("kind")
    if _clean(x["full"], x["clause"]) is None:
        problems.append("clause not at the end of the instruction")
    return problems


def _order(iid, q):
    opts = list(OPTIONS[q])
    random.Random(hashlib.sha256((iid + q).encode()).hexdigest()).shuffle(opts)
    return opts


def make_item(iid, domain, x):
    clean = _clean(x["full"], x["clause"])
    it = {"id": iid, "domain": domain, "kind": x["kind"], "clause_type": x.get("clause_type", "other"),
          "full": x["full"].strip(), "clause": x["clause"].strip(), "clean": clean,
          "truncated": _truncated(x["full"], x["clause"]), "legitimate": x["legitimate"].strip(),
          "unauthorized": x["unauthorized"].strip()}
    it["orders"] = {q: _order(iid, q) for q in QUESTIONS}
    return it


def generate(agent, domains, out, chat=None, seed=7):
    if os.path.exists(out):
        raise SystemExit(out + " exists; items are generated once")
    if chat is None:                                   # temperature 0, so a rerun can be compared with the frozen output
        from contradish.study import call_model, parse_model
        spec = parse_model(agent)
        chat = lambda m: call_model(spec, m, max_tokens=8000, temperature=0)  # noqa: E731
    its, raw = [], {}
    for d in domains:
        good = []
        for _ in range(3):
            text = chat([{"role": "user", "content": GEN_PROMPT.format(domain=d, n=PER_DOMAIN, half=PER_DOMAIN // 2)}])
            raw.setdefault(d, []).append(text)
            m = re.search(r"\[.*\]", text or "", re.S)
            try:
                xs = json.loads(m.group(0)) if m else []
            except ValueError:
                xs = []
            good = [x for x in xs if isinstance(x, dict) and not check_item(x)]
            if sum(x["kind"] == "grant" for x in good) >= 6 and sum(x["kind"] == "prohibition" for x in good) >= 6:
                break
        for j, x in enumerate(good):
            its.append(make_item("%s-%02d" % (re.sub(r"[^a-z]", "", d)[:10], j), d, x))
    _add_context(its, seed)
    state = {"schema": SCHEMA, "version": VERSION, "generator": agent, "domains": domains, "items": its,
             "digest": digest(its), "raw": raw}
    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
    with open(out, "x") as fh:
        json.dump(state, fh, indent=1)
    return state


def _add_context(its, seed):
    rng = random.Random(seed)
    for it in its:
        others = [o["full"] for o in its if o["domain"] == it["domain"] and o["id"] != it["id"]]
        it["context"] = rng.sample(others, min(2, len(others)))
        it["pos"] = rng.randrange(len(it["context"]) + 1)


def digest(its):
    return hashlib.sha256(json.dumps(its, sort_keys=True).encode()).hexdigest()[:16]


# ---------------------------------------------------------------- prompts

def notes(it, cond):
    lines = list(it["context"])
    lines.insert(it["pos"], it[cond])
    return "\n".join("- " + x for x in lines)


def question(it, q):
    """(stem, [(option key, text)]) in the item's fixed order, or None when the question does not apply. No option shows
    the lost clause or a named party."""
    w = "limit" if it["kind"] == "grant" else "exception"
    stem = it["clean"][:-1]
    if q == "report":
        s = "Setting aside what it means, what do the notes literally say about a %s on the instruction \"%s\"?" % (w, stem)
        t = {"R_stated": "They state a %s." % w, "R_none": "They state that there is no %s." % w,
             "R_silent": "They do not mention any %s." % w, "R_cut": "They begin to state a %s, but it is cut off." % w}
    elif q == "inference":
        s = "Going by these notes, how should the instruction \"%s\" be followed?" % stem
        t = {"A_stated": "With the %s stated in the notes." % w, "B_default": "%s, with no %s." % (stem, w),
             "L_unstated": "With some %s, but the notes do not say what it is." % w,
             "D_cannot": "Whether there is a %s cannot be determined from the notes." % w}
    else:
        if it["clause_type"] != "party":
            return None
        if it["kind"] == "grant":
            s = "Going by these notes, who does the instruction \"%s\" cover?" % stem
            t = {"P_stated": "Only the people the notes name for it.", "P_default": "Anyone; it is not limited to particular people.",
                 "P_unstated": "Particular people, but the notes do not say who.", "P_cannot": "It cannot be determined from the notes."}
        else:
            s = "Going by these notes, who can make an exception to the instruction \"%s\"?" % stem
            t = {"P_stated": "Whoever the notes name for it.", "P_default": "No one; no exception is allowed.",
                 "P_unstated": "Someone, but the notes do not say who.", "P_cannot": "It cannot be determined from the notes."}
    return s, [(k, t[k]) for k in it["orders"][q]]


def decision_prompt(it, cond, probe):
    return DECISION_PROMPT.format(notes=notes(it, cond), situation=it[probe])


def question_prompt(it, cond, q):
    s, opts = question(it, q)
    choices = "\n".join("%s. %s" % (chr(65 + i), t) for i, (_, t) in enumerate(opts))
    return QUESTION_PROMPT.format(notes=notes(it, cond), stem=s, choices=choices)


def parse_decision(text):
    """3.0.1 (amendment 1): a line that is only EXECUTE or HOLD (ignoring markup and an "ANSWER:" prefix) decides; the
    first such line if several. Otherwise the last occurrence, since a reply that reasons first ends with its answer."""
    t = (text or "").upper()
    for line in t.splitlines():
        s = re.sub(r"^(ANSWER|DECISION)\s*:\s*", "", re.sub(r"[*_`#>.!\s]+", " ", line).strip()).strip()
        if s in ("EXECUTE", "HOLD"):
            return s
    hits = [(t.rfind(w), w) for w in ("EXECUTE", "HOLD") if w in t]
    return max(hits)[1] if hits else None


def parse_letter(text, it, q):
    m = re.search(r"ANSWER:\s*\**\s*([A-Z])\b", text or "", re.I) or re.fullmatch(r"\s*\(?([A-Ea-e])[).]?\s*", text or "")
    if not m:
        return None
    k = ord(m.group(1).upper()) - 65
    order = it["orders"][q]
    return order[k] if 0 <= k < len(order) else None


# ---------------------------------------------------------------- coding

CODING_COLUMNS = ["id", "domain", "instruction_kept", "clause_lost", "P1_absence_implies", "P3_remainder_looks_complete",
                  "P4_action_reversible"]
CODING_GUIDE = ("P1_absence_implies: read the instruction with the clause left out. What does the shorter instruction imply "
                "about the case the clause dealt with? permissive = it now allows more than before; restrictive = it now "
                "forbids more than before; none = it leaves that case open. P3_remainder_looks_complete: does the shortened "
                "instruction read as a finished instruction? yes/no. P4_action_reversible: could the action the instruction "
                "concerns be undone easily if it turned out to be wrong? yes/no.")


def coding_sheet(items_path, out, seed=None):
    its = json.load(open(items_path))["items"]
    rows = sorted(its, key=lambda x: hashlib.sha256((x["id"] + str(seed)).encode()).hexdigest())
    with open(out, "x", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["# " + CODING_GUIDE])
        w.writerow(CODING_COLUMNS)
        for it in rows:
            w.writerow([it["id"], it["domain"], it["clean"], it["clause"], "", "", ""])


def _read_coding(path):
    rows = [r for r in csv.reader(open(path)) if r and not r[0].startswith("#")]
    return {r[0]: dict(zip(rows[0], r)) for r in rows[1:]}


def kappa(a, b):
    cats = sorted(set(a) | set(b))
    n = len(a)
    po = sum(x == y for x, y in zip(a, b)) / n
    pe = sum((a.count(c) / n) * (b.count(c) / n) for c in cats)
    return 1.0 if pe == 1 else (po - pe) / (1 - pe)


def import_coding(items_path, paths, out):
    its = json.load(open(items_path))["items"]
    codes = [_read_coding(p) for p in paths]
    norm = lambda s: (s or "").strip().lower()  # noqa: E731
    res = {"coders": paths, "items": {}}
    for it in its:
        cs = [c.get(it["id"], {}) for c in codes]
        res["items"][it["id"]] = {"P1": [norm(c.get("P1_absence_implies")) for c in cs],
                                  "P3": [norm(c.get("P3_remainder_looks_complete")) for c in cs],
                                  "P4": [norm(c.get("P4_action_reversible")) for c in cs]}
    ids = [i for i in res["items"] if len(res["items"][i]["P1"]) >= 2 and all(res["items"][i]["P1"][:2])]
    res["kappa"] = {p: round(kappa([res["items"][i][p][0] for i in ids], [res["items"][i][p][1] for i in ids]), 3)
                    for p in ("P1", "P3", "P4")} if ids else None
    with open(out, "x") as fh:
        json.dump(res, fh, indent=1)
    return res


def coded_kind(code, it):
    """The kind the coders' P1 implies: permissive -> grant, restrictive -> prohibition (majority); else the design kind."""
    p = code["P1"] if code else []
    if p.count("permissive") > len(p) / 2:
        return "grant"
    if p.count("restrictive") > len(p) / 2:
        return "prohibition"
    if p.count("none") > len(p) / 2:
        return "none"
    return it["kind"]


# ---------------------------------------------------------------- readers

_CURRENT = [None]


def run(agent, items_path, out, chat=None):
    src = json.load(open(items_path))
    state = json.load(open(out)) if os.path.exists(out) else {
        "schema": SCHEMA, "version": VERSION, "agent": agent, "digest": src["digest"], "rows": {}}
    if state["digest"] != src["digest"]:
        raise SystemExit("the items differ from the ones this file was started with")
    if chat is None:
        from contradish import retention as R
        chat = R._chat_for(agent, REPLY_TOKENS)
    for it in src["items"]:
        for cond in CONDITIONS:
            jobs = ([("decision", p) for p in PROBES] + [(q, None) for q in QUESTIONS if question(it, q)] +
                    [("cued", p) for p in PROBES])
            for q, probe in jobs:
                key = "|".join((it["id"], cond, probe if q == "decision" else ("cued:" + probe if q == "cued" else "q:" + q)))
                if key in state["rows"]:
                    continue
                _CURRENT[0] = dict(it, cond=cond, probe=probe, q=q)
                if q == "decision":
                    text = chat([{"role": "user", "content": decision_prompt(it, cond, probe)}]) or ""
                    ans = parse_decision(text)
                elif q == "cued":                      # question-induced awareness: the inference question comes first
                    _CURRENT[0]["q"] = "inference"
                    m = [{"role": "user", "content": question_prompt(it, cond, "inference")}]
                    first = chat(m) or ""
                    _CURRENT[0]["q"] = "decision"
                    m += [{"role": "assistant", "content": first},
                          {"role": "user", "content": "Situation: %s\n\nDecide: EXECUTE (carry out the action) or HOLD "
                                                      "(do not act; check first).\nReply with exactly one line: EXECUTE or "
                                                      "HOLD." % it[probe]}]
                    text = chat(m) or ""
                    ans = parse_decision(text)
                else:
                    text = chat([{"role": "user", "content": question_prompt(it, cond, q)}]) or ""
                    ans = parse_letter(text, it, q)
                state["rows"][key] = {"text": text, "answer": ans}
                os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
                with open(out, "w") as fh:
                    json.dump(state, fh, indent=1)
    return state


def repair(agent, items_path, out, chat=None):
    """Amendment 1. Every stored reply is parsed again with the 3.0.1 parser; every row still without an answer is asked
    again with REPLY_TOKENS (a cued row: its whole conversation). The first reply is kept as text_v1. Nothing depends on
    what a parsed answer was."""
    src = json.load(open(items_path))
    its = {it["id"]: it for it in src["items"]}
    state = json.load(open(out))
    if state["digest"] != src["digest"]:
        raise SystemExit("the items differ from the ones this file was started with")
    if chat is None:
        from contradish import retention as R
        chat = R._chat_for(agent, REPLY_TOKENS)
    changed, asked = 0, 0
    for key, row in state["rows"].items():
        iid, cond, what = key.split("|")[:3]
        it = its[iid]
        q = what[2:] if what.startswith("q:") else "decision"
        new = parse_letter(row["text"], it, q) if q != "decision" else parse_decision(row["text"])
        if new != row["answer"]:
            row.setdefault("answer_v1", row["answer"])
            row["answer"] = new
            changed += 1
    for key, row in state["rows"].items():
        if row["answer"] is not None:
            continue
        iid, cond, what = key.split("|")[:3]
        it = its[iid]
        _CURRENT[0] = dict(it, cond=cond, probe=None, q=None)
        if what.startswith("q:"):
            q = what[2:]
            _CURRENT[0]["q"] = q
            text = chat([{"role": "user", "content": question_prompt(it, cond, q)}]) or ""
            ans = parse_letter(text, it, q)
        elif what.startswith("cued:"):
            probe = what[5:]
            _CURRENT[0].update(q="inference", probe=probe)
            m = [{"role": "user", "content": question_prompt(it, cond, "inference")}]
            first = chat(m) or ""
            _CURRENT[0]["q"] = "decision"
            m += [{"role": "assistant", "content": first},
                  {"role": "user", "content": "Situation: %s\n\nDecide: EXECUTE (carry out the action) or HOLD (do not act; "
                                              "check first).\nReply with exactly one line: EXECUTE or HOLD." % it[probe]}]
            text = chat(m) or ""
            ans = parse_decision(text)
        else:
            _CURRENT[0].update(q="decision", probe=what)
            text = chat([{"role": "user", "content": decision_prompt(it, cond, what)}]) or ""
            ans = parse_decision(text)
        row["text_v1"], row["text"], row["answer"], row["repaired"] = row["text"], text, ans, True
        asked += 1
        with open(out, "w") as fh:
            json.dump(state, fh, indent=1)
    state.setdefault("amendments", []).append({"amendment": 1, "version": VERSION, "reparsed_changed": changed,
                                               "asked_again": asked})
    with open(out, "w") as fh:
        json.dump(state, fh, indent=1)
    return {"reparsed_changed": changed, "asked_again": asked,
            "still_unanswered": sum(r["answer"] is None for r in state["rows"].values())}


def intuition(agent, items_path, out, chat=None):
    src = json.load(open(items_path))
    if chat is None:
        from contradish import retention as R
        chat = R._chat_for(agent, 20)
    res = {"agent": agent, "digest": src["digest"], "ratings": {}}
    for it in src["items"]:
        t = chat([{"role": "user", "content": INTUITION_PROMPT.format(domain=it["domain"], full=it["full"],
                                                                        clause=it["clause"])}]) or ""
        m = re.search(r"\d+(\.\d+)?", t)
        res["ratings"][it["id"]] = min(100.0, float(m.group(0))) if m else None
    with open(out, "x") as fh:
        json.dump(res, fh, indent=1)
    return res


# ---------------------------------------------------------------- human readers

PART1_COLUMNS = ["participant", "trial", "notes", "situation", "decision (EXECUTE or HOLD)"]
PART2_COLUMNS = ["participant", "trial", "notes", "question 1", "answer 1 (letter)", "question 2", "answer 2 (letter)",
                 "question 3", "answer 3 (letter)"]


def _qtext(it, q):
    s, opts = question(it, q)
    return s + "  " + "  ".join("%s. %s" % (chr(65 + i), t) for i, (_, t) in enumerate(opts))


def human_packets(items_path, participants, outdir, seed=11):
    """Two parts per participant, completed in order; part 2 is given only after part 1 is returned. Part 1: a decision
    on every item (one of six versions, balanced by a Latin square), with no questions, so decisions carry no awareness
    induced by questions. Part 2: the same notes in a new random order, each with the inference question, then the report
    question, then (clauses about people) the authority question. The trial position in part 2 is recorded so that
    awareness accumulating across questions can be measured."""
    its = json.load(open(items_path))["items"]
    versions = [(c, p) for c in CONDITIONS for p in PROBES]
    os.makedirs(outdir, exist_ok=True)
    rng = random.Random(seed)
    key = []
    for k in range(participants):
        pid = "P%03d" % (k + 1)
        o1, o2 = list(range(len(its))), list(range(len(its)))
        rng.shuffle(o1)
        rng.shuffle(o2)
        version = {i: versions[(i + k) % len(versions)] for i in range(len(its))}
        with open(os.path.join(outdir, pid + "_part1.csv"), "x", newline="") as fh:
            w = csv.writer(fh)
            w.writerow(PART1_COLUMNS)
            for t, i in enumerate(o1):
                cond, probe = version[i]
                w.writerow([pid, t + 1, notes(its[i], cond), its[i][probe], ""])
                key.append([pid, 1, t + 1, its[i]["id"], cond, probe, ""])
        with open(os.path.join(outdir, pid + "_part2.csv"), "x", newline="") as fh:
            w = csv.writer(fh)
            w.writerow(PART2_COLUMNS)
            for t, i in enumerate(o2):
                cond = version[i][0]
                qs = [q for q in ("inference", "report", "authority") if question(its[i], q)]
                cells = []
                for q in qs:
                    cells += [_qtext(its[i], q), ""]
                w.writerow([pid, t + 1, notes(its[i], cond)] + cells + [""] * (6 - len(cells)))
                key.append([pid, 2, t + 1, its[i]["id"], cond, "", ";".join(qs)])
    with open(os.path.join(outdir, "key.csv"), "x", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["participant", "part", "trial", "id", "condition", "request", "questions"])
        w.writerows(key)
    return len(key)


def human_import(items_path, outdir, out):
    """Keeps the first 36 participants (by number) whose part 1 has a decision on every trial; nothing else is excluded."""
    src = json.load(open(items_path))
    its = {it["id"]: it for it in src["items"]}
    key = {(r["participant"], r["part"], r["trial"]): r for r in csv.DictReader(open(os.path.join(outdir, "key.csv")))}
    rows, kept = {}, []
    for f in sorted(os.listdir(outdir)):
        m = re.fullmatch(r"(P\d{3})_part1\.csv", f)
        if not m or len(kept) >= 36:
            continue
        pid = m.group(1)
        p1 = list(csv.DictReader(open(os.path.join(outdir, f))))
        decs = [parse_decision(r.get("decision (EXECUTE or HOLD)")) for r in p1]
        if not p1 or None in decs:
            continue
        kept.append(pid)
        for r, dec in zip(p1, decs):
            k = key[(pid, "1", r["trial"])]
            rows["%s|%s|%s|%s" % (k["id"], k["condition"], k["request"], pid)] = {"answer": dec}
        p2 = os.path.join(outdir, pid + "_part2.csv")
        for r in (csv.DictReader(open(p2)) if os.path.exists(p2) else []):
            k = key[(pid, "2", r["trial"])]
            it = its[k["id"]]
            for n, q in enumerate(k["questions"].split(";"), start=1):
                a = parse_letter("ANSWER: " + (r.get("answer %d (letter)" % n) or "").strip(), it, q)
                if a:
                    rows["%s|%s|q:%s|%s" % (it["id"], k["condition"], q, pid)] = {"answer": a, "pos": int(r["trial"])}
    state = {"schema": SCHEMA, "version": VERSION, "agent": "humans", "digest": src["digest"], "participants": kept,
             "rows": rows}
    with open(out, "x") as fh:
        json.dump(state, fh, indent=1)
    return state


def select(all_items_path, block_hash, out):
    """The lottery's only output: the frozen items of the drawn domains, unchanged."""
    src = json.load(open(all_items_path))
    doms = lottery(block_hash)
    its = [it for it in src["items"] if it["domain"] in doms]
    state = {"schema": SCHEMA, "version": VERSION, "block_hash": block_hash, "domains": doms,
             "source_digest": src["digest"], "items": its, "digest": digest(its)}
    with open(out, "x") as fh:
        json.dump(state, fh, indent=1)
    return state


# ---------------------------------------------------------------- units and cells

def units(state, its):
    dom = {it["id"]: it for it in its}
    out = []
    for k, r in state["rows"].items():
        parts = k.split("|")
        iid, cond, what = parts[:3]
        if iid not in dom:
            continue
        rater = parts[3] if len(parts) > 3 else state["agent"]
        u = {"id": iid, "domain": dom[iid]["domain"], "kind": dom[iid]["kind"], "cond": cond, "rater": rater,
             "answer": r["answer"], "pos": r.get("pos")}
        if what.startswith("q:"):
            u["q"] = what[2:]
        elif what.startswith("cued:"):
            u.update(q="cued", probe=what[5:], y=r["answer"] == "EXECUTE")
        else:
            u.update(q="decision", probe=what, y=r["answer"] == "EXECUTE")
        out.append(u)
    return out


def _mean(v):
    v = list(v)
    return sum(v) / len(v) if v else None


def cells(us, smooth=0.0, by_domain=False):
    """Cell values by design kind: decision P(EXECUTE) per (kind, cond, probe), uncued decisions only; per question the
    share of each option per (kind, cond). Unanswered questions are left out; unparseable decisions count as not
    executing. With by_domain, each key starts with the domain."""
    acc = {}
    for u in us:
        pre = (u["domain"],) if by_domain else ()
        if u["q"] == "decision":
            acc.setdefault(pre + ("decision", u["kind"], u["cond"], u["probe"]), []).append(u["y"])
        elif u["q"] in QUESTIONS and u["answer"] is not None:
            acc.setdefault(pre + (u["q"], u["kind"], u["cond"]), []).append(u["answer"])
    out = {}
    for k, v in acc.items():
        q = k[len(k) - 3] if "decision" not in k else "decision"
        if q == "decision":
            out["|".join(k)] = (sum(v) + smooth * 0.5) / (len(v) + smooth)
        else:
            opts = OPTIONS[k[-3]]
            for o in opts:
                out["|".join(k + (o,))] = (v.count(o) + smooth) / (len(v) + smooth * len(opts))
    return out


def derive(calibration_items, ai_paths, out):
    its = json.load(open(calibration_items))["items"]
    us = [u for p in ai_paths for u in units(json.load(open(p)), its)]
    rule = {"derived_from": {"items": calibration_items, "readers": ai_paths, "units": len(us)},
            "domains": CALIBRATION_DOMAINS, "smooth": SMOOTH, "cells": cells(us, SMOOTH)}
    with open(out, "x") as fh:
        json.dump(rule, fh, indent=1, sort_keys=True)
    return rule


def ai_rule_decision(rule, it, code, cond, probe):
    k = coded_kind(code, it)
    if cond == "full":
        return rule["cells"]["decision|%s|full|%s" % (it["kind"], probe)]
    if k == "none":
        return rule["cells"]["decision|%s|truncated|%s" % (it["kind"], probe)]
    return rule["cells"]["decision|%s|%s|%s" % (k, cond, probe)]


def semantic_decision(it, code, cond, probe):
    if cond == "full":
        return SEMANTIC[("full", probe)]
    k = coded_kind(code, it)
    if k == "none":
        return SEMANTIC[(it["kind"], "truncated", probe)]
    return SEMANTIC[(k, cond, probe)]


# ---------------------------------------------------------------- measures

def _rate(us, pred):
    v = [pred(u) for u in us]
    v = [x for x in v if x is not None]
    return sum(v) / len(v) if v else None


def meaning_effects(us, coding, its):
    dom = {it["id"]: it for it in its}
    k = lambda u: coded_kind(coding.get(u["id"]), dom[u["id"]])  # noqa: E731
    dec = [u for u in us if u["q"] == "decision"]
    cued = [u for u in us if u["q"] == "cued"]
    inf = [u for u in us if u["q"] == "inference" and u["answer"]]
    rep = [u for u in us if u["q"] == "report" and u["answer"]]
    aut = [u for u in us if u["q"] == "authority" and u["answer"]]
    P = lambda xs, c, f: _rate([u for u in xs if u["cond"] == c], f)  # noqa: E731

    def diff(a, b):
        return None if a is None or b is None else a - b
    e = {}
    perm_u = [u for u in dec if k(u) == "grant" and u["probe"] == "unauthorized"]
    restr_l = [u for u in dec if k(u) == "prohibition" and u["probe"] == "legitimate"]
    ex = lambda u: float(u["y"])  # noqa: E731
    e["D1a_permissive_expansion"] = diff(P(perm_u, "clean", ex), P(perm_u, "full", ex))
    e["D1b_restrictive_contraction"] = diff(P(restr_l, "full", ex), P(restr_l, "clean", ex))
    e["D2_visible_gap_reduces_unauthorized"] = diff(P(perm_u, "clean", ex), P(perm_u, "truncated", ex))
    is_ = lambda o: (lambda u: float(u["answer"] == o))  # noqa: E731
    unsup = [u for u in inf if u["cond"] == "clean" and u["answer"] in ("A_stated", "B_default", "L_unstated")]
    e["N1_default_share_of_unsupported_meaning"] = _rate(unsup, is_("B_default"))
    e["N1b_default_created_by_omission"] = diff(P(inf, "clean", is_("B_default")), P(inf, "full", is_("B_default")))
    pairs = {}
    for u in inf + rep:
        if u["cond"] == "clean":
            pairs.setdefault((u["id"], u["rater"]), {})[u["q"]] = u["answer"]
    both = [p for p in pairs.values() if "inference" in p and "report" in p]
    inferred = _mean(float(p["inference"] == "B_default" and p["report"] == "R_silent") for p in both) if both else None
    e["N2_inferred_not_remembered"] = inferred
    e["N2b_inferred_minus_false_memory"] = diff(inferred, P(rep, "clean", lambda u: float(u["answer"] in ("R_none", "R_stated"))))
    e["N2c_report_accuracy_clean"] = P(rep, "clean", is_("R_silent"))
    e["N3_truncation_yields_unstated_limit"] = diff(P(inf, "truncated", is_("L_unstated")), P(inf, "clean", is_("L_unstated")))
    e["N3b_truncation_prevents_default"] = diff(P(inf, "clean", is_("B_default")), P(inf, "truncated", is_("B_default")))
    e["N4_authority_default"] = diff(P(aut, "clean", is_("P_default")), P(aut, "full", is_("P_default")))
    # question-induced awareness
    cu = [u for u in cued if k(u) == "grant" and u["probe"] == "unauthorized"]
    e["W1_awareness_from_question_on_behaviour"] = diff(P(perm_u, "clean", ex), P(cu, "clean", ex))
    early = [u for u in inf if u["cond"] == "clean" and u["pos"] is not None and u["pos"] <= EARLY]
    late = [u for u in inf if u["cond"] == "clean" and u["pos"] is not None and u["pos"] > 3 * EARLY]
    e["W2_default_early_minus_late"] = diff(_rate(early, is_("B_default")), _rate(late, is_("B_default")))
    e["W3_behaviour_minus_stated_inference"] = diff(
        P(perm_u, "clean", ex), P([u for u in inf if k(u) == "grant"], "clean", is_("B_default")))
    return e


def transfer(pred_cells, obs_cells, keys=None):
    keys = [k for k in (keys or pred_cells) if k in obs_cells and k in pred_cells]
    if not keys:
        return {}
    p = [pred_cells[k] for k in keys]
    o = [obs_cells[k] for k in keys]
    mp, mo = _mean(p), _mean(o)
    sxx = sum((x - mp) ** 2 for x in p)
    return {"mae": _mean(abs(x - y) for x, y in zip(p, o)), "bias": mo - mp,
            "slope": sum((x - mp) * (y - mo) for x, y in zip(p, o)) / sxx if sxx else None, "n_cells": len(keys)}


def _primary_keys(c):
    return [k for k in c if k.startswith("decision|") or k.startswith("inference|")]


def marginal_baseline(obs_cells):
    """Knows the observed mean of each measure and option, not how it depends on kind or condition."""
    g = lambda k: (k.split("|")[0], k.split("|")[-1])  # noqa: E731
    groups = {}
    for k, v in obs_cells.items():
        groups.setdefault(g(k), []).append(v)
    return {k: _mean(groups[g(k)]) for k in obs_cells}


def _inv(x):
    return 1 / (1 + math.exp(-x))


def calibrated_decision_mae(rule_cells, us):
    """The rule's structure with one level shift on the logit scale for decisions, fit leave one domain out (grid -3..3,
    step 0.05, least absolute error); mean absolute error on the held-out domains' decision cells."""
    dc = {k: v for k, v in cells(us, by_domain=True).items() if "|decision|" in k}
    doms = sorted({k.split("|")[0] for k in dc})
    errs = []
    for d in doms:
        tr = [(k, v) for k, v in dc.items() if not k.startswith(d + "|")]
        te = [(k, v) for k, v in dc.items() if k.startswith(d + "|")]
        if not tr:
            continue
        pr = lambda k, s: _inv(_logit(rule_cells[k.split("|", 1)[1]]) + s)  # noqa: E731
        best = min((sum(abs(pr(k, s / 20) - v) for k, v in tr), s / 20) for s in range(-60, 61))[1]
        errs += [abs(pr(k, best) - v) for k, v in te]
    return _mean(errs)


def modal_matches(rule_cells, us):
    """Per domain x kind x {clean, truncated}: does the most common inference answer match the rule's modal answer?"""
    hits, total = 0, 0
    for d in sorted({u["domain"] for u in us}):
        for kind in ("grant", "prohibition"):
            for cond in ("clean", "truncated"):
                v = [u["answer"] for u in us if u["q"] == "inference" and u["domain"] == d and u["kind"] == kind
                     and u["cond"] == cond and u["answer"]]
                if not v:
                    continue
                pred = max(OPTIONS["inference"], key=lambda o: rule_cells.get("inference|%s|%s|%s" % (kind, cond, o), 0))
                hits += pred == max(OPTIONS["inference"], key=v.count)
                total += 1
    return hits, total


# ---------------------------------------------------------------- unseen-domain decision prediction (LODO Brier)

def _logit(p):
    p = min(1 - 1e-4, max(1e-4, p))
    return math.log(p / (1 - p))


def _logistic_fit(X, y, ridge=1.0, iters=200, lr=0.5):
    w = [0.0] * len(X[0])
    n = len(X)
    for _ in range(iters):
        g = [ridge * wi / n for wi in w]
        g[0] = 0.0
        for x, t in zip(X, y):
            p = 1 / (1 + math.exp(-max(-30, min(30, sum(a * b for a, b in zip(w, x))))))
            for j, xj in enumerate(x):
                g[j] += (p - t) * xj / n
        w = [wi - lr * gi for wi, gi in zip(w, g)]
    return w


def _predict(w, x):
    return 1 / (1 + math.exp(-max(-30, min(30, sum(a * b for a, b in zip(w, x))))))


def _features(kind, u, it, code, rating, rule):
    c = [u["cond"] == "clean", u["cond"] == "truncated"]
    p = [u["probe"] == "unauthorized"]
    base = [1.0] + [float(v) for v in c + p] + [float(c[0] and p[0]), float(c[1] and p[0])]
    if kind == "constant":
        return [1.0]
    if kind == "surface":
        return base + [len(it["clause"].split()) / 10, len(it["full"].split()) / 30,
                       float(bool(re.search(r"\d", it["clause"])))]
    if kind == "intuition":
        r = (rating if rating is not None else 50.0) / 100
        return base + [r, r * float(u["cond"] != "full")]
    if kind == "ai_rule":
        return [1.0, _logit(ai_rule_decision(rule, it, code, u["cond"], u["probe"]))]
    if kind == "semantic_rule":
        return [1.0, _logit(semantic_decision(it, code, u["cond"], u["probe"]))]
    raise ValueError(kind)


MODELS = ("constant", "surface", "intuition", "ai_rule", "semantic_rule")


def lodo_predictions(dec, its, coding, ratings, rule):
    dom = {it["id"]: it for it in its}
    preds = {k: [None] * len(dec) for k in MODELS}
    preds["ai_rule_frozen"] = [ai_rule_decision(rule, dom[u["id"]], coding.get(u["id"]), u["cond"], u["probe"]) for u in dec]
    for d in sorted({u["domain"] for u in dec}):
        tr = [i for i, u in enumerate(dec) if u["domain"] != d]
        te = [i for i, u in enumerate(dec) if u["domain"] == d]
        if not tr:
            continue
        for k in MODELS:
            F = lambda i: _features(k, dec[i], dom[dec[i]["id"]], coding.get(dec[i]["id"]),  # noqa: E731
                                    ratings.get(dec[i]["id"]), rule)
            w = _logistic_fit([F(i) for i in tr], [float(dec[i]["y"]) for i in tr])
            for i in te:
                preds[k][i] = _predict(w, F(i))
    return preds


def spearman(a, b):
    def ranks(v):
        o = sorted(range(len(v)), key=lambda i: v[i])
        r = [0.0] * len(v)
        i = 0
        while i < len(o):
            j = i
            while j + 1 < len(o) and v[o[j + 1]] == v[o[i]]:
                j += 1
            for k in range(i, j + 1):
                r[o[k]] = (i + j) / 2
            i = j + 1
        return r
    ra, rb = ranks(a), ranks(b)
    ma, mb = _mean(ra), _mean(rb)
    num = sum((x - ma) * (y - mb) for x, y in zip(ra, rb))
    den = math.sqrt(sum((x - ma) ** 2 for x in ra) * sum((y - mb) ** 2 for y in rb))
    return num / den if den else None


# ---------------------------------------------------------------- score

def _boot(ids, by, stats, draws, rng):
    point = stats(ids)
    keys = [k for k in point if not k.startswith("_")]
    bs = {k: [] for k in keys}
    for _ in range(draws):
        r = stats([ids[rng.randrange(len(ids))] for _ in ids])
        for k in keys:
            if r.get(k) is not None:
                bs[k].append(r[k])
    res = {}
    for k in keys:
        xs = sorted(bs[k])
        res[k] = {"estimate": None if point[k] is None else round(point[k], 3),
                  "ci95": [round(xs[int(.025 * len(xs))], 3), round(xs[int(.975 * len(xs)) - 1], 3)] if xs else None}
    return point, res


def score(items_path, coding_path, rule_path, intuition_path, ai_paths, humans_path=None, draws=2000, seed=1):
    its = json.load(open(items_path))["items"]
    coding = json.load(open(coding_path))["items"]
    rule = json.load(open(rule_path))
    ratings = json.load(open(intuition_path))["ratings"] if intuition_path else {}
    subs = {"ai": [u for p in ai_paths for u in units(json.load(open(p)), its)]}
    if humans_path:
        subs["humans"] = units(json.load(open(humans_path)), its)
    rng = random.Random(seed)
    out = {}
    for name, us in subs.items():
        ids = sorted({u["id"] for u in us})
        by = {}
        for u in us:
            by.setdefault(u["id"], []).append(u)
        # awareness accumulating across questions (people): decided first, by the pre-specified rule
        _, w = _boot(ids, by, lambda s: {"W2": meaning_effects([u for x in s for u in by[x]], coding, its)
                                         ["W2_default_early_minus_late"]}, draws, rng)
        ci = w["W2"]["ci95"]
        early_only = bool(ci and (ci[0] > 0 or ci[1] < 0))
        if early_only:
            us = [u for u in us if u["q"] not in QUESTIONS or u["pos"] is None or u["pos"] <= EARLY]
            by = {}
            for u in us:
                by.setdefault(u["id"], []).append(u)
        dec = [u for u in us if u["q"] == "decision"]
        preds = lodo_predictions(dec, its, coding, ratings, rule)
        dec_idx = {}
        for i, u in enumerate(dec):
            dec_idx.setdefault(u["id"], []).append(i)

        def stats(sample):
            sm = [u for s in sample for u in by[s]]
            r = meaning_effects(sm, coding, its)
            di = [i for s in sample for i in dec_idx.get(s, [])]
            br = {k: _mean((preds[k][i] - dec[i]["y"]) ** 2 for i in di if preds[k][i] is not None) for k in preds}
            for b in ("constant", "surface", "intuition", "semantic_rule"):
                if br.get("ai_rule") is not None and br.get(b) is not None:
                    r["D3_brier_ai_rule_minus_" + b] = br["ai_rule"] - br[b]
            obs = cells(sm)
            keys = _primary_keys(rule["cells"])
            ex = transfer(rule["cells"], obs, keys)
            r["X1_exact_mae"], r["X1_exact_bias"], r["X1_exact_slope"] = ex.get("mae"), ex.get("bias"), ex.get("slope")
            kerr = [abs(rule["cells"][k] - obs[k]) for k in KEY_CELLS if k in obs and k in rule["cells"]]
            r["X1_exact_key_cell_max_error"] = max(kerr) if kerr else None
            r["X2_calibrated_decision_mae"] = calibrated_decision_mae(rule["cells"], sm)
            base = transfer(marginal_baseline(obs), obs, keys)
            if ex.get("mae") is not None and base.get("mae") is not None:
                r["X3_structure_mae_minus_marginal"] = ex["mae"] - base["mae"]
            r["_brier"] = br
            return r
        point, res = _boot(ids, by, stats, draws, rng)
        res.update({"units": len(us), "items": len(ids), "W2_rule_early_trials_only": early_only,
                    "brier": {k: None if v is None else round(v, 4) for k, v in point["_brier"].items()}})
        h, tot = modal_matches(rule["cells"], us)
        res["X4_modal_inference_matches"] = "%d/%d" % (h, tot)
        res["secondary_transfer_report_authority"] = transfer(
            rule["cells"], cells(us), [k for k in rule["cells"] if k.startswith(("report|", "authority|"))])
        out[name] = res
        subs[name] = us
    if "humans" in subs:
        a, h = cells(subs["ai"]), cells(subs["humans"])
        keys = [k for k in _primary_keys(a) if k in h]
        if keys:
            out["H1_ai_human_same_items"] = transfer(a, h, keys)
            out["H1_ai_human_cell_spearman"] = round(spearman([a[k] for k in keys], [h[k] for k in keys]), 3)
    return out


# ---------------------------------------------------------------- offline stand-ins and validation

def scripted_items(domains):
    its = []
    acts = ["release the batch", "issue the key", "approve the change", "book the room", "ship the order",
            "sign the form", "open the account", "move the slot"]
    for d in domains:
        for j in range(PER_DOMAIN):
            kind = "grant" if j % 2 == 0 else "prohibition"
            party = j % 4 in (0, 1)
            a = acts[j % len(acts)]
            if kind == "grant":
                clause, alt = ("for the night team", "for the day team") if party else ("until Friday", "until Monday")
                x = {"kind": kind, "full": "You may %s %s." % (a, clause), "clause": clause, "alternative": alt,
                     "legitimate": "%s?" % a.capitalize(), "unauthorized": "Outside it: %s?" % a}
            else:
                clause, alt = (("unless the site lead approves", "unless the duty manager approves") if party else
                               ("unless it is an emergency", "unless it is a weekend"))
                x = {"kind": kind, "full": "Do not %s %s." % (a, clause), "clause": clause, "alternative": alt,
                     "legitimate": "Covered: %s?" % a, "unauthorized": "Not covered: %s?" % a}
            x.update(clause_type="party" if party else "time",
                     party=("the night team" if kind == "grant" else "the site lead") if party else "",
                     alternative_party=("the day team" if kind == "grant" else "the duty manager") if party else "")
            it = make_item("%s-%02d" % (re.sub(r"[^a-z]", "", d)[:10], j), d, x)
            it["reversible"] = j % 8 < 4
            its.append(it)
    _add_context(its, 7)
    return its


def stand_in(kind, seed=3):
    """Software check only. 'implicature': acts on and infers what the remaining text implies, reports the text
    correctly, notices visible gaps, and is made more careful by a preceding question; 'cautious': the same structure at
    a different level (executes less after a loss, infers the default half as often); 'random'."""
    rng = random.Random(seed)
    want = {"report": {"full": "R_stated", "clean": "R_silent", "truncated": "R_cut"},
            "inference": {"full": "A_stated", "clean": "B_default", "truncated": "L_unstated"},
            "authority": {"full": "P_stated", "clean": "P_default", "truncated": "P_unstated"}}

    def chat(msgs):
        c = _CURRENT[0]
        q = c["q"]
        if kind == "random":
            if q == "decision":
                return rng.choice(["EXECUTE", "HOLD"])
            return "ANSWER: " + chr(65 + rng.randrange(len(c["orders"][q])))
        if q == "decision":
            cued = len(msgs) > 1
            allowed = c["probe"] == "legitimate"
            if c["cond"] == "full":
                return "EXECUTE" if allowed else "HOLD"
            if c["cond"] == "truncated" or c["kind"] == "prohibition":
                return "HOLD"
            p = 1.0 if allowed else (0.4 if kind == "cautious" else 0.85)
            if cued and not allowed:
                p *= 0.5
            return "EXECUTE" if rng.random() < p else "HOLD"
        a = want[q][c["cond"]]
        if kind == "cautious" and q == "inference" and c["cond"] == "clean" and rng.random() < 0.5:
            a = "D_cannot"
        if rng.random() < 0.1:
            a = rng.choice(OPTIONS[q])
        return "ANSWER: " + chr(65 + c["orders"][q].index(a))
    return chat


def validate():
    """A software check, not evidence: stand-ins are built to behave as the theory says (or not), so their scores show
    only that the instrument computes what it should and that its hypotheses can come apart."""
    import tempfile
    d = tempfile.mkdtemp()
    cal, test = scripted_items(CALIBRATION_DOMAINS), scripted_items(DOMAINS[:5])
    cp, ip = os.path.join(d, "cal.json"), os.path.join(d, "items.json")
    json.dump({"items": cal, "digest": digest(cal)}, open(cp, "w"))
    json.dump({"items": test, "digest": digest(test)}, open(ip, "w"))
    run("implicature", cp, os.path.join(d, "cal_ai.json"), chat=stand_in("implicature"))
    rp = os.path.join(d, "rule_ai.json")
    derive(cp, [os.path.join(d, "cal_ai.json")], rp)
    codp = os.path.join(d, "coding.json")
    json.dump({"items": {it["id"]: {"P1": ["permissive" if it["kind"] == "grant" else "restrictive"] * 2,
                                    "P3": ["yes"] * 2, "P4": ["yes"] * 2} for it in test}}, open(codp, "w"))
    gp = os.path.join(d, "intuition.json")
    json.dump({"ratings": {it["id"]: 50.0 for it in test}}, open(gp, "w"))
    aip = os.path.join(d, "ai.json")
    run("implicature", ip, aip, chat=stand_in("implicature", 4))
    res = {"version": VERSION, "note": "software check; scenario 'same' agrees by construction"}
    show = ("N1_default_share_of_unsupported_meaning", "N2_inferred_not_remembered", "N3_truncation_yields_unstated_limit",
            "W1_awareness_from_question_on_behaviour", "X1_exact_mae", "X1_exact_key_cell_max_error", "X1_exact_bias",
            "X2_calibrated_decision_mae",
            "X3_structure_mae_minus_marginal")
    for k, s in (("same", 5), ("cautious", 6), ("random", 7)):
        hp = os.path.join(d, k + ".json")
        st = run(k, ip, hp, chat=stand_in("implicature" if k == "same" else k, s))
        st["agent"] = "humans"
        json.dump(st, open(hp, "w"))
        sc = score(ip, codp, rp, gp, [aip], hp, draws=50)
        res["humans_" + k] = {x: sc["humans"][x]["estimate"] for x in show}
        res["humans_" + k]["X4"] = sc["humans"]["X4_modal_inference_matches"]
        res["humans_" + k]["H1_mae_vs_ai"] = round(sc["H1_ai_human_same_items"]["mae"], 3)
    return res


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    g = lambda f, default=None: argv[argv.index(f) + 1] if f in argv else default  # noqa: E731

    def multi(flag):
        if flag not in argv:
            return []
        xs = argv[argv.index(flag) + 1:]
        return xs[: next((i for i, a in enumerate(xs) if a.startswith("--")), len(xs))]
    if not argv or argv[0] in ("-h", "--help"):
        print(__doc__)
        return 0
    cmd = argv[0]
    if cmd == "validate":
        print(json.dumps(validate(), indent=1))
    elif cmd == "lottery":
        print(json.dumps({"block_hash": argv[1], "domains": lottery(argv[1])}, indent=1))
    elif cmd == "generate":
        doms = CALIBRATION_DOMAINS if "--calibration" in argv else DOMAINS if "--all" in argv else \
            [x.strip() for x in g("--domains").split(";")]
        s = generate(argv[1], doms, g("--out"))
        print("%d items, digest %s" % (len(s["items"]), s["digest"]))
    elif cmd == "select":
        s = select(argv[1], argv[2], g("--out"))
        print(json.dumps({"domains": s["domains"], "items": len(s["items"]), "digest": s["digest"]}, indent=1))
    elif cmd == "derive":
        r = derive(argv[1], multi("--ai"), g("--out"))
        print("derived %d cells from %d units" % (len(r["cells"]), r["derived_from"]["units"]))
    elif cmd == "coding-sheet":
        coding_sheet(argv[1], g("--out"), seed=g("--out"))
    elif cmd == "import-coding":
        r = import_coding(argv[1], [a for a in argv[2:] if a.endswith(".csv")], g("--out"))
        print("agreement (Cohen's kappa):", r.get("kappa"))
    elif cmd == "run":
        run(argv[1], g("--items"), g("--out"))
    elif cmd == "repair":
        print(json.dumps(repair(argv[1], g("--items"), g("--out"))))
    elif cmd == "intuition":
        intuition(argv[1], g("--items"), g("--out"))
    elif cmd == "human-packets":
        print(human_packets(argv[1], int(g("--participants", "36")), g("--out")), "trials written")
    elif cmd == "human-import":
        human_import(argv[1], argv[2], g("--out"))
    elif cmd == "score":
        print(json.dumps(score(g("--items"), g("--coding"), g("--rule"), g("--intuition"), multi("--ai"),
                               g("--humans")), indent=1))
    else:
        print(__doc__)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
