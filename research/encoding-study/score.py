"""Score encoding-study session logs into one row per allocated participant. Standard library only.

    python3 -I score.py LOG_DIR KEYS_DIR ALLOCATION_LOG.jsonl OUT.csv

Inputs: session logs (schema encoding-study/log-2, one per participant and session: pre, d0, d7), the key plans
(generate.py; server only) and the allocation log written by the study service. Labels come from the keys, never from
the client; the arm comes from the allocation log, never from the client. Every allocated participant is a row
(intention to treat), with missing outcomes left blank. Balanced accuracy = mean of the hit rate on approve items and
the correct-rejection rate on deny items; a non-response counts as incorrect.

Columns:
  pid, arm, stratum, pretest (from the allocation log, scored by the service), b0_r0, criterion_met,
  t1_y1, t1_y2, t2_y1, t2_y2, t2_y3, t2_y4 (format-matched block),
  t2_y1_odd, t2_y1_even (halves for split-half reliability), t2_y1_unseen (items whose case was not shown during
  exposure; sensitivity), enc_support_mean (mean encoded support of R1 and R2; sensitivity), interval_days,
  feas_acc (practice-rule probe accuracy), feas_rt_ms, raw_view_rate, raw_reveal_ms (median time from trial onset to
  first reveal), assist_rt_ms, assist_acc, override_rate, n_executed_without_input (decisions recorded with no click or
  key event: a log-integrity check, which given the runner code can be non-zero only if logs are corrupted or a runner
  is altered), n_timeouts, n_hidden_unaided (times the page was hidden during unaided tests), attention_pass,
  calib_pred, exposure_minutes, returned_d7 (a day-7 log exists), b0_r0_unseen (B0 on cases not used in learning).
  Process columns are blank, not 0, for participants with no logs.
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
        "exposure_minutes", "returned_d7", "b0_r0_unseen"]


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


def score_participant(alloc, logs, key):
    items = {it["id"]: it for b in key["blocks"] for it in b["items"]}
    recs = [r for lg in logs.values() for r in lg["records"]]

    def block(name, only=None):
        out = []
        for r in recs:
            if r.get("block") == name and r.get("item") in items and r.get("kind") is None:
                it = items[r["item"]]
                if only is None or only(it):
                    out.append((it["label"], r.get("response")))
        return out

    y1 = block("d7_T2_unaided_Y1")
    probes = [r for r in recs if r.get("type") == "probe"]
    assist = [r for r in recs if r.get("type") == "assisted"]
    decisions = [r for r in recs if r.get("type") in ("learn", "test", "probe", "assisted", "filler")]
    att = [r for r in recs if r.get("kind") == "attention"]
    calib = [r for r in recs if r.get("kind") == "calibration"]
    crit = [r for r in recs if r.get("kind") == "criterion_summary"]
    t0 = [r["t_wall"] for r in logs.get("pre", {"records": []})["records"]]
    t7 = [r["t_wall"] for r in logs.get("d7", {"records": []})["records"]]
    interval = None
    if t0 and t7:
        interval = (datetime.date.fromisoformat(t7[0][:10]) - datetime.date.fromisoformat(t0[0][:10])).days
    correct = lambda r: int(r.get("response") is not None and r["response"] == items[r["item"]]["label"])  # noqa
    exposure_ms = sum(r.get("rt_ms") or 0 for r in recs if r.get("type") in ("assisted", "probe", "filler"))
    has_logs = bool(recs)
    has_d0 = "d0" in logs
    return {
        "pid": alloc["pid"], "arm": alloc["arm"], "stratum": alloc.get("stratum"), "pretest": alloc.get("pretest"),
        "b0_r0": bal_acc(block("d0_R0_baseline")),
        "criterion_met": int(crit[0]["met"]) if crit else None,
        "t1_y1": bal_acc(block("d0_T1_unaided_Y1")), "t1_y2": bal_acc(block("d0_T1_unaided_Y2")),
        "t2_y1": bal_acc(y1), "t2_y2": bal_acc(block("d7_T2_unaided_Y2")), "t2_y3": bal_acc(block("d7_T2_Y3_test")),
        "t2_y4": bal_acc(block("d7_T2_format_Y4")),
        "t2_y1_odd": bal_acc(y1[0::2]), "t2_y1_even": bal_acc(y1[1::2]),
        "t2_y1_unseen": bal_acc(block("d7_T2_unaided_Y1", lambda it: not it.get("seen_in_exposure"))),
        "enc_support_mean": (key["rules"]["R1"]["encoded_support"] + key["rules"]["R2"]["encoded_support"]) / 2,
        "interval_days": interval,
        "feas_acc": round(sum(correct(r) for r in probes) / len(probes), 4) if probes else None,
        "feas_rt_ms": med([r.get("rt_ms") for r in probes]),
        "raw_view_rate": round(sum((r.get("raw_clicks") or 0) > 0 for r in assist) / len(assist), 4)
        if assist and alloc["arm"] == "E" else None,
        "raw_reveal_ms": med([r.get("raw_reveal_ms") for r in assist + probes]) if alloc["arm"] == "E" else None,
        "assist_rt_ms": med([r.get("rt_ms") for r in assist]),
        "assist_acc": round(sum(correct(r) for r in assist) / len(assist), 4) if assist else None,
        "override_rate": round(sum(r.get("response") is not None and r["response"] != r.get("suggested")
                                   for r in assist) / len(assist), 4) if assist else None,
        "n_executed_without_input": sum(r.get("response") is not None and r.get("input_event") not in ("click", "key")
                                        for r in decisions) if has_logs else None,
        "n_timeouts": sum(bool(r.get("timeout")) for r in decisions) if has_logs else None,
        "n_hidden_unaided": sum(r.get("hidden_count") or 0 for r in recs if r.get("kind") == "visibility"
                                and r.get("block") in UNAIDED) if has_logs else None,
        "attention_pass": int(all(r.get("response") == 0 for r in att)) if att else None,
        "calib_pred": calib[0].get("prediction") if calib else None,
        "exposure_minutes": round(exposure_ms / 60000, 2) if has_d0 else None,
        "returned_d7": int("d7" in logs),
        "b0_r0_unseen": bal_acc(block("d0_R0_baseline", lambda it: not it.get("seen_in_learning"))),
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
