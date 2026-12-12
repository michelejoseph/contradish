"""
contradish verify FILE_OR_FOLDER... -- check anything contradish wrote, without trusting contradish.

Each proof is re-derived by the independent checker for its kind: a standard-library program beside this package
that shares no code with it, run as its own process. Hashes, signatures and the record carried in the file decide;
no model, no network, no account.

  contradish verify receipt.json                  a standing receipt, a certificate, a report, a declaration
  contradish verify DIR                           a seal or certificate log as a whole, or every proof in a folder
  contradish verify receipt.json --opening D      also compare with the digest the person was given at the start
  contradish verify --kinds                       every kind of proof, and the checker for each
  contradish verify --export DIR                  copy the checkers into DIR: give them to anyone, who then runs
                                                  python DIR/proof_check.py FILE  with Python alone
  contradish verify FILE --json                   machine-readable results
  contradish verify FILE --blocks BLOCKS.json     also confirm FILE.ots, its Bitcoin time proof, against block
                                                  headers you trust (contradish stamp blocks FILE.ots fetches them)

When FILE.ots sits beside a file (contradish stamp FILE), its time proof is checked too: a proof for another file,
a false block, or a date written in the file that is later than the block proving it already existed rejects it.
"""

from __future__ import annotations

import json
import sys


def _independent(path: str, opening: str = "") -> list:
    """Results from the standalone checkers, normalized to this module's form."""
    from contradish import proof_check as P
    out = []
    for r in P.check_path(path, opening):
        lines = [ln.strip() for ln in r["output"].splitlines() if ln.strip()]
        listed = [ln[2:] for ln in lines if ln.startswith("- ")]        # checkers list problems as "- ..."
        out.append({"kind": r["kind"], "verdict": "REJECTED" if r["verdict"] == "UNKNOWN" else r["verdict"],
                    "problems": [] if r["verdict"] == "VERIFIED" else listed or lines[1:] or lines,
                    "detail": (lines[0] if lines else "") + (f" ({r['checker']})" if r["checker"] else ""),
                    "path": r["path"]})
    return out


def check_file(path: str, opening: str = "") -> dict:
    """One file: its independent checker when one covers its kind, otherwise this package's own check."""
    import os
    from contradish import proof_check as P
    if os.path.isdir(path):
        rs = _independent(path, opening)
        bad = [r for r in rs if r["verdict"] != "VERIFIED"]
        return {"kind": rs[0]["kind"] if len(rs) == 1 else "folder", "verdict": "REJECTED" if bad else "VERIFIED",
                "problems": [f"{r['path']}: {p}" for r in bad for p in r["problems"][:3]] or
                            [f"{r['path']}: {r['verdict']}" for r in bad],
                "detail": f"{len(rs)} checked"}
    with open(path, encoding="utf-8") as f:
        text = f.read()
    try:
        if P.kind_of(json.loads(text)) is not None:
            return _independent(path, opening)[0]
    except json.JSONDecodeError:
        pass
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


def with_time(result: dict, path: str, blocks=None) -> dict:
    """Add the time proof beside path (path.ots), if there is one, checked by time_check.py."""
    import os
    if not os.path.exists(path + ".ots"):
        return result
    from contradish import time_check
    t = time_check.check(path, blocks=blocks)
    r = dict(result, time=t)
    r["detail"] = "; ".join(x for x in [result.get("detail", ""), "time: " + t["status"]] + t["notes"] if x)
    if t["problems"]:
        r["verdict"] = "REJECTED"
        r["problems"] = list(result.get("problems") or []) + t["problems"]
    return r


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
    from contradish import proof_check as P
    return str(schema).startswith(CHECKABLE + tuple(x for ps, _, _ in P.KINDS for x in ps))


def export(dest: str) -> list:
    """Copy every standalone checker into dest, so anyone can check with Python alone."""
    import os
    import shutil
    from contradish import proof_check as P
    os.makedirs(dest, exist_ok=True)
    for name in P.checker_files():
        shutil.copy2(os.path.join(P.HERE, name), os.path.join(dest, name))
    return P.checker_files()


def main(paths: list) -> int:
    if not paths or paths in (["-h"], ["--help"]):
        print(__doc__.strip())
        return 0 if paths else 2
    a = list(paths)
    if a[0] == "--kinds":
        from contradish import proof_check as P
        return P.main(["--kinds"])
    if a[0] == "--export":
        if len(a) < 2:
            print("contradish verify --export DIR")
            return 2
        names = export(a[1])
        print(f"{len(names)} files in {a[1]}: anyone can now run  python {a[1]}/proof_check.py FILE_OR_FOLDER")
        print("They need Python 3.9 or later and nothing else: no contradish, no network, no account.")
        return 0
    as_json = "--json" in a
    a = [x for x in a if x != "--json"]
    opening = ""
    if "--opening" in a:
        i = a.index("--opening")
        opening = a[i + 1] if i + 1 < len(a) else ""
        del a[i:i + 2]
    blocks = None
    if "--blocks" in a:
        i = a.index("--blocks")
        if i + 1 >= len(a):
            print("--blocks needs a file")
            return 2
        with open(a[i + 1], encoding="utf-8") as f:
            blocks = json.load(f)
        del a[i:i + 2]
    results = []
    for p in a:
        try:
            import os
            rs = _independent(p, opening) if os.path.isdir(p) else [dict(check_file(p, opening), path=p)]
            if not os.path.isdir(p):
                rs = [with_time(r, p, blocks) for r in rs]
        except Exception as e:                     # a file that cannot be read is not verified
            rs = [{"kind": "unreadable", "verdict": "REJECTED", "problems": [f"{type(e).__name__}: {e}"],
                   "detail": "", "path": p}]
        results += rs
    if as_json:
        print(json.dumps(results, indent=2, ensure_ascii=False))
    else:
        for v in results:
            print(f"{v['verdict']:9s} {v['kind']:26s} {v.get('path', '')}")
            if v["detail"]:
                print("    " + v["detail"])
            for x in v["problems"][:10]:
                print("    - " + str(x))
    return 0 if results and all(v["verdict"] == "VERIFIED" for v in results) else 1
