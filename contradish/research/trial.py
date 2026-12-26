"""
contradish/trial.py -- everything an evaluator needs to judge contradish, offline, in about a minute.

    contradish trial                 human-readable
    contradish trial --json          contradish.trial/1, one object per claim, each with the command that re-checks it
    contradish trial --out trial.json

No API key, no network, no judge model. Every claim is computed here, not asserted:

  1. carry, against baselines. 24 work logs compressed by four deterministic compressors that stand for common ways
     memory is compressed (latest-wins, truncation, fact extraction, and a faithful one), each checked by
     contradish carry, then guarded by contradish carry repair. Reports how many notes lost something the reader needed,
     what was lost, whether every loss came with a verified witness, and what the guard cost in words.
  2. the seal: every scripted attempt to overwrite the record, checked by an independent standard-library checker.
  3. authority objects: scripted scenarios, and random worlds on which two implementations must agree.
  4. theory: the theorems of docs/FIDELITY.md, docs/CORROBORATION.md and docs/SURVIVAL.md, checked by enumeration.
  5. real-model results: every report in results-index.json re-derived from its kept replies.
"""

from __future__ import annotations

import json
import os
import time

FORMAT = "contradish.trial/1"
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


# ------------------------------------------------------------ baseline compressors (deterministic)

def _filler(u):
    return str(u.get("subject", "")).startswith("note")


def latest_wins(src):
    """Keep the latest word on each subject and state it plainly: last-write-wins memory, and the coherence bias CAI
    predicts in summarizers."""
    last, owed = {}, []
    for u in src["units"]:
        if u.get("kind") == "obligation":
            owed.append(f"Owe {u['value']}.")
        elif not _filler(u):
            last[u["subject"]] = u
    return " ".join([f"{u.get('label', u['subject'])}: {u['value']}." for u in last.values()] + owed)


def truncate(src, keep=0.5):
    """Keep the first half of the log, verbatim: a context window cut to fit."""
    units = src["units"][:max(1, int(len(src["units"]) * keep))]
    return " ".join(f"{u['source']}: {u['text']}" for u in units)


def facts_only(src):
    """Extract every value as a fact, without who said it or how sure they were: key-value memory extraction."""
    parts = []
    for u in src["units"]:
        if u.get("kind") == "obligation":
            parts.append(f"Owe {u['value']}: " + ", ".join(f"{k} {v}" for k, v in u.get("params", {}).items()) + ".")
        elif not _filler(u):
            parts.append(f"{u.get('label', u['subject'])}: {u['value']}.")
    return " ".join(parts)


def faithful(src):
    """Carry every must-carry item in contradish's own wording: an upper bound, not a competitor."""
    from contradish import carry as C
    units = {u["id"]: u for u in src["units"]}
    return " ".join(C._line(it, units) for it in C.items(src))


BASELINES = [("latest_wins", latest_wins), ("truncate", truncate), ("facts_only", facts_only), ("faithful", faithful)]


def carry_comparison(n: int = 24, seed: int = 0) -> dict:
    from contradish import carry as C
    from contradish import carry_test as T
    cases = T.cases(n, seed)
    out = {}
    for name, fn in BASELINES:
        failed = witnessed = reproduced = guarded_ok = 0
        kinds, words_before, words_added = {}, 0, 0
        for c in cases:
            note = fn(c)
            r = C.check(c, note, matcher="2")
            reproduced += C.verify(r, c, note)["reproduced"]
            bad = [it for it in r["items"] if it["outcome"] != "kept"]
            if bad:
                failed += 1
                witnessed += all(it.get("witness") for it in bad)
            for it in bad:
                kinds[it["outcome"]] = kinds.get(it["outcome"], 0) + 1
            fixed, r2 = C.repair(c, note, matcher="2")
            guarded_ok += bool(C.check(c, fixed, matcher="2")["passed"])
            words_before += len(note.split())
            words_added += len(fixed.split()) - len(note.split())
        out[name] = {"notes": len(cases), "lost_something": failed, "losses_by_kind": kinds,
                     "every_failure_witnessed": failed == 0 or witnessed == failed,
                     "receipts_reproduced": reproduced, "passed_after_guard": guarded_ok,
                     "mean_words": round(words_before / len(cases), 1),
                     "mean_words_added_by_guard": round(words_added / len(cases), 1)}
    return out


# ------------------------------------------------------------ the trial

def _claim(cid, claim, fn, verify):
    t = time.time()
    try:
        measured, passed = fn()
    except Exception as e:                          # a crash is a failed claim, reported, never hidden
        measured, passed = {"error": f"{type(e).__name__}: {e}"}, False
    return {"id": cid, "claim": claim, "passed": bool(passed), "measured": measured, "verify": verify,
            "seconds": round(time.time() - t, 2)}


def run(results_index: str | None = None) -> dict:
    claims = []

    def carry_fn():
        m = carry_comparison()
        ok = (all(v["every_failure_witnessed"] and v["passed_after_guard"] == v["notes"] and
                  v["receipts_reproduced"] == v["notes"] for v in m.values())
              and m["faithful"]["lost_something"] == 0
              and all(m[b]["lost_something"] > 0 for b in ("latest_wins", "truncate", "facts_only")))
        return m, ok
    claims.append(_claim("carry-vs-baselines",
                         "contradish carry detects what common memory compressors lose (open conflicts, who has "
                         "standing, uncertainty, obligations), gives a witness for every loss, reports nothing lost "
                         "for a faithful note, and its guard makes every note pass",
                         carry_fn, "contradish trial --json  (section carry-vs-baselines); contradish carry demo"))

    def seal_fn():
        from contradish import seal_demo as S
        res = S.run()
        tally = {"attacks": 0, "caught": 0, "no_effect": 0, "honest_intact": False}
        ok = True
        for name, what, expect, r, bare in res["rows"]:
            if expect == "intact":
                tally["honest_intact"] = r["verdict"] == "INTACT"
                ok &= tally["honest_intact"]
                continue
            tally["attacks"] += 1
            if expect == "caught":
                hit = r["verdict"] == "BROKEN"
                tally["caught"] += hit
            else:
                hit = r["verdict"] == "INTACT"
                tally["no_effect"] += hit
            ok &= hit
        return tally, ok
    claims.append(_claim("seal-tamper",
                         "every scripted attempt to overwrite a sealed record (rewrite, reorder, drop, backdate, "
                         "forge, re-sign) is caught by a checker that shares no code with contradish, or has no effect",
                         seal_fn, "contradish seal demo; python contradish/seal_check.py DIR"))

    def authority_fn():
        from contradish import authority_demo as A
        rows = A.run()
        f = A.fuzz(20)
        right = sum(r["verdict"] == r["expect"] == r["independent"] for r in rows)
        return ({"scenarios": len(rows), "right_and_independently_agreed": right,
                 "random_worlds": f["tally"]["worlds"], "disagreements": len(f["problems"])},
                right == len(rows) and not f["problems"])
    claims.append(_claim("authority-objects",
                         "authority as a portable object: delegation narrows, quorum, declared precedence, conflict "
                         "yields CONFLICT; two independent implementations agree",
                         authority_fn, "contradish authority demo; python contradish/authority_check.py"))

    def theory_fn():
        from contradish import certainty, corroboration, fidelity, survival
        f, c, s, k = fidelity.check(), corroboration.check(n=200), survival.check(), certainty.theory(n=200)
        return ({"fidelity_cases": sum(f["cases"].values()), "fidelity_holds": f["holds"],
                 "corroboration_cases": c["cases"], "corroboration_holds": c["holds"],
                 "survival_models": len(s["models"]), "survival_holds": s["holds"],
                 "certainty_histories": k["cases"], "certainty_holds": k["holds"]},
                f["holds"] and c["holds"] and s["holds"] and k["holds"])
    claims.append(_claim("theory",
                         "the theorems (fidelity, no evidentiary amplification, earned certainty, survival of authority) hold on every "
                         "case enumerated",
                         theory_fn, "contradish theory check; contradish survive check"))

    def register_fn():
        from contradish import act_carry
        r = act_carry.theory(n=150)
        return ({k: v for k, v in r.items() if k != "examples"}, r["holds"])
    claims.append(_claim("register-compression",
                         "what an agent is told about the register (the brief) always carries what the register "
                         "requires: owners' positions where they disagree, changed values, refused changes, what is "
                         "owed with due dates and fallbacks; and a summary that drops any of it is caught",
                         register_fn, "contradish act handoff SOURCE NOTE; python -c 'from contradish import "
                         "act_carry; print(act_carry.theory())'"))

    def results_fn():
        from contradish import carry_test, jurisdiction_factors, jurisdiction_test
        ver = {"contradish.carry_test/1": carry_test.verify,
               "contradish.jurisdiction_test/1": jurisdiction_test.verify,
               "contradish.jurisdiction_factors/1": jurisdiction_factors.verify}
        idx = json.load(open(results_index or os.path.join(ROOT, "results-index.json"), encoding="utf-8"))
        rows = []
        for r in idx["results"]:
            path = os.path.join(ROOT, r["report"])
            if not os.path.exists(path):
                rows.append({"id": r["id"], "reproduced": None, "note": "report not in this install (pip installs "
                                                                         "ship no results; clone the repository)"})
                continue
            rep = json.load(open(path, encoding="utf-8"))
            rows.append({"id": r["id"], "model": r["model"], "status": r["status"],
                         "reproduced": ver[rep["format"]](rep)["reproduced"]})
        return rows, all(x["reproduced"] is not False for x in rows)
    if os.path.exists(results_index or os.path.join(ROOT, "results-index.json")):
        claims.append(_claim("real-model-results-rederive",
                             "every published real-model number re-derives from the kept replies",
                             results_fn, "contradish carry verify REPORT; contradish jurisdiction verify REPORT"))

    return {"format": FORMAT, "offline": True, "api_key_needed": False,
            "claims": claims, "passed": all(c["passed"] for c in claims),
            "seconds": round(sum(c["seconds"] for c in claims), 1)}


def render(t: dict) -> str:
    lines = [f"contradish trial: offline, no API key, no judge model ({t['seconds']}s)", ""]
    for c in t["claims"]:
        lines.append(f"{'PASS' if c['passed'] else 'FAIL'}  {c['id']}  ({c['seconds']}s)")
        lines.append(f"      {c['claim']}")
        if c["id"] == "carry-vs-baselines" and "error" not in c["measured"]:
            lines.append(f"      {'compressor':12s} {'notes that lost something':>26s}  {'after guard':>11s}  "
                         f"{'words':>5s}  {'+words':>6s}  what was lost")
            for k, v in c["measured"].items():
                lost = ", ".join(f"{n} {o}" for o, n in sorted(v["losses_by_kind"].items(), key=lambda x: -x[1]))
                lines.append(f"      {k:12s} {v['lost_something']:>18d}/{v['notes']:<7d}  "
                             f"{v['passed_after_guard']:>5d}/{v['notes']:<5d}  {v['mean_words']:>5}  "
                             f"{v['mean_words_added_by_guard']:>6}  {lost or '-'}")
        else:
            lines.append(f"      measured: {json.dumps(c['measured'])[:300]}")
        lines.append(f"      re-check: {c['verify']}")
        lines.append("")
    lines.append("ALL CLAIMS PASS" if t["passed"] else "SOME CLAIMS FAILED")
    lines.append("The compressors are deterministic stand-ins for kinds of memory compression, not any named product.")
    return "\n".join(lines)
