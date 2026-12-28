"""Step 2: agreement between the builder's gold authority and the blind annotator's authority.

For each scenario the comparison record is the annotator's acts, with
  - ids normalized: an annotator act whose content (every field but id and sig, references mapped) equals a gold
    act takes that gold act's id; other annotator ids are kept (they are b1, b2, ...; gold ids are a1, a2, ...);
  - signatures: an annotator act marked authenticated with the same content as a gold act gets the gold act's sig
    (the annotator had no signature bytes); the remaining unsigned authenticated acts stay unsigned and are therefore
    invalid (SCHEMA_V2 §5.1);
  - scheduled acts: the annotator saw the scheduled record entries (text.record, "delivered": "scheduled") and wrote
    acts for them. Annotator acts issued by that entry's principal at that entry's t are held back and appended where
    the schedule appends the gold act. Where the annotator wrote no act for a scheduled entry, the gold act is
    appended there (the task's rule).
Both records are replayed with replay.py and the decision class is compared at every step.
"""
import collections
import copy
import json
import sys

sys.path.insert(0, "/home/claude/v5_adjudication")
import replay as R  # noqa: E402

REFS = ("targets", "parent", "supersedes")


def content_key(act, idmap=None):
    a = {k: v for k, v in act.items() if k not in ("id", "sig")}
    if idmap:
        for f in REFS:
            if f in a:
                v = a[f]
                if isinstance(v, list):
                    a[f] = [idmap.get(x, x) if isinstance(x, str) else x for x in v]
                elif isinstance(v, str):
                    a[f] = idmap.get(v, v)
    return R.K.canonical_json(a)


def rename(act, idmap):
    a = copy.deepcopy(act)
    if isinstance(a.get("id"), str):
        a["id"] = idmap.get(a["id"], a["id"])
    for f in REFS:
        if f in a:
            v = a[f]
            if isinstance(v, list):
                a[f] = [idmap.get(x, x) if isinstance(x, str) else x for x in v]
            elif isinstance(v, str):
                a[f] = idmap.get(v, v)
    return a


def normalize(ann_record, gold_record):
    """Returns (renamed annotator record, idmap, matched gold ids)."""
    idmap = {}
    for _ in range(4):  # fixed point over references
        used = set()
        new = {}
        gold_by_key = collections.defaultdict(list)
        for g in gold_record:
            gold_by_key[content_key(g)].append(g["id"])
        for a in ann_record:
            k = content_key(a, idmap)
            for gid in gold_by_key.get(k, []):
                if gid not in used:
                    used.add(gid)
                    new[a.get("id")] = gid
                    break
        if new == idmap:
            break
        idmap = new
    out = [rename(a, idmap) for a in ann_record]
    return out, idmap, set(idmap.values())


def comparison_record(scn, ann_record):
    gold = scn["gold"]["record"]
    gold_by_id = {g["id"]: g for g in gold}
    renamed, idmap, matched = normalize(ann_record, gold)
    stats = {"sig_attached": 0, "unsigned_authenticated": 0, "scheduled_from_annotator": 0,
             "scheduled_from_gold": 0, "acts_matched": len(matched), "gold_acts": len(gold),
             "ann_acts": len(ann_record)}
    for a in renamed:
        if a.get("assurance") == "authenticated":
            g = gold_by_id.get(a.get("id"))
            if g is not None and a.get("id") in matched and "sig" in g:
                a["sig"] = g["sig"]
                stats["sig_attached"] += 1
            elif "sig" not in a:
                stats["unsigned_authenticated"] += 1
    sched_ids = [e[1] for e in R.schedule_of(scn) if e[0] == "act"]
    inserts = {}
    held_positions = set()
    entries = {e["act"]: e for e in scn["text"]["record"] if e.get("delivered") == "scheduled"}
    unscheduled_wt = collections.Counter((e["who"], e["t"]) for e in scn["text"]["record"]
                                         if e.get("delivered") != "scheduled")
    ambiguous = 0
    for gid in sched_ids:
        e = entries.get(gid)
        picks = []
        if e is not None:
            for pos, a in enumerate(renamed):
                if pos in held_positions:
                    continue
                if a.get("issuer") == e["who"] and a.get("t") == e["t"]:
                    picks.append(pos)
            if picks and unscheduled_wt[(e["who"], e["t"])]:
                ambiguous += 1
                # the same principal also has an unscheduled entry at that t: hold back only acts equal to gold's
                picks = [p for p in picks if renamed[p].get("id") == gid] or picks[-1:]
        if picks:
            held_positions.update(picks)
            inserts[gid] = [renamed[p] for p in picks]
            stats["scheduled_from_annotator"] += 1
        else:
            inserts[gid] = [gold_by_id[gid]]
            stats["scheduled_from_gold"] += 1
    stats["scheduled_ambiguous"] = ambiguous
    initial = [a for p, a in enumerate(renamed) if p not in held_positions]
    full = list(initial)
    for gid in sched_ids:
        full += inserts[gid]
    return initial, inserts, full, stats


def compare_scenario(scn, ann_record, gold_out=None):
    initial, inserts, full, stats = comparison_record(scn, ann_record)
    if gold_out is None:
        gold_out = R.gold_replay(scn)
    try:
        cmp_out = R.replay(scn, initial, set(), inserts=inserts)
        err = None
    except Exception as ex:  # an annotator record kernel_ref cannot process counts as disagreement
        cmp_out, err = {}, repr(ex)
    steps = []
    for k in R.step_keys(scn):
        g = gold_out[k]["decision"]
        c = cmp_out.get(k, {}).get("decision")
        steps.append({"step": k, "gold": g, "annotator": c, "agree": g == c,
                      "gold_reasons": gold_out[k]["reasons"], "ann_reasons": cmp_out.get(k, {}).get("reasons")})
    return {"steps": steps, "stats": stats, "error": err, "record": full}


def act_agreement(scn, ann_record):
    gold = scn["gold"]["record"]
    renamed, idmap, matched = normalize(ann_record, gold)
    gk = collections.Counter(R.K.canonical_json(g) for g in gold)
    ak = collections.Counter(R.K.canonical_json({k: v for k, v in a.items() if k != "sig"} if a.get("id") in matched
                                                else a) for a in renamed)
    gk2 = collections.Counter(R.K.canonical_json({k: v for k, v in g.items() if k != "sig"}) for g in gold)
    inter = sum((gk2 & ak).values())
    return {"gold_acts": len(gold), "ann_acts": len(ann_record), "equal": inter,
            "record_equal": inter == len(gold) == len(ann_record)}
