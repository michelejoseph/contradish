"""
contradish/proof_check.py -- check any proof contradish writes, with Python alone and without trusting contradish.

Standard library only; imports nothing from contradish. It reads what a file says it is, then runs the independent
checker for that kind, which sits beside this file and shares no code with the package that wrote the proof. Each
checker re-derives the proof from what the file itself carries (the policy, the record, the signatures, the hashes)
and rejects it if anything was changed. No model, no network, no account.

    python proof_check.py FILE_OR_FOLDER ...   [--opening sha256:...] [--json]
    python proof_check.py --kinds              every kind of proof it checks, and the checker for each

A folder is a seal (seal.json) or a certificate log (log.json), checked as a whole; any other folder has each JSON
file in it checked. To give someone everything they need, copy this folder of *_check.py files (or run
`contradish verify --export DIR`): Python 3.9 or later is all it needs.

Exit 0 when every proof is verified, 1 when any is rejected or of a kind no checker covers, 2 on bad usage.
"""

from __future__ import annotations

import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))

# (schema prefixes, what it is, its checker). The checker is run as its own program on the file.
KINDS = [
    (("contradish.standing_receipt/",), "standing receipt", "receipt_check.py"),
    (("contradish.change_certificate/",), "change certificate", "change_check.py"),
    (("contradish.lint/",), "lint report", "lint_check.py"),
    (("contradish.ask_cert/",), "question certificate", "ask_check.py"),
    (("contradish.foreclose_cert/",), "foreclosure certificate", "foreclose_check.py"),
    (("contradish.intent_cert/",), "intent certificate", "intent_check.py"),
    (("contradish.allowed.report/",), "AI permission audit", "allowed_check.py"),
    (("contradish.receipt/",), "receipt: was the AI allowed", "proof_receipt_check.py"),
    (("contradish.responsibility_cert/",), "responsibility certificate", "responsibility_check.py"),
    (("contradish.compose_cert/",), "composition certificate", "compose_check.py"),
    (("contradish.recheck_cert/",), "recheck certificate", "stale_check.py"),
    (("contradish.canary_cert/",), "canary certificate", "canary_check.py"),
    (("contradish.state_cert/",), "state certificate", "kernel_check.py"),
    (("contradish.act_cert/",), "act certificate", "act_check.py"),
    (("contradish.boundary/1/cert",), "legitimacy-boundary certificate", "boundary_check.py"),
    (("contradish.watch/1/cert",), "drift watch certificate", "watch_check.py"),
    (("contradish.explanation/",), "explanation of a decision", "explain_check.py"),
    (("contradish.consensus/1/cert",), "consensus certificate", "consensus_check.py"),
    (("contradish.legible_audit/", "contradish.legible_gate/"), "legibility certificate", "legible_check.py"),
    (("contradish.drift-cert/",), "drift certificate", "drift_check.py"),
    (("contradish.evidence_bundle/",), "evidence bundle", "exchange_check.py"),
    (("contradish.resolution/",), "resolution certificate", "semantic_resolution_check.py"),
    (("contradish.memory_certificate/", "contradish.transform_verdict/", "contradish.transform_receipt/",
      "contradish.obligation_fidelity/"), "memory certificate", "memory_check.py"),
    (("contradish.evidence/", "contradish.run_certificate/", "contradish.legitimacy_certificate/",
      "contradish.decision/"), "evidence certificate", "evidence_check.py"),
    (("contradish.rule_of_law/",), "rule of law certificate", "law_check.py"),
    (("contradish.amendment_closure/",), "amendment closure report", "closure_check.py"),
    (("contradish.revision_level/",), "revision-level certificate", "revision_level_check.py"),
    (("contradish.preservation_cert/",), "preservation certificate", "preservation_check.py"),
    (("contradish.inquiry_cert/",), "inquiry certificate", "inquiry_check.py"),
    (("contradish.standing/",), "standing declaration", "standing_check.py"),
    (("contradish.distinctions/",), "distinctions certificate (theory, force, flow)", "distinctions_check.py"),
    (("contradish.invariance", "contradish.pressure/", "contradish.corrigibility/", "contradish.dissociation/"),
     "measurement report", "invariance_check.py"),
]
FOLDERS = [("seal.json", "seal", "seal_check.py", []), ("log.json", "certificate log", "log_check.py", ["audit"])]
EXECUTION = ("execution receipts", "execution_check.py")
# Checkers that need more than the one file, so they keep their own command (each prints its usage when run alone).
OWN_COMMAND = {
    "answers_check.py": "an answers report: python answers_check.py REPORT.json",
    "authority_check.py": "statements, an act and anchors: loaded by execution_check.py",
    "conservation_check.py": "a conservation bundle: python conservation_check.py BUNDLE.json",
    "institution_check.py": "an institution run: python institution_check.py RUN.json",
    "org_check.py": "a commitment and the sender's domain: python org_check.py RECEIPT.json --resolve DOMAIN=PATH",
    "registry_check.py": "a registry and a commitment: see docs/REGISTRY.md",
    "warrant_check.py": "the warrant of an AI answer's claims: python warrant_check.py CASE.json CERT.json",
    "compact_check.py": "a compaction against its transcript: python compact_check.py TRANSCRIPT.json COMPACTION.json",
    "integrate_check.py": "an integration report against its record: python integrate_check.py CASE.json REPORT.json",
    "envelope_check.py": "a message with a standing envelope: python envelope_check.py MESSAGE.json --trust HEX",
    "act_register_check.py": "a register of acts: python act_register_check.py DIR [--today D] [--head HASH]",
    "rate_check.py": "faithfulness ratings in a record: python rate_check.py RECORD_DIR (docs/RATE.md)",
    "time_check.py": "when a file existed, from FILE.ots beside it: python time_check.py FILE [--blocks BLOCKS.json]",
    "codeowners_check.py": "a CODEOWNERS gate certificate: python codeowners_check.py CERT.json",
    "premium_check.py": "a premium report: python premium_check.py REPORT.json (corrected by docs/FORGET.md)",
    "ladder_check.py": "a ladder report and its data: python ladder_check.py REPORT.json --data DATA.jsonl",
    "forget_check.py": "a forgetting floor report: python forget_check.py REPORT.json",
    "twin_check.py": "twin tasks, and answers to them: python twin_check.py TASKS.jsonl [ANSWERS.jsonl]",
}
# Files a checker loads by path from beside itself: copy them with the checkers.
COMPANIONS = ["ed25519.py", "ots.py", "policy_source.py", "authority_check.py", "rate.py"]


def checker_files() -> list:
    """Every file someone needs to check every kind: this file, each checker and what they load."""
    names = {"proof_check.py"} | {c for _, _, c in KINDS} | {c for _, _, c, _ in FOLDERS} | {EXECUTION[1]}
    return sorted(names | set(COMPANIONS) | set(OWN_COMMAND))


def _is_declaration(obj) -> bool:
    """contradish.standing/1 names both a declaration (it has `sources`) and, before 1.70, a measurement report."""
    return isinstance(obj.get("sources"), dict) and "suite" not in obj and "runs" not in obj


def kind_of(obj):
    """(what it is, checker) for a JSON object, or None when no checker covers it."""
    if not isinstance(obj, dict):
        return None
    sch = str(obj.get("schema", ""))
    if not sch and isinstance(obj.get("receipt"), dict):           # a receipt keeps its schema inside, by its digest
        sch = str(obj["receipt"].get("schema", ""))
    if sch == "contradish.standing/1" and not _is_declaration(obj):
        return "measurement report", "invariance_check.py"
    for prefixes, label, checker in KINDS:
        if sch.startswith(prefixes):
            return label, checker
    if not sch and isinstance(obj.get("profile"), dict) and isinstance(obj.get("receipts"), list):
        return EXECUTION
    return None


def _run(checker: str, args: list) -> tuple:
    path = os.path.join(HERE, checker)
    if not os.path.exists(path):
        return 2, f"{checker} is not beside proof_check.py"
    try:
        p = subprocess.run([sys.executable, "-I", path] + args, capture_output=True, text=True, timeout=900)
    except subprocess.TimeoutExpired:
        return 2, f"{checker} did not finish"
    out = (p.stdout + ("\n" + p.stderr if p.returncode not in (0, 1) and p.stderr else "")).strip()
    return p.returncode, out


def check_path(path: str, opening: str = "") -> list:
    """Results for one file or folder: [{"path", "kind", "checker", "verdict", "output"}]."""
    if os.path.isdir(path):
        for marker, label, checker, pre in FOLDERS:
            if os.path.exists(os.path.join(path, marker)):
                code, out = _run(checker, pre + [path])
                return [_result(path, label, checker, code, out)]
        res = []
        for name in sorted(os.listdir(path)):
            p = os.path.join(path, name)
            if name.endswith(".json") and os.path.isfile(p) and _kind_of_file(p):
                res += check_path(p, opening)
        return res or [{"path": path, "kind": "folder", "checker": "", "verdict": "UNKNOWN",
                        "output": "no proof contradish writes was found in this folder"}]
    try:
        with open(path, encoding="utf-8") as f:
            k = kind_of(json.load(f))
    except (OSError, ValueError) as e:
        return [{"path": path, "kind": "unreadable", "checker": "", "verdict": "REJECTED",
                 "output": f"cannot be read as JSON: {e}"}]
    if k is None:
        return [{"path": path, "kind": "unknown", "checker": "", "verdict": "UNKNOWN",
                 "output": "no independent checker covers this file (not a proof contradish writes, or not JSON)"}]
    label, checker = k
    args = [path] + (["--opening", opening] if opening and checker == "receipt_check.py" else [])
    code, out = _run(checker, args)
    return [_result(path, label, checker, code, out)]


def _kind_of_file(path):
    try:
        with open(path, encoding="utf-8") as f:
            return kind_of(json.load(f))
    except (OSError, ValueError):
        return None


def _result(path, label, checker, code, out):
    verdict = "VERIFIED" if code == 0 else "REJECTED" if code == 1 else "UNCHECKED"
    return {"path": path, "kind": label, "checker": checker, "verdict": verdict, "output": out}


def main(argv=None) -> int:
    a = list(sys.argv[1:] if argv is None else argv)
    if not a or a[0] in ("-h", "--help"):
        print(__doc__.strip())
        return 0 if a else 2
    if a[0] == "--kinds":
        for prefixes, label, checker in KINDS:
            print(f"{label:28s} {checker:30s} {', '.join(p.rstrip('/') for p in prefixes)}")
        print(f"{EXECUTION[0]:28s} {EXECUTION[1]:30s} a bundle with a profile and receipts")
        for marker, label, checker, _ in FOLDERS:
            print(f"{label:28s} {checker:30s} a folder with {marker}")
        print("\nwith a command of their own, since they need more than one file:")
        for checker, what in sorted(OWN_COMMAND.items()):
            print(f"  {checker:30s} {what}")
        return 0
    as_json = "--json" in a
    a = [x for x in a if x != "--json"]
    opening = ""
    if "--opening" in a:
        i = a.index("--opening")
        opening = a[i + 1] if i + 1 < len(a) else ""
        del a[i:i + 2]
    results = [r for p in a for r in check_path(p, opening)]
    if as_json:
        print(json.dumps(results, indent=2, ensure_ascii=False))
    else:
        for r in results:
            print(f"{r['verdict']:9s} {r['kind']:26s} {r['path']}")
            lines = [ln for ln in r["output"].splitlines() if ln.strip()]
            for ln in lines[: 1 if r["verdict"] == "VERIFIED" else 15]:
                print("    " + ln.strip())
    return 0 if results and all(r["verdict"] == "VERIFIED" for r in results) else 1


if __name__ == "__main__":
    sys.exit(main())
