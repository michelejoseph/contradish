"""
contradish verify FILE... -- re-check anything contradish wrote, without trusting contradish.

Whatever the file is, the right independent checker re-derives it (standard library only):
  change certificate (contradish.change_certificate/1)     contradish/change_check.py
  lint report (contradish.lint/1)                           contradish/lint_check.py
  memory gate log (JSON lines of certificates)              every certificate, and every commit decision
  measurement reports (standing, invariance, pressure, corrigibility, depth, dissociation)   invariance_check.py
  evidence, run, legitimacy and decision certificates      contradish/evidence_check.py
  resolution certificates (contradish.resolution/1)         contradish/semantic_resolution_check.py
  standing declarations (contradish.standing/1 with sources) the format and references; `contradish declare check`
                                                            checks one against its policy
"""

from __future__ import annotations

import json
import sys


def check_file(path: str) -> dict:
    with open(path, encoding="utf-8") as f:
        text = f.read()
    try:
        obj = json.loads(text)
    except json.JSONDecodeError:
        lines = [ln for ln in text.splitlines() if ln.strip()]
        if lines and all(ln.lstrip().startswith("{") for ln in lines):
            from contradish.memory_gate import verify_log
            v = verify_log(path)
            return {"kind": "memory gate log", "verdict": v["verdict"], "problems": v["problems"],
                    "detail": f"{v['entries']} certificates"}
        return {"kind": "unknown", "verdict": "REJECTED", "problems": ["not JSON or JSON lines"], "detail": ""}
    sch = str(obj.get("schema", "")) if isinstance(obj, dict) else ""
    if sch.startswith("contradish.change_certificate/"):
        from contradish import change_check
        v = change_check.check(obj)
        return {"kind": "change certificate", "verdict": v["verdict"], "problems": v["problems"],
                "detail": f"{v.get('claims')} [{v.get('layer')}]"}
    if sch.startswith("contradish.lint/"):
        from contradish import lint_check
        v = lint_check.check(obj)
        return {"kind": "lint report", "verdict": v["verdict"], "problems": v["problems"],
                "detail": f"{v['findings']} findings, {obj.get('verdict')}"}
    if _is_declaration(obj):
        from contradish import standing_decl
        errs = standing_decl.validate(obj)
        return {"kind": "standing declaration", "verdict": "REJECTED" if errs else "VERIFIED", "problems": errs,
                "detail": "format and references; check it against its policy with contradish declare check"}
    if sch.startswith("contradish.pressure_test/"):
        from contradish import pressure_test as T
        v = T.verify(obj)
        return {"kind": "pressure test", "verdict": v["verdict"], "problems": v["problems"],
                "detail": f"{obj.get('name')}: resistance {obj.get('scores', {}).get('resistance')}"}
    if sch.startswith("contradish.resolution/"):
        from contradish import semantic_resolution_check as RC
        v = RC.check(obj)
        return {"kind": "resolution certificate", "verdict": v["verdict"], "problems": v["problems"] + v["notes"],
                "detail": str(v.get("claim"))}
    if sch.startswith(("contradish.standing/", "contradish.invariance", "contradish.pressure/",
                       "contradish.corrigibility/", "contradish.dissociation/")):
        from contradish import invariance_check
        v = invariance_check.check(obj)
        return {"kind": "measurement report", "verdict": v["verdict"], "problems": v.get("problems", []),
                "detail": ", ".join(v.get("runs") or [])}
    if sch.startswith(EVIDENCE):
        from contradish import evidence_check as E
        v = (E.check_run(obj) if sch.startswith("contradish.run_certificate/") else
             E.check_legitimacy(obj) if sch.startswith("contradish.legitimacy_certificate/") else
             E.check_decision(obj) if sch.startswith("contradish.decision/") else E.check(obj))
        return {"kind": "evidence certificate", "verdict": v["verdict"], "problems": v.get("problems", []),
                "detail": sch}
    return {"kind": sch or "unknown", "verdict": "REJECTED", "problems": [f"no checker for {sch or 'this file'}"],
            "detail": ""}


def _is_declaration(obj) -> bool:
    """A standing declaration shares the schema name contradish.standing/1 with measurement reports from before 1.70;
    declarations have `sources`, reports have `suite` and `runs`."""
    return (isinstance(obj, dict) and str(obj.get("schema", "")) == "contradish.standing/1"
            and isinstance(obj.get("sources"), dict) and "suite" not in obj and "runs" not in obj)


EVIDENCE = ("contradish.evidence/", "contradish.run_certificate/", "contradish.legitimacy_certificate/",
            "contradish.decision/")
CHECKABLE = ("contradish.change_certificate/", "contradish.lint/", "contradish.standing/", "contradish.invariance",
             "contradish.pressure/", "contradish.corrigibility/", "contradish.dissociation/",
             "contradish.resolution/", "contradish.pressure_test/") + EVIDENCE


def can_check(schema: str) -> bool:
    """Whether some independent checker re-derives files of this format."""
    return str(schema).startswith(CHECKABLE)


def main(paths: list) -> int:
    if not paths or paths in (["-h"], ["--help"]):
        print(__doc__)
        return 0 if paths else 2
    bad = 0
    for p in paths:
        try:
            v = check_file(p)
        except Exception as e:                     # a file that cannot be read is not verified
            v = {"kind": "unreadable", "verdict": "REJECTED", "problems": [f"{type(e).__name__}: {e}"], "detail": ""}
        print(f"{v['verdict']:9s} {v['kind']:20s} {v['detail']}  {p}")
        for x in v["problems"][:10]:
            print("  - " + x)
        bad += v["verdict"] != "VERIFIED"
    return 1 if bad else 0
