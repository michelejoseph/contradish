"""Regression tests for data integrity (draft 1.2.1). Standard library + numpy.

    python3 -I test_integrity.py      # -> results/integrity_test.txt; exits non-zero on any failure

Each test is a counterexample reported in an outside review of draft 1.2 (relayed by the author, 2026-12-27) or a
direct consequence of one:
  1. empty session logs were accepted by the service and counted by the scorer as completed returns;
  2. the scorer accepted duplicate, wrong-block and wrong-session records, so an incomplete submission could score
     perfect accuracy;
  3. an arm with no observed outcome, or a zero standard error, crashed the analysis.
Also checked: an explicit timeout counts as an incorrect response, while a missing record is a missing observation.
"""
import copy
import datetime
import json
import math
import os
import subprocess
import sys
import tempfile
import threading
import urllib.error
import urllib.request
from http.server import ThreadingHTTPServer

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import allocate  # noqa: E402
import analyze  # noqa: E402
import generate  # noqa: E402
import score  # noqa: E402

OUT, FAILS = [], []


def check(name, cond, detail=""):
    OUT.append("%s %s%s" % ("PASS" if cond else "FAIL", name, (" (%s)" % detail) if detail else ""))
    if not cond:
        FAILS.append(name)


def guarded(name, fn):
    try:
        fn()
    except Exception as e:                                # a crash is a failure of the test, not of the run
        check(name, False, "raised %s: %s" % (type(e).__name__, e))


# ------------------------------------------------------------------------------------------------ helpers
def full_logs(key, correct=True, timeouts=()):
    """A complete, runner-shaped log for every session of a key plan. timeouts: item ids answered by timeout."""
    logs = {}
    for sess in ("pre", "d0", "d7"):
        recs = []
        for b in key["blocks"]:
            if b["session"] != sess:
                continue
            if b["type"] == "filler":
                for it in b["items"][:5]:
                    recs.append({"block": b["name"], "type": "filler", "item": it["id"], "response": 1,
                                 "input_event": "click", "rt_ms": 2000, "timeout": False, "session": sess,
                                 "t_wall": "2027-03-01T12:00:00Z"})
                continue
            for it in b["items"]:
                to = it["id"] in timeouts
                resp = None if to else (it["label"] if correct else 1 - it["label"])
                recs.append({"block": b["name"], "type": b["type"], "item": it["id"], "response": resp,
                             "input_event": None if to else "click", "rt_ms": 60000 if to else 3000, "timeout": to,
                             "session": sess, "t_wall": ("2027-03-08" if sess == "d7" else "2027-03-01") + "T12:00Z"})
        logs[sess] = {"schema": "encoding-study/log-2", "pid": key["pid"], "session": sess,
                      "token": key["tokens"][sess], "records": recs}
    return logs


def score_one(key, logs, arm="A"):
    alloc = {"pid": key["pid"], "arm": arm, "stratum": "1", "pretest": 0.7}
    return score.score_participant(alloc, logs, key)


# ------------------------------------------------------------------------------------------------ 1. empty logs
def test_empty_logs():
    key = generate.plan("P0001", generate.EXAMPLE_SEED)["A"]
    logs = full_logs(key)
    logs["d7"]["records"] = []
    r = score_one(key, logs)
    check("scorer: an empty day-7 log is not a return", r["returned_d7"] == 0, "returned_d7=%r" % r["returned_d7"])
    check("scorer: an empty day-7 log gives missing day-7 outcomes, not scores", r["t2_y1"] is None,
          "t2_y1=%r" % r["t2_y1"])
    logs["d7"]["records"] = [{"kind": "attention", "block": "d7_end", "response": 0, "input_event": "click"}]
    r = score_one(key, logs)
    check("scorer: a day-7 log with no item records is not a return", r["returned_d7"] == 0)


def test_service_rejects_bad_logs():
    tmp = tempfile.mkdtemp(prefix="integ_")
    subprocess.run([sys.executable, "-I", os.path.join(HERE, "generate.py"), "--out", tmp + "/plans", "--n", "3",
                    "--example"], check=True, capture_output=True)
    lst = allocate.make_list("integrity-test-list-seed-0123456789abcdef", 600)
    clock = {"today": datetime.date(2027, 3, 1),
             "now": datetime.datetime(2027, 3, 1, 12, tzinfo=datetime.timezone.utc)}
    H = allocate.make_handler(tmp + "/plans", lst, tmp + "/data", today=lambda: clock["today"],
                              now=lambda: clock["now"])
    srv = ThreadingHTTPServer(("127.0.0.1", 0), H)
    U = "http://127.0.0.1:%d" % srv.server_address[1]
    threading.Thread(target=srv.serve_forever, daemon=True).start()

    def post(path, obj):
        req = urllib.request.Request(U + path, data=json.dumps(obj).encode(),
                                     headers={"Content-Type": "application/json"})
        try:
            return urllib.request.urlopen(req).status
        except urllib.error.HTTPError as e:
            return e.code

    idx = json.load(open(tmp + "/plans/keys/TOKEN_INDEX.json"))
    key = json.load(open(tmp + "/plans/keys/P0001_A.json"))
    tok = idx["P0001"]["pre"]
    pre = full_logs(key)["pre"]
    check("service: an empty session log is refused",
          post("/log", {"schema": "encoding-study/log-2", "token": tok, "records": []}) == 400)
    check("service: a log with no item records is refused",
          post("/log", {"schema": "encoding-study/log-2", "token": tok,
                        "records": [{"kind": "attention", "block": "pre_end", "response": 0}]}) == 400)
    dup = copy.deepcopy(pre)
    dup["records"].append(dict(dup["records"][-1]))
    check("service: a log with a duplicated item record is refused", post("/log", dict(dup, token=tok)) == 400)
    wrong = copy.deepcopy(pre)
    other = [it for b in key["blocks"] if b["session"] == "d7" for it in b["items"]][0]
    wrong["records"].append({"block": "d7_T2_unaided_Y1", "type": "test", "item": other["id"], "response": 1,
                             "input_event": "click"})
    check("service: a log with another session's item is refused", post("/log", dict(wrong, token=tok)) == 400)
    misfiled = copy.deepcopy(pre)
    misfiled["records"][0]["block"] = "d0_pre_test"           # an R0-learning item filed under the pretest block
    check("service: a log with an item filed under the wrong block is refused",
          post("/log", dict(misfiled, token=tok)) == 400)
    check("service: a complete, valid pre-allocation log is accepted", post("/log", dict(pre, token=tok)) == 200)
    srv.shutdown()


# ------------------------------------------------------------------------------------------------ 2. scorer
def test_scorer_validation():
    key = generate.plan("P0002", generate.EXAMPLE_SEED)["A"]
    y1 = [it for b in key["blocks"] if b["name"] == "d7_T2_unaided_Y1" for it in b["items"]]
    pos = next(it for it in y1 if it["label"] == 1)
    neg = next(it for it in y1 if it["label"] == 0)
    base = full_logs(key, correct=False)                     # every answer wrong: true Y1 = 0

    def y1_with(records):
        logs = copy.deepcopy(base)
        keep = [r for r in logs["d7"]["records"] if r["block"] != "d7_T2_unaided_Y1"]
        logs["d7"]["records"] = keep + records
        return score_one(key, logs)

    rec = lambda it, sess="d7", blk="d7_T2_unaided_Y1": {"block": blk, "type": "test", "item": it["id"],  # noqa
                                                          "response": it["label"], "input_event": "click",
                                                          "timeout": False, "session": sess,
                                                          "t_wall": "2027-03-08T12:00Z"}
    r = y1_with([rec(pos), rec(neg)])
    check("scorer: two correct records out of 40 do not give perfect Y1 (incomplete block is missing)",
          r["t2_y1"] is None, "t2_y1=%r" % r["t2_y1"])
    r = y1_with([rec(pos)] * 20 + [rec(neg)] * 20)
    check("scorer: 40 duplicates of two correct answers do not give perfect Y1", r["t2_y1"] is None,
          "t2_y1=%r" % r["t2_y1"])
    assisted = [it for b in key["blocks"] if b["type"] == "assisted" for it in b["items"]]
    wrong_blk = [rec(it, blk="d7_T2_unaided_Y1") for it in assisted[:40]]
    r = y1_with(wrong_blk)
    check("scorer: items from another block filed under Y1 are not scored", r["t2_y1"] is None,
          "t2_y1=%r" % r["t2_y1"])
    logs = copy.deepcopy(base)
    y1recs = [r_ for r_ in logs["d7"]["records"] if r_["block"] == "d7_T2_unaided_Y1"]
    logs["d7"]["records"] = [r_ for r_ in logs["d7"]["records"] if r_["block"] != "d7_T2_unaided_Y1"]
    logs["d0"]["records"] += [dict(r_, response=next(i for i in y1 if i["id"] == r_["item"])["label"],
                                   session="d0") for r_ in y1recs]
    r = score_one(key, logs)
    check("scorer: day-7 records smuggled into the day-0 log are not scored", r["t2_y1"] is None,
          "t2_y1=%r" % r["t2_y1"])
    r = score_one(key, base)
    check("scorer: a complete all-wrong log scores Y1 = 0", r["t2_y1"] == 0.0, "t2_y1=%r" % r["t2_y1"])
    good = full_logs(key, correct=True)
    r = score_one(key, good)
    check("scorer: a complete all-correct log scores Y1 = 1", r["t2_y1"] == 1.0, "t2_y1=%r" % r["t2_y1"])
    # explicit timeouts count as incorrect; missing records make the outcome missing
    tos = {it["id"] for it in y1[:4]}
    r = score_one(key, full_logs(key, correct=True, timeouts=tos))
    check("scorer: explicit timeouts count as incorrect, not missing", r["t2_y1"] is not None and r["t2_y1"] < 1.0,
          "t2_y1=%r" % r["t2_y1"])
    logs = full_logs(key, correct=True)
    logs["d7"]["records"] = [r_ for r_ in logs["d7"]["records"] if r_.get("item") != y1[0]["id"]]
    r = score_one(key, logs)
    check("scorer: one missing record makes Y1 missing (not imputed as wrong or right)", r["t2_y1"] is None)
    check("scorer: the missing item is counted", (r.get("n_missing_items") or 0) >= 1,
          "n_missing_items=%r" % r.get("n_missing_items"))
    # a response without an input event and without a timeout flag is not a valid observation
    logs = full_logs(key, correct=True)
    for r_ in logs["d7"]["records"]:
        if r_.get("item") == y1[1]["id"]:
            r_["response"], r_["timeout"] = None, False
    r = score_one(key, logs)
    check("scorer: a non-response without a timeout flag is missing, not incorrect", r["t2_y1"] is None)
    # forged criterion summary cannot set criterion_met
    logs = full_logs(key, correct=False)
    logs["pre"]["records"].append({"kind": "criterion_summary", "met": True})
    r = score_one(key, logs)
    check("scorer: criterion_met is recomputed from learning records, not taken from a summary record",
          r["criterion_met"] == 0, "criterion_met=%r" % r["criterion_met"])


# ------------------------------------------------------------------------------------------------ 3. analysis
def rows_base(n=30, seed=3):
    import numpy as np
    rng = np.random.default_rng(seed)
    rows = []
    for arm in "AEN":
        for i in range(n):
            r = {"pid": "%s%03d" % (arm, i), "arm": arm, "pretest": float(rng.uniform(.5, 1)),
                 "b0_r0": float(rng.uniform(.7, 1)), "criterion_met": 1.0}
            for v in ("t1_y1", "t1_y2", "t2_y1", "t2_y2", "t2_y3", "t2_y4", "t2_y1_odd", "t2_y1_even"):
                r[v] = float(np.clip(rng.normal(.75, .1), 0, 1))
            r["feas_acc"] = 0.95 if arm != "N" else None
            r["returned_d7"] = 1
            rows.append(r)
    return rows


def test_analysis_robustness():
    rows = rows_base()
    for r in rows:
        if r["arm"] == "E":
            for v in ("t2_y1", "t2_y2", "t2_y3", "t2_y4", "t2_y1_odd", "t2_y1_even"):
                r[v] = None
            r["returned_d7"] = 0

    def run():
        a = analyze.main_analysis(rows, seed=1, sensitivity=True)
        h1 = a["H1_A_minus_E_Y1"]
        check("analysis: no crash when an arm has no day-7 outcome", True)
        check("analysis: H1 is reported not estimable, not supported", (not h1["supported"]) and
              not h1.get("estimable", True), str({k: h1.get(k) for k in ("est", "se", "estimable")}))
        v = analyze.main_validity(rows)
        g = analyze.main_go(a, v, rows)
        check("analysis: main go/no-go says NOT ESTIMABLE, not GO or NO-GO", g["decision"].startswith("NOT ESTIMABLE"),
              g["decision"][:60])
        p = analyze.pilot_go(rows)
        check("analysis: pilot go/no-go returns a decision other than GO", isinstance(p["decision"], str) and
              not p["decision"].startswith("GO"), p["decision"][:60])
    guarded("analysis: no crash when an arm has no day-7 outcome", run)

    rows2 = rows_base()
    for r in rows2:                                       # a degenerate outcome: zero residual variance
        if r["arm"] in "AE":
            r["t2_y1"], r["pretest"] = 1.0, 0.8

    def run2():
        a = analyze.main_analysis(rows2, seed=1, sensitivity=True)
        h1 = a["H1_A_minus_E_Y1"]
        check("analysis: no crash on a zero standard error", True)
        check("analysis: a zero standard error is not estimable, not significant",
              (not h1["supported"]) and not h1.get("estimable", True), str({k: h1.get(k) for k in ("est", "se")}))
        p = analyze.pilot_go(rows2)
        check("analysis: pilot go/no-go survives a zero residual SD", isinstance(p["decision"], str))
    guarded("analysis: no crash on a zero standard error", run2)

    rows3 = rows_base()
    for r in rows3:                                       # an arm with no day-0 outcome at all
        if r["arm"] == "N":
            r["t1_y2"] = None

    def run3():
        a = analyze.main_analysis(rows3, seed=1, sensitivity=False)
        check("analysis: no crash when an arm lacks a covariate-like outcome entirely",
              isinstance(a["classification"]["exposed_rules"], str))
    guarded("analysis: no crash when an arm lacks a covariate-like outcome entirely", run3)


# ------------------------------------------------------------------------------------------------ verifier, round 3
def test_verifier_findings():
    """Findings of the independent verification of draft 1.2.1, before release."""
    import numpy as np
    key = generate.plan("P0001", generate.EXAMPLE_SEED)["A"]
    # positive criterion case: a correct learning block meets the criterion
    r = score_one(key, full_logs(key, correct=True))
    check("scorer: criterion_met is 1 when a learning block has at least 18 correct", r["criterion_met"] == 1,
          "criterion_met=%r" % r["criterion_met"])
    check("scorer: a complete runner-shaped log has no missing items and no invalid records",
          r["n_missing_items"] == 0 and r["n_invalid_records"] == 0,
          "missing=%r invalid=%r" % (r["n_missing_items"], r["n_invalid_records"]))
    # learning blocks stopped at criterion are not 'missing'
    logs = full_logs(key, correct=True)
    logs["d0"]["records"] = [x for x in logs["d0"]["records"] if x["block"] not in ("d0_R0_learn_1", "d0_R0_learn_2",
                                                                                    "d0_R0_learn_3")]
    r = score_one(key, logs)
    check("scorer: learning blocks the runner skips after criterion are not counted as missing",
          r["n_missing_items"] == 0 and r["criterion_met"] == 1, "missing=%r" % r["n_missing_items"])
    # malformed identifiers: refused, not a crash
    sess = "d7"
    bad = full_logs(key)[sess]["records"] + [{"block": ["x"], "item": {"y": 1}, "response": 1, "input_event": "click"}]
    probs = score.validate_log(key, sess, bad)
    check("service check: a malformed block or item identifier is refused, not a crash", bool(probs), str(probs[:1]))
    logs = full_logs(key)
    logs["d7"]["records"].append({"block": ["x"], "item": {"y": 1}, "response": 1, "input_event": "click"})
    r = score_one(key, logs)
    check("scorer: a malformed identifier is an invalid record", r["n_invalid_records"] == 1)
    # JSON booleans are not responses
    logs = full_logs(key, correct=True)
    for x in logs["d7"]["records"]:
        if x["block"] == "d7_T2_unaided_Y1":
            x["response"] = bool(x["response"])
    r = score_one(key, logs)
    check("scorer: JSON true/false are not responses (Y1 missing)", r["t2_y1"] is None, "t2_y1=%r" % r["t2_y1"])

    # N minus E not estimable -> NOT ESTIMABLE, never NO-GO
    rows = rows_base(n=40)
    for x in rows:
        if x["arm"] == "N":
            x["t2_y2"] = None
    a = analyze.main_analysis(rows, seed=1, sensitivity=False)
    g = analyze.main_go(a, analyze.main_validity(rows), rows)
    check("analysis: an H2 part that cannot be estimated gives NOT ESTIMABLE, never NO-GO",
          g["decision"].startswith("NOT ESTIMABLE"), g["decision"][:60])
    # sparse arm: too few observed values -> not estimable (was a source of false positives)
    hits = 0
    for seed in range(8):
        rows = rows_base(n=40, seed=100 + seed)
        e = [x for x in rows if x["arm"] == "E"]
        for x in e[2:]:
            x["t2_y1"] = None
        a = analyze.main_analysis(rows, seed=1, sensitivity=False)
        hits += bool(a["H1_A_minus_E_Y1"]["supported"])
        est = a["H1_A_minus_E_Y1"].get("estimable", True)
    check("analysis: an arm with 2 observed Y1 values makes H1 not estimable (no false positives)",
          hits == 0 and not est, "supported in %d of 8 null datasets" % hits)
    rows = rows_base(n=40, seed=7)
    e = [x for x in rows if x["arm"] == "E"]
    for x in e[analyze.MIN_OBS_PER_ARM:]:
        x["t2_y1"] = None
    a = analyze.main_analysis(rows, seed=1, sensitivity=False)
    check("analysis: an arm at the estimability floor is still estimated",
          a["H1_A_minus_E_Y1"].get("estimable", True))
    # tipping point on a non-estimable H1 does not wipe the other sensitivity analyses
    rows = rows_base(n=40)
    for x in rows:
        if x["arm"] == "E":
            x["t2_y1"] = None
    a = analyze.main_analysis(rows, seed=1, sensitivity=True)
    tp = a.get("sens_tipping_point_H1")
    check("analysis: tipping point reports H1 not estimable instead of a robustness value",
          isinstance(tp, dict) and tp.get("estimable") is False, str(tp)[:60])
    check("analysis: one failed sensitivity analysis keeps the others",
          "sens_complete_case_H1" in a and "sens_bootstrap_H1" in a and "sensitivity_error" not in a)
    del np


def main():
    for t in (test_empty_logs, test_service_rejects_bad_logs, test_scorer_validation, test_analysis_robustness,
              test_verifier_findings):
        guarded(t.__name__, t)
    os.makedirs(os.path.join(HERE, "results"), exist_ok=True)
    open(os.path.join(HERE, "results", "integrity_test.txt"), "w").write("\n".join(OUT) + "\n")
    print("\n".join(OUT))
    print("%d checks, %d failed" % (len(OUT), len(FAILS)))
    sys.exit(1 if FAILS else 0)


if __name__ == "__main__":
    main()
