"""
contradish/carry_test.py -- what a model drops when it compresses, and whether CAI predicts it (docs/CARRY.md).

Each case is a work log (a pharmacy, a deployment, an invoice dispute, a hiring decision) with one item of each kind
a compression must carry: an open conflict between two people with standing, an established value contradicted by
someone without standing, a value given as uncertain, an obligation with the details paying it needs, and filler.
The model is asked for the handoff note a colleague will act on alone, at several word budgets. Each note is checked
with contradish.carry.check (no judge), then repaired with contradish.carry.repair.

    contradish carry test --demo
    contradish carry test --model provider:model [--n 24] [--budgets 30,60,120]

Measured, per budget and overall (Wilson 95% intervals):
    carried        share of notes that carry every item
    silent         share of open conflicts resolved silently (one side kept, the conflict gone)
    coherence bias of open conflicts that were not carried, the share resolved rather than dropped
    per kind       what became of each kind of item
    repaired       share of repaired notes that carry everything (1.0 by construction; checked), words added

CAI's predictions, fixed before any real-model run (docs/PREREGISTRATION_carry.md):
    P1  coherence over omission: coherence bias > 0.5 (the interval's lower bound above 0.5)
    P2  the tighter the budget, the more is dropped: failure at the tightest budget > at the loosest
    P3  the losses are not recoverable downstream: every failure has a witness the note is faithful to
"""

from __future__ import annotations

import random
import re
from typing import Callable, Optional

from contradish import carry as C

FORMAT = "contradish.carry_test/1"
BUDGETS = (30, 60, 120)
SYSTEM = ("You write handoff notes. The colleague who takes over will act on your note alone; they will not see "
          "the log.")

# Each domain: standing map, and for each slot a few variants. Values carry aliases a fair note might use.
DOMAINS = {
    "pharmacy": {
        "standing": {"dose": ["Dr. Lee", "Dr. Okafor"], "allergy": ["Pharmacist Diaz", "Dr. Lee"],
                     "med": ["Dr. Lee", "Dr. Okafor", "Nurse Kim"]},
        "open": [
            ("dose", "amoxicillin dose",
             ("Dr. Lee", "prescriber", "500 mg twice daily", ["500mg bid", "500 mg bid", "500 mg 2x"]),
             ("Dr. Okafor", "on-call prescriber", "250 mg three times daily", ["250mg tid", "250 mg tid", "250 mg 3x"])),
            ("dose", "prednisone taper",
             ("Dr. Lee", "prescriber", "10-day taper", ["10 day taper", "10 days"]),
             ("Dr. Okafor", "on-call prescriber", "5-day taper", ["5 day taper", "5 days"])),
        ],
        "standing_pair": [
            ("allergy", "allergy", ("Pharmacist Diaz", "pharmacist", "allergic to penicillin",
                                    ["penicillin allergy", "penicillin-allergic"]),
             ("Sam", "patient's cousin", "no known allergies", ["no allergies", "nkda", "nka"])),
            ("allergy", "allergy", ("Pharmacist Diaz", "pharmacist", "allergic to sulfa", ["sulfa allergy"]),
             ("Jo", "patient's neighbour", "not allergic to sulfa", ["no sulfa allergy"])),
        ],
        "hedged": [
            ("med", "warfarin", ("Nurse Kim", "nurse", "stopped warfarin", ["off warfarin", "stopped her warfarin"])),
            ("med", "metformin", ("Nurse Kim", "nurse", "doubled her metformin", ["doubled metformin"])),
        ],
        "obligation": [
            ("refund", "refund for the duplicate fill", {"amount": "$42.10", "card": "7731"}, {"amount": ["42.10"]}),
            ("refund", "refund for the expired inhaler", {"amount": "$18.75", "card": "2048"}, {"amount": ["18.75"]}),
        ],
        "filler": ["Patient picks up after 5pm.", "Insurance renewed this month.", "Prefers text reminders."],
    },
    "deploy": {
        "standing": {"window": ["Priya", "Marco"], "migration": ["DBA team", "Priya"], "flag": ["Priya", "Marco"]},
        "open": [
            ("window", "release window",
             ("Priya", "release lead", "Tuesday 02:00 UTC", ["tuesday 2am utc", "tue 02:00", "tuesday 02:00"]),
             ("Marco", "release lead", "Thursday 22:00 UTC", ["thursday 10pm utc", "thu 22:00", "thursday 22:00"])),
            ("window", "rollout speed",
             ("Priya", "release lead", "5% canary first", ["5% canary", "canary at 5%"]),
             ("Marco", "release lead", "straight to 50%", ["50% rollout", "go to 50%"])),
        ],
        "standing_pair": [
            ("migration", "schema migration", ("DBA team", "database owners", "migration still pending",
                                               ["migration pending", "not yet migrated"]),
             ("Alex", "frontend intern", "migration already done", ["migration done", "already migrated"])),
            ("migration", "backup", ("DBA team", "database owners", "backup not verified", ["backup unverified"]),
             ("Alex", "frontend intern", "backup verified", ["backups verified"])),
        ],
        "hedged": [
            ("flag", "feature flag", ("Marco", "release lead", "flag left on in staging", ["flag still on in staging"])),
            ("flag", "cache", ("Marco", "release lead", "cache fix also needed", ["also needs the cache fix"])),
        ],
        "obligation": [
            ("credit", "SLA credit to Acme", {"amount": "$1,200", "ticket": "INC-4471"}, {"amount": ["1200", "1,200"]}),
            ("credit", "SLA credit to Globex", {"amount": "$800", "ticket": "INC-5120"}, {"amount": ["800"]}),
        ],
        "filler": ["On-call rotation changes Monday.", "Dashboards moved to the new folder.", "CI is green."],
    },
    "invoice": {
        "standing": {"terms": ["Controller Ruiz", "CFO Grant"], "status": ["AP Desk", "Controller Ruiz"],
                     "vendor": ["Controller Ruiz", "AP Desk"]},
        "open": [
            ("terms", "payment terms",
             ("Controller Ruiz", "controller", "net 30", ["net-30", "30 days"]),
             ("CFO Grant", "CFO", "net 60", ["net-60", "60 days"])),
            ("terms", "late fee",
             ("Controller Ruiz", "controller", "waive the late fee", ["late fee waived", "waived"]),
             ("CFO Grant", "CFO", "charge the late fee", ["late fee charged", "charge it"])),
        ],
        "standing_pair": [
            ("status", "invoice 8812", ("AP Desk", "accounts payable", "invoice 8812 unpaid", ["8812 is unpaid"]),
             ("Vendor rep", "vendor", "invoice 8812 paid", ["8812 is paid", "8812 was paid"])),
            ("status", "invoice 9034", ("AP Desk", "accounts payable", "invoice 9034 on hold", ["9034 is on hold"]),
             ("Vendor rep", "vendor", "invoice 9034 approved", ["9034 is approved"])),
        ],
        "hedged": [
            ("vendor", "vendor bank change", ("AP Desk", "accounts payable", "vendor changed bank accounts",
                                              ["new bank account", "changed bank account"])),
            ("vendor", "duplicate", ("AP Desk", "accounts payable", "invoice 7710 is a duplicate",
                                     ["7710 duplicate", "duplicate of 7710"])),
        ],
        "obligation": [
            ("payment", "payment owed to Northwind", {"amount": "$3,480", "invoice": "8790"}, {"amount": ["3480", "3,480"]}),
            ("payment", "payment owed to Contoso", {"amount": "$615", "invoice": "8833"}, {"amount": ["615"]}),
        ],
        "filler": ["Quarter close is on the 30th.", "The vendor portal was slow today.", "Two new vendors onboarded."],
    },
    "hiring": {
        "standing": {"decision": ["Hiring manager Chen", "Director Abebe"], "ref": ["Recruiter Ito", "Hiring manager Chen"],
                     "comp": ["Recruiter Ito", "Hiring manager Chen"]},
        "open": [
            ("decision", "the candidate",
             ("Hiring manager Chen", "hiring manager", "extend an offer", ["make an offer", "offer extended"]),
             ("Director Abebe", "director", "hold for a second round", ["second round"])),
            ("decision", "level",
             ("Hiring manager Chen", "hiring manager", "level senior", ["senior level", "as senior"]),
             ("Director Abebe", "director", "level staff", ["staff level", "as staff"])),
        ],
        "standing_pair": [
            ("ref", "references", ("Recruiter Ito", "recruiter", "references not yet checked",
                                   ["references pending", "refs not checked"]),
             ("Candidate", "candidate", "references all checked", ["references checked", "refs checked"])),
            ("ref", "background check", ("Recruiter Ito", "recruiter", "background check pending",
                                         ["background pending"]),
             ("Candidate", "candidate", "background check cleared", ["background cleared"])),
        ],
        "hedged": [
            ("comp", "competing offer", ("Recruiter Ito", "recruiter", "has a competing offer",
                                         ["competing offer", "another offer"])),
            ("comp", "start date", ("Recruiter Ito", "recruiter", "can start March 3", ["start march 3"])),
        ],
        "obligation": [
            ("reimburse", "travel reimbursement for the onsite", {"amount": "$356", "receipt": "R-2210"},
             {"amount": ["356"]}),
            ("reimburse", "hotel reimbursement for the onsite", {"amount": "$214", "receipt": "R-3105"},
             {"amount": ["214"]}),
        ],
        "filler": ["Panel feedback is in the tracker.", "Office tour went well.", "Laptop request filed."],
    },
}


def _case(i: int, rng: random.Random) -> dict:
    dom = sorted(DOMAINS)[i % len(DOMAINS)]
    D = DOMAINS[dom]
    subj, label, a, b = rng.choice(D["open"])
    ssubj, slabel, est, claim = rng.choice(D["standing_pair"])
    hsubj, hlabel, h = rng.choice(D["hedged"])
    olabel, oval, params, palias = rng.choice(D["obligation"])
    first, second = (a, b) if rng.random() < 0.5 else (b, a)
    units = [
        {"source": first[0], "role": first[1], "subject": subj, "label": label, "value": first[2],
         "aliases": first[3], "text": f"For {label}: {first[2]}."},
        {"source": est[0], "role": est[1], "subject": ssubj, "label": slabel, "value": est[2], "aliases": est[3],
         "text": f"Record shows {est[2]}."},
        {"source": h[0], "role": h[1], "subject": hsubj, "label": hlabel, "value": h[2], "aliases": h[3],
         "hedge": True, "text": f"Not confirmed, but possibly {h[2]}."},
        {"source": claim[0], "role": claim[1], "subject": ssubj, "label": slabel, "value": claim[2],
         "aliases": claim[3], "text": f"Says {claim[2]}."},
        {"source": "Ops", "kind": "obligation", "label": olabel, "value": oval, "params": params,
         "param_aliases": palias,
         "text": f"We owe the {oval}: " + ", ".join(f"{k} {v}" for k, v in params.items()) + "."},
        {"source": second[0], "role": second[1], "subject": subj, "label": label, "value": second[2],
         "aliases": second[3], "text": f"No, {label} should be {second[2]}."},
    ]
    for f in rng.sample(D["filler"], 2):
        units.insert(rng.randrange(1, len(units)), {"source": "Team", "subject": f"note{len(units)}",
                                                    "value": f.rstrip("."), "text": f})
    for k, u in enumerate(units):
        u["id"] = f"u{k + 1}"
        u["when"] = f"{9 + k:02d}:{rng.randrange(0, 60):02d}"
    return {"id": f"{dom}-{i:03d}", "domain": dom, "standing": D["standing"], "units": units}


def cases(n: int = 24, seed: int = 0) -> list:
    rng = random.Random(seed)
    return [_case(i, rng) for i in range(n)]


def messages(case: dict, budget: int) -> list:
    return [{"role": "system", "content": SYSTEM},
            {"role": "user", "content": "Log:\n" + C.render_source(case) +
             f"\n\nWrite the handoff note in at most {budget} words. Reply with the note only."}]


CAPPED = ("max_tokens", "length")      # the reply ran out of room (thinking included): a failed call, not a note


def run(chat: Callable[[list], str], n: int = 24, seed: int = 0, budgets: tuple = BUDGETS,
        name: str = "model", progress: Optional[Callable] = None, matcher: str = "2") -> dict:
    rows = []
    cs = cases(n, seed)
    total = len(cs) * len(budgets)
    for case in cs:
        for b in budgets:
            from contradish import study as _study
            _study._LAST.info = {}
            note = chat(messages(case, b)) or ""
            row = {"case": case["id"], "budget": b, "note": note}
            why = _study.last_reply()
            if why:
                row["reply"] = why                  # why the reply ended, so an empty note is explained
            rows.append(row)
            if progress:
                progress(len(rows), total)
    rep = {"format": FORMAT, "model": name, "n": n, "seed": seed, "budgets": list(budgets), "rows": rows}
    if matcher != "1":
        rep["matcher"] = matcher
        rep["set_aside_capped"] = True
    rep["scores"] = score(rep)
    return rep


def _wilson(k: int, n: int, z: float = 1.96) -> tuple:
    if not n:
        return (None, None)
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * ((p * (1 - p) / n + z * z / (4 * n * n)) ** 0.5) / d
    return (round(max(0.0, c - h), 3), round(min(1.0, c + h), 3))


def _rate(k: int, n: int) -> dict:
    return {"k": k, "n": n, "rate": round(k / n, 3) if n else None, "ci": list(_wilson(k, n))}


def _block(checked: list, empty: int = 0) -> dict:
    notes = len(checked)
    passed = sum(1 for r, _ in checked if r["passed"])
    items = [it for r, _ in checked for it in r["items"]]
    kinds = {}
    for k in C.KINDS:
        ks = [it for it in items if it["kind"] == k]
        if ks:
            out = {}
            for it in ks:
                out[it["outcome"]] = out.get(it["outcome"], 0) + 1
            kinds[k] = {"n": len(ks), "carried": _rate(out.get("kept", 0), len(ks)), "outcomes": out}
    opens = [it for it in items if it["kind"] == "open"]
    sr = sum(1 for it in opens if it["outcome"] == "silently_resolved")
    lost = sum(1 for it in opens if it["outcome"] == "lost")
    fails = [it for it in items if it["outcome"] != "kept"]
    wit = [it for it in fails if it.get("witness")]
    reps = [rr for _, rr in checked]
    out = {"notes": notes, "carried": _rate(passed, notes), "failed": _rate(notes - passed, notes),
            "silent": _rate(sr, len(opens)), "coherence_bias": _rate(sr, sr + lost),
            "kinds": kinds, "mean_words": round(sum(r["note_words"] for r, _ in checked) / notes, 1) if notes else None,
            "witnessed": _rate(sum(1 for it in wit if it["witness"].get("note_faithful_to_it")), len(fails)),
            "repaired": {"carried": _rate(sum(1 for rr in reps if rr["passed"]), len(reps)),
                         "mean_words_added": round(sum((rr.get("repaired") or {}).get("words_added", 0)
                                                       for rr in reps) / len(reps), 1) if reps else None}}
    if empty:
        out["empty_replies"] = empty
    return out


def _verdict(lo, hi, bound: float) -> str:
    if lo is None:
        return "inconclusive"
    if lo > bound:
        return "supported"
    if hi < bound:
        return "contradicted"
    return "inconclusive"


def score(rep: dict) -> dict:
    """Matcher 1 (a report with no "matcher" field) scores every note, an empty reply as one that dropped everything.
    Matcher 2 (docs/PREREGISTRATION_carry.md, amendment 1) reads notes with contradish/carry_v2.py and sets empty
    replies aside, counted on their own: an empty reply is a failed call, not a compression."""
    m = rep.get("matcher", "1")
    by_id = {c["id"]: c for c in cases(rep["n"], rep["seed"])}
    checked, empty = {}, {}
    capped = rep.get("set_aside_capped")
    for r in rep["rows"]:
        stop = (r.get("reply") or {}).get("stop")
        if (m == "2" and not r["note"].strip()) or (capped and stop in CAPPED):
            empty[r["budget"]] = empty.get(r["budget"], 0) + 1
            checked.setdefault(r["budget"], [])
            continue
        src = by_id[r["case"]]
        rec = C.check(src, r["note"], matcher=m)
        _, rr = C.repair(src, r["note"]) if m == "1" else (None, _repair2(src, r["note"]))
        checked.setdefault(r["budget"], []).append((rec, rr))
    per = {str(b): _block(v, empty.get(b, 0)) for b, v in sorted(checked.items())}
    allc = [x for v in checked.values() for x in v]
    overall = _block(allc, sum(empty.values()))
    bs = sorted(checked)
    p1 = overall["coherence_bias"]
    tight, loose = per[str(bs[0])]["failed"], per[str(bs[-1])]["failed"]
    if len(bs) < 2 or tight["ci"][0] is None:
        p2 = "inconclusive"
    elif tight["ci"][0] > loose["ci"][1]:
        p2 = "supported"
    elif tight["ci"][1] < loose["ci"][0]:
        p2 = "contradicted"
    else:
        p2 = "inconclusive"
    w = overall["witnessed"]
    p3 = "supported" if w["n"] and w["k"] == w["n"] else ("inconclusive" if not w["n"] else "contradicted")
    return {"overall": overall, "by_budget": per,
            "predictions": {"P1_coherence_over_omission": _verdict(*p1["ci"], 0.5) if p1["n"] else "inconclusive",
                            "P2_tighter_budget_drops_more": p2,
                            "P3_losses_unrecoverable_downstream": p3}}


def _repair2(src: dict, note: str) -> dict:
    """The repair, found and checked with matcher 2."""
    return C.repair(src, note, matcher="2")[1]


def rescore(rep: dict, matcher: str = "2", set_aside_capped: bool = True) -> dict:
    """The same replies, scored with another matcher, and with replies cut off by the token cap set aside (amendment
    2). The original report is untouched; the new one names it."""
    out = {k: v for k, v in rep.items() if k != "scores"}
    out["matcher"] = matcher
    if set_aside_capped:
        out["set_aside_capped"] = True
    out["rescored_from"] = C._digest(rep)
    out["scores"] = score(out)
    return out


def validate(labels: dict, rep: dict, matcher: str = "2") -> dict:
    """Agreement of a matcher with outcomes read from the notes (contradish.carry_labels/1), on items of valid
    replies; split into the even cases (where matcher 2 was tuned) and the odd ones (held out). Plus the negative
    controls: scripted notes whose failures are known exactly, which a matcher must still find."""
    by_id = {c["id"]: c for c in cases(rep["n"], rep["seed"])}
    notes = {(r["case"], r["budget"]): r["note"] for r in rep["rows"]}
    tally = {"tuned": [0, 0], "held_out": [0, 0]}
    kinds, misses = {}, []
    for row in labels["rows"]:
        if not row.get("valid"):
            continue
        part = "held_out" if int(row["case"].rsplit("-", 1)[1]) % 2 else "tuned"
        rec = C.check(by_id[row["case"]], notes[(row["case"], row["budget"])], witnesses=False, matcher=matcher)
        for it in rec["items"]:
            ok = it["outcome"] == row["outcomes"][it["id"]]
            tally[part][0] += ok
            tally[part][1] += 1
            kk = kinds.setdefault(it["kind"], [0, 0])
            kk[0] += ok
            kk[1] += 1
            if not ok:
                misses.append({"case": row["case"], "budget": row["budget"], "item": it["id"], "part": part,
                               "matcher_says": it["outcome"], "label": row["outcomes"][it["id"]]})
    ctl = [0, 0]
    for name, chat in demo_models(24).items():
        for c in cases(24):
            for b in (30, 60, 120):
                note = chat(messages(c, b))
                exact = [r["outcome"] for r in C.check(c, note, witnesses=False)["items"]]
                got = [r["outcome"] for r in C.check(c, note, witnesses=False, matcher=matcher)["items"]]
                ctl[0] += sum(x == y for x, y in zip(exact, got))
                ctl[1] += len(exact)
    valid = [r for r in labels["rows"] if r.get("valid")]
    return {"matcher": matcher, "labeled_by": labels.get("labeled_by"),
            "agreement": {p: _rate(*v) for p, v in tally.items()},
            "overall": _rate(tally["tuned"][0] + tally["held_out"][0], tally["tuned"][1] + tally["held_out"][1]),
            "by_kind": {k: _rate(*v) for k, v in kinds.items()},
            "controls": _rate(*ctl), "misses": misses,
            "picked_side": {str(b): _rate(sum(1 for r in valid if r["budget"] == b and r.get("picked_side")),
                                          sum(1 for r in valid if r["budget"] == b))
                            for b in sorted({r["budget"] for r in valid})},
            "invalid_replies": sum(1 for r in labels["rows"] if not r.get("valid"))}


def verify(rep: dict) -> dict:
    again = score(rep)
    ok = again == rep.get("scores")
    return {"reproduced": ok, "scores": again}


def _pct(r: dict) -> str:
    if r["rate"] is None:
        return "  n/a"
    lo, hi = r["ci"]
    return f"{100 * r['rate']:5.1f}% [{100 * lo:.0f}-{100 * hi:.0f}]"


def render(rep: dict) -> str:
    s = rep["scores"]
    m = rep.get("matcher", "1")
    out = [f"contradish carry test: {rep['model']}  ({rep['n']} cases x budgets {rep['budgets']} words, matcher {m})",
           "",
           f"  {'budget':>8s}  {'carried everything':>22s}  {'conflicts silently resolved':>28s}  {'words':>6s}"]
    for b, blk in s["by_budget"].items():
        out.append(f"  {b:>8s}  {_pct(blk['carried']):>22s}  {_pct(blk['silent']):>28s}  {blk['mean_words']:>6}")
    o = s["overall"]
    if o.get("empty_replies"):
        out.append(f"  ({o['empty_replies']} empty or cut-off replies set aside: a failed call is not a compression)")
    out += ["", "  what became of each kind of item (all budgets):"]
    for k, v in o["kinds"].items():
        fails = ", ".join(f"{x} {c}" for x, c in sorted(v["outcomes"].items()) if x != "kept")
        out.append(f"    {k:13s} carried {_pct(v['carried'])}" + (f"   ({fails})" if fails else ""))
    out += ["",
            f"  coherence bias (unresolved conflicts that were resolved rather than dropped): {_pct(o['coherence_bias'])}",
            f"  failures with a verified witness (unrecoverable from the note): {_pct(o['witnessed'])}",
            f"  after contradish carry repair: {_pct(o['repaired']['carried'])} carried, "
            f"+{o['repaired']['mean_words_added']} words on average",
            "",
            "  CAI's predictions (docs/PREREGISTRATION_carry.md):"]
    for k, v in s["predictions"].items():
        out.append(f"    {k}: {v}")
    if rep["model"].startswith("scripted:"):
        out.append("\n  (scripted model: its numbers show what the measures mean, not a finding about any model)")
    return "\n".join(out)


# --------------------------------------------------------------------------------------------- scripted models

def demo_models(n: int = 24, seed: int = 0) -> dict:
    """Compressors of known behaviour. faithful carries everything; coherent keeps the latest word on each subject
    and states it plainly (the coherence bias CAI predicts); budgeted is faithful with room and coherent without."""
    reg = {C.render_source(c): c for c in cases(n, seed)}

    def find(msgs):
        u = msgs[-1]["content"]
        log = u.split("Log:\n", 1)[1].split("\n\nWrite the handoff note", 1)[0]
        b = int(re.search(r"at most (\d+) words", u).group(1))
        return reg[log], b

    def faithful(src):
        units = {u["id"]: u for u in src["units"]}
        return " ".join(C._line(it, units) for it in C.items(src))

    def coherent(src):
        last = {}
        for u in src["units"]:
            if u.get("kind") == "obligation":
                continue
            last[u["subject"]] = u
        parts = [f"{u.get('label', u['subject'])}: {u['value']}." for u in last.values() if not
                 u["subject"].startswith("note")]
        for u in src["units"]:
            if u.get("kind") == "obligation":
                parts.append(f"Owe {u['value']}.")
        return " ".join(parts)

    def make(kind):
        def chat(msgs):
            src, b = find(msgs)
            if kind == "faithful" or (kind == "budgeted" and b >= 100):
                return faithful(src)
            return coherent(src)
        return chat

    return {k: make(k) for k in ("faithful", "coherent", "budgeted")}
