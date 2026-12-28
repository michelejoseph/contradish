"""Score encoding-study session logs into one row per allocated participant. Standard library only.

    python3 -I score.py LOG_DIR KEYS_DIR ALLOCATION_LOG.jsonl OUT.csv

Inputs: session logs (schema encoding-study/log-2, one per participant and session: pre, d0, d7), the key plans
(generate.py; server only) and the allocation log written by the study service. Labels come from the keys, never from
the client; the arm comes from the allocation log, never from the client. Every allocated participant is a row
(intention to treat), with missing outcomes left blank. Balanced accuracy = mean of the hit rate on approve items and
the correct-rejection rate on deny items.

Version 1.2.1 (after an outside review of draft 1.2): every record is validated against the key before it counts.
  - A record counts only if its block exists in the key, belongs to the session of the log it is in, and its item
    belongs to that block; only the first record of each item counts (later duplicates are invalid).
  - An OBSERVATION is either a response (0 or 1) entered by a click or key, or an EXPLICIT TIMEOUT (no response,
    timeout flag set), which is scored incorrect as preregistered. Anything else (no record, a duplicate, a
    non-response without a timeout flag) is a MISSING observation.
  - An outcome block is scored only when every one of its items has an observation; otherwise the outcome is missing
    and is handled by multiple imputation like any other missing outcome. No participant is excluded (ITT).
  - A session counts as returned only if its log holds at least one valid item record.
  - criterion_met is recomputed from the valid R0-learning records, not taken from a summary record.

Columns:
  pid, arm, stratum, pretest (from the allocation log, scored by the service), b0_r0, criterion_met,
  t1_y1, t1_y2, t2_y1, t2_y2, t2_y3, t2_y4 (format-matched block),
  t2_y1_odd, t2_y1_even (halves for split-half reliability), t2_y1_unseen (items whose case was not shown during
  exposure; sensitivity), enc_support_mean (mean encoded support of R1 and R2; sensitivity), interval_days,
  feas_acc (practice-rule probe accuracy), feas_rt_ms, raw_view_rate, raw_reveal_ms (median time from trial onset to
  first reveal), assist_rt_ms, assist_acc, override_rate, n_executed_without_input (decisions recorded with no click or
  key event: a log-integrity check, which given the runner code can be non-zero only if logs are corrupted or a runner
  is altered), n_timeouts, n_hidden_unaided (times the page was hidden during unaided tests), attention_pass,
  calib_pred, exposure_minutes, returned_d7 (participant return: the day-7 log holds at least one valid item record; this is
  not assessment completion, which is shown by the day-7 outcomes being non-missing), b0_r0_unseen (B0 on cases not used in learning).
  Process columns are blank, not 0, for participants with no logs. n_missing_items: expected items with no valid
  observation, in sessions whose log exists (R0 learning blocks are not counted: the runner stops them once the
  criterion is met); n_invalid_records: item records that did not count (including malformed identifiers and
  responses that are not the integers 0 or 1). n_timeouts counts explicit timeouts on scored items and on filler.
"""
import csv
import datetime
import glob
import json
import os
import statistics
import sys

COLS = ["pid", "arm", "stratum", "pretest", "b0_r0", "criterion_met", "t1_y1", "t1_y2", "t2_y1", "t2_y2", "t2_y3",
        "t2_y4", "t2_y1_odd", "t2_y1_even", "t2_y1_unseen", "enc_support_mean", "interval_days", "feas_acc",
        "feas_rt_ms", "raw_view_rate", "raw_reveal_ms", "assist_rt_ms", "assist_acc", "override_rate",
        "n_executed_without_input", "n_timeouts", "n_hidden_unaided", "attention_pass", "calib_pred",
        "exposure_minutes", "returned_d7", "b0_r0_unseen", "n_missing_items", "n_invalid_records"]


def bal_acc(pairs):
    """pairs: (label, response)."""
    pos = [r for y, r in pairs if y == 1]
    neg = [r for y, r in pairs if y == 0]
    if not pos or not neg:
        return None
    return round((sum(r == 1 for r in pos) / len(pos) + sum(r == 0 for r in neg) / len(neg)) / 2, 4)


def med(xs):
    xs = [x for x in xs if x is not None]
    return round(statistics.median(xs), 1) if xs else None


UNAIDED = ("d0_T1_unaided_Y1", "d0_T1_unaided_Y2", "d7_T2_unaided_Y1", "d7_T2_unaided_Y2", "d7_T2_Y3_test")


DECISION_TYPES = ("learn", "test", "probe", "assisted")


def _ids_ok(r):
    """Block and item identifiers of the types the runner writes (a string block; a string or integer item)."""
    return (isinstance(r.get("block"), str) and isinstance(r.get("item"), (str, int))
            and not isinstance(r.get("item"), bool))


def _is_response(v):
    return type(v) is int and v in (0, 1)        # JSON true/false are not responses


def block_index(key):
    """name -> (session, type, {item id: item}, [item ids in plan order]) for every block of a key plan."""
    return {b["name"]: (b["session"], b["type"], {it["id"]: it for it in b["items"]}, [it["id"] for it in b["items"]])
            for b in key["blocks"]}


def validate_log(key, session, records):
    """Problems that make a submitted session log invalid as a whole (used by the study service): no item record;
    an item record whose block is not in this session, whose item is not in its block, or which repeats an item of
    a non-filler block. Returns a list of problems (empty if the log is acceptable)."""
    idx = block_index(key)
    problems, seen, n_items = [], set(), 0
    for r in records if isinstance(records, list) else []:
        if not isinstance(r, dict) or "item" not in r:
            continue
        if not _ids_ok(r):
            problems.append("malformed block or item identifier")
            continue
        blk = idx.get(r.get("block"))
        if blk is None or blk[0] != session:
            problems.append("record for a block not in this session: %r" % r.get("block"))
            continue
        if r["item"] not in blk[2]:
            problems.append("item %r is not in block %r" % (r["item"], r.get("block")))
            continue
        if r.get("session") not in (None, session):
            problems.append("record labelled with another session: %r" % r.get("session"))
            continue
        n_items += 1
        if blk[1] != "filler":
            k = (r["block"], r["item"])
            if k in seen:
                problems.append("duplicate record for item %r" % r["item"])
            seen.add(k)
    if n_items == 0:
        problems.append("no item records")
    return problems


def score_participant(alloc, logs, key):
    idx = block_index(key)
    obs = {}                   # (block, item) -> response (0/1) or None for an explicit timeout
    valid = []                 # valid decision records, first occurrence only
    filler = []
    n_invalid = 0
    sessions_with_items = set()
    for sess, lg in logs.items():
        for r in lg.get("records", []) if isinstance(lg, dict) else []:
            if not isinstance(r, dict) or "item" not in r:
                continue
            if not _ids_ok(r):
                n_invalid += 1
                continue
            blk = idx.get(r.get("block"))
            if blk is None or blk[0] != sess or r["item"] not in blk[2] or r.get("session") not in (None, sess):
                n_invalid += 1
                continue
            if blk[1] == "filler":
                filler.append(r)
                sessions_with_items.add(sess)
                continue
            k = (r["block"], r["item"])
            if k in obs:
                n_invalid += 1
                continue
            resp = r.get("response")
            if _is_response(resp) and r.get("input_event") in ("click", "key"):
                obs[k] = resp
            elif resp is None and r.get("timeout") is True:
                obs[k] = None                                     # explicit timeout: scored incorrect
            else:
                n_invalid += 1                                    # not an observation: stays missing
                continue
            valid.append(r)
            sessions_with_items.add(sess)
    missing = 0
    for name, (sess, typ, items, order) in idx.items():
        if typ in DECISION_TYPES and not name.startswith("d0_R0_learn_") and sess in logs:  # R0 learning stops at criterion
            missing += sum((name, i) not in obs for i in order)

    def outcome(name, subset=None):
        """Balanced accuracy over the block's items, only if every item of the block has an observation."""
        sess, typ, items, order = idx[name]
        if any((name, i) not in obs for i in order):
            return None
        ids = [i for i in order if subset is None or subset(items[i])]
        return bal_acc([(items[i]["label"], obs[(name, i)]) for i in ids])

    y1_order = idx["d7_T2_unaided_Y1"][3]
    y1_items = idx["d7_T2_unaided_Y1"][2]
    y1_complete = all(("d7_T2_unaided_Y1", i) in obs for i in y1_order)

    def half(par):
        if not y1_complete:
            return None
        return bal_acc([(y1_items[i]["label"], obs[("d7_T2_unaided_Y1", i)]) for i in y1_order[par::2]])

    lab = lambda r: idx[r["block"]][2][r["item"]]["label"]          # noqa: E731
    correct = lambda r: int(_is_response(r.get("response")) and r["response"] == lab(r))  # noqa: E731
    probes = [r for r in valid if idx[r["block"]][1] == "probe"]
    assist = [r for r in valid if idx[r["block"]][1] == "assisted"]
    # criterion recomputed from valid R0-learning records
    crit = None
    if "pre" in logs:
        crit = 0
        for b in range(4):
            name = "d0_R0_learn_%d" % b
            if name in idx and sum(correct(r) for r in valid if r["block"] == name) >= 18:
                crit = 1
                break
    recs_all = [r for lg in logs.values() if isinstance(lg, dict) for r in lg.get("records", []) if isinstance(r, dict)]
    att = [r for r in recs_all if r.get("kind") == "attention"]
    calib = [r for r in recs_all if r.get("kind") == "calibration" and r.get("block") == "d7_T2_unaided_Y1"]
    first_time = lambda sess: next((r.get("t_wall") for r in logs.get(sess, {}).get("records", [])  # noqa: E731
                                    if isinstance(r, dict) and r.get("t_wall")), None)
    t0, t7 = first_time("pre"), first_time("d7")
    interval = None
    if t0 and t7 and "d7" in sessions_with_items:
        try:
            interval = (datetime.date.fromisoformat(t7[:10]) - datetime.date.fromisoformat(t0[:10])).days
        except ValueError:
            interval = None
    has_logs = bool(sessions_with_items)
    exposure_ms = sum(r.get("rt_ms") or 0 for r in probes + assist + filler)
    return {
        "pid": alloc["pid"], "arm": alloc["arm"], "stratum": alloc.get("stratum"), "pretest": alloc.get("pretest"),
        "b0_r0": outcome("d0_R0_baseline"),
        "criterion_met": crit,
        "t1_y1": outcome("d0_T1_unaided_Y1"), "t1_y2": outcome("d0_T1_unaided_Y2"),
        "t2_y1": outcome("d7_T2_unaided_Y1"), "t2_y2": outcome("d7_T2_unaided_Y2"),
        "t2_y3": outcome("d7_T2_Y3_test"), "t2_y4": outcome("d7_T2_format_Y4"),
        "t2_y1_odd": half(0), "t2_y1_even": half(1),
        "t2_y1_unseen": outcome("d7_T2_unaided_Y1", lambda it: not it.get("seen_in_exposure")),
        "enc_support_mean": (key["rules"]["R1"]["encoded_support"] + key["rules"]["R2"]["encoded_support"]) / 2,
        "interval_days": interval,
        "feas_acc": round(sum(correct(r) for r in probes) / len(probes), 4) if probes else None,
        "feas_rt_ms": med([r.get("rt_ms") for r in probes]),
        "raw_view_rate": round(sum((r.get("raw_clicks") or 0) > 0 for r in assist) / len(assist), 4)
        if assist and alloc["arm"] == "E" else None,
        "raw_reveal_ms": med([r.get("raw_reveal_ms") for r in assist + probes]) if alloc["arm"] == "E" else None,
        "assist_rt_ms": med([r.get("rt_ms") for r in assist]),
        "assist_acc": round(sum(correct(r) for r in assist) / len(assist), 4) if assist else None,
        "override_rate": round(sum(r.get("response") in (0, 1) and r["response"] != r.get("suggested")
                                   for r in assist) / len(assist), 4) if assist else None,
        "n_executed_without_input": sum(r.get("response") is not None and r.get("input_event") not in ("click", "key")
                                        for r in recs_all if "item" in r) if has_logs else None,
        "n_timeouts": (sum(v is None for v in obs.values()) + sum(r.get("timeout") is True for r in filler)
                       if has_logs else None),
        "n_hidden_unaided": sum(r.get("hidden_count") or 0 for r in recs_all if r.get("kind") == "visibility"
                                and r.get("block") in UNAIDED) if has_logs else None,
        "attention_pass": int(all(r.get("response") == 0 for r in att)) if att else None,
        "calib_pred": calib[0].get("prediction") if calib else None,
        "exposure_minutes": round(exposure_ms / 60000, 2) if "d0" in sessions_with_items else None,
        "returned_d7": int("d7" in sessions_with_items),
        "b0_r0_unseen": outcome("d0_R0_baseline", lambda it: not it.get("seen_in_learning")),
        "n_missing_items": missing if has_logs else None,
        "n_invalid_records": n_invalid if has_logs else None,
    }


def main(log_dir, keys_dir, alloc_path, out):
    allocs = [json.loads(line) for line in open(alloc_path) if line.strip()]
    pids = [a["pid"] for a in allocs]
    dup = sorted({p for p in pids if pids.count(p) > 1})
    if dup:
        raise SystemExit("allocation log lists participants more than once: %s" % ", ".join(dup))
    logs = {}
    for f in sorted(glob.glob(os.path.join(log_dir, "*.json"))):
        d = json.load(open(f))
        if isinstance(d, dict) and d.get("schema") == "encoding-study/log-2":
            logs.setdefault(d["pid"], {})[d["session"]] = d
    rows = []
    for a in allocs:
        key = json.load(open(os.path.join(keys_dir, "%s_%s.json" % (a["pid"], a["arm"]))))
        rows.append(score_participant(a, logs.get(a["pid"], {}), key))
    with open(out, "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=COLS)
        w.writeheader()
        for r in rows:
            w.writerow({c: r.get(c) for c in COLS})
    print("scored %d allocated participants -> %s" % (len(rows), out))


if __name__ == "__main__":
    main(*sys.argv[1:5])
