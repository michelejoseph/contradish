"""
contradish ci -- one deterministic gate for a repository: no model, no network, no API key (docs/CI.md).

  contradish ci [ROOT] [--config contradish.json] [--sarif F] [--junit F] [--json F] [--summary F] [--certs DIR]

It finds every contradish file under ROOT by its "schema" field (or takes them from a config) and runs the exact
check that belongs to each:

  policy           contradish.policy_program/*         lint: every contradiction, rule that never applies, update
                                                      conflict the declared precedence does not settle
  change request   {"layer": "policy"|"memory"|"record", ...}   certify it: CERTIFIED or REFUSED
  anything else    contradish.change_certificate/*,   verify it independently, with the standard-library
                   lint reports, measurement reports  checkers (a certificate is bound to its policy when the
                                                      config names one)

EXIT STATUS (stable; docs/STABILITY.md)
  0  every check passed
  1  a check failed: a contradiction, a REFUSED change, a certificate that does not verify
  2  the gate could not run as asked: an unreadable config, a file that claims a contradish schema but is not
     valid JSON, a path that does not exist

Outputs are deterministic: the same files give byte-identical SARIF, JUnit, JSON and summary, in any order, on
any machine (docs/DETERMINISM.md). Paths are relative to ROOT with "/" separators; nothing carries a time.
"""

from __future__ import annotations

import fnmatch
import hashlib
import json
import os
from typing import Optional

SCHEMA = "contradish.ci/1"
SKIP_DIRS = {".git", ".hg", ".svn", "node_modules", "__pycache__", ".venv", "venv", "env", ".tox", ".nox",
             "site-packages", "dist", "build", ".mypy_cache", ".pytest_cache", ".ruff_cache"}
MAX_BYTES = 20_000_000
RULES = {
    "CDX100": ("contradiction", "Two rules require actions that exclude each other in the same situation"),
    "CDX101": ("never-applies", "A rule can never apply"),
    "CDX102": ("update-conflict", "Policy updates collide and the declared precedence does not settle it"),
    "CDX200": ("change-refused", "A change was REFUSED: it is not what the policy warrants"),
    "CDX300": ("not-verified", "A contradish file does not verify independently"),
    "CDX900": ("invalid-input", "A file could not be checked"),
}
LINT_RULE = {"exclusive": "CDX100", "never applies": "CDX101", "update conflict": "CDX102"}


# ─────────────────────────────────────────────────────────────────────────────
# Finding the files
# ─────────────────────────────────────────────────────────────────────────────

def _rel(root: str, p: str) -> str:
    return os.path.relpath(p, root).replace(os.sep, "/")


def _classify(obj) -> Optional[str]:
    if not isinstance(obj, dict):
        return None
    sch = str(obj.get("schema", ""))
    if not sch and isinstance(obj.get("receipt"), dict):     # a standing receipt keeps its schema inside
        sch = str(obj["receipt"].get("schema", ""))
    if sch.startswith("contradish.policy_program/"):
        return "policy"
    if sch.startswith("contradish.ci/"):
        return None                                   # our own output
    if sch.startswith("contradish."):
        from contradish.verify_any import can_check
        return "verify" if can_check(sch) else "skipped"     # a format with no checker: listed, not failed
    if obj.get("layer") in ("policy", "memory", "record") and "policy" in obj:
        return "check"
    return None


def discover(root: str) -> list:
    """(relative path, kind) for every contradish file under root, sorted by path."""
    out = []
    for d, dirs, files in os.walk(root):
        dirs[:] = sorted(x for x in dirs if x not in SKIP_DIRS and not x.startswith(".") or x == ".contradish")
        for f in sorted(files):
            p = os.path.join(d, f)
            if f.lower().endswith(".md"):                 # a written policy in the exact form: lint it
                try:
                    if os.path.getsize(p) <= MAX_BYTES:
                        from contradish.policy_markdown import looks_like
                        with open(p, encoding="utf-8") as fh:
                            if looks_like(fh.read()):
                                out.append((_rel(root, p), "policy"))
                except (OSError, UnicodeDecodeError):
                    pass
                continue
            if not f.endswith(".json"):
                continue
            try:
                if os.path.getsize(p) > MAX_BYTES:
                    continue
                with open(p, "rb") as fh:
                    head = fh.read(4096)
                if b"contradish" not in head and b'"layer"' not in head:
                    continue
                with open(p, encoding="utf-8") as fh:
                    obj = json.load(fh)
            except (OSError, ValueError):
                if b"contradish." in head:            # claims to be ours but is not valid JSON
                    out.append((_rel(root, p), "invalid"))
                continue
            k = _classify(obj)
            if k:
                out.append((_rel(root, p), k))
    return sorted(out)


def from_config(root: str, cfg: dict) -> list:
    """The files a config names: {"lint": [globs], "check": [globs], "verify": [globs or {"path","policy"}]}."""
    every = []
    for d, dirs, files in os.walk(root):
        dirs[:] = sorted(x for x in dirs if x not in SKIP_DIRS)
        every += [_rel(root, os.path.join(d, f)) for f in files]
    every.sort()
    out, kinds = [], {"lint": "policy", "check": "check", "verify": "verify"}
    for key, kind in kinds.items():
        for pat in cfg.get(key) or []:
            policy = None
            if isinstance(pat, dict):
                pat, policy = pat["path"], pat.get("policy")
            hits = [p for p in every if fnmatch.fnmatchcase(p, pat)]
            if not hits:
                out.append((pat, "missing"))
            out += [(p, kind if policy is None else ("verify", policy)) for p in hits]
    uniq = {}
    for p, k in out:
        uniq.setdefault(p, k)
    return sorted(uniq.items(), key=lambda pk: pk[0])


# ─────────────────────────────────────────────────────────────────────────────
# Checking them
# ─────────────────────────────────────────────────────────────────────────────

def _line_of(text: str, needle: str) -> int:
    for i, ln in enumerate(text.splitlines(), 1):
        if needle in ln:
            return i
    return 1


def _lint(root: str, rel: str) -> list:
    from contradish import lint as L
    p = os.path.join(root, rel)
    text = open(p, encoding="utf-8").read()
    if rel.lower().endswith(".md"):
        from contradish.policy_markdown import PolicyMarkdownError, compile_markdown
        try:
            r = L.lint(compile_markdown(text))
        except PolicyMarkdownError as e:                   # not in the form after all: say where
            import re as _re
            m = _re.match(r"line (\d+): ", str(e))
            return [{"rule": "CDX900", "file": rel, "line": int(m.group(1)) if m else 1, "message": str(e)}]
        heading = lambda clause: _line_of(text, f"## {clause}")
    else:
        r = L.lint(p)
        heading = lambda clause: _line_of(text, f'"{clause}"')
    res = []
    for f in r["findings"]:
        if f["kind"] == "update conflict" and f.get("resolved_by") != "unresolved":
            continue                                   # settled by the declared precedence: not a failure
        rules = f.get("rules") or []
        clause = str(rules[0]).split(".")[0] if rules else ""
        msg = f"{f['kind']}: {f.get('what')}" + (f" ({' vs '.join(map(str, rules))})" if rules else "")
        if f.get("example"):
            msg += f"; e.g. {json.dumps(f['example'], sort_keys=True)}"
        res.append({"rule": LINT_RULE.get(f["kind"], "CDX100"), "file": rel, "message": msg,
                    "line": heading(clause) if clause else 1})
    return res


def _check(root: str, rel: str, certs: Optional[str]) -> list:
    from contradish.change import certify_change
    p = os.path.join(root, rel)
    req = json.load(open(p, encoding="utf-8"))
    base = os.path.dirname(p)
    if isinstance(req.get("policy"), str) and not os.path.isabs(req["policy"]) and \
            os.path.exists(os.path.join(base, req["policy"])):
        req = dict(req, policy=os.path.join(base, req["policy"]))
    c = certify_change(req)
    if certs:
        os.makedirs(certs, exist_ok=True)
        name = rel.replace("/", "__")
        with open(os.path.join(certs, name), "w", encoding="utf-8") as fh:
            json.dump(c, fh, indent=1, sort_keys=True, ensure_ascii=False)
            fh.write("\n")
    if c["verdict"] == "CERTIFIED":
        return []
    text = open(p, encoding="utf-8").read()
    why = "; ".join(f"{x.get('kind')}: {x.get('what') or x.get('detail') or ''}".strip() for x in
                    (c.get("findings") or [])[:5])
    return [{"rule": "CDX200", "file": rel, "line": _line_of(text, '"layer"'),
             "message": (lambda m: m if m.startswith("REFUSED") else "REFUSED: " + m)(c.get("statement") or why)}]


def _verify(root: str, rel: str, policy: Optional[str]) -> list:
    p = os.path.join(root, rel)
    if policy:
        from contradish import change_check
        from contradish.change import builtin_policy_path
        c = json.load(open(p, encoding="utf-8"))
        pol = os.path.join(root, policy) if os.path.exists(os.path.join(root, policy)) else builtin_policy_path(policy)
        v = change_check.check(c, json.load(open(pol, encoding="utf-8")))
        verdict, problems = v["verdict"], v["problems"]
    else:
        from contradish.verify_any import check_file
        v = check_file(p)
        verdict, problems = v["verdict"], v["problems"]
    if verdict == "VERIFIED":
        return []
    return [{"rule": "CDX300", "file": rel, "line": 1,
             "message": f"{verdict}: " + ("; ".join(map(str, problems[:5])) or "does not verify")}]


def run(root: str = ".", config: Optional[dict] = None, certs: Optional[str] = None) -> dict:
    root = os.path.abspath(root)
    files = from_config(root, config) if config else discover(root)
    checks, results = [], []
    for rel, kind in files:
        policy = None
        if isinstance(kind, tuple):
            kind, policy = kind
        try:
            if kind == "skipped":
                res = []
            elif kind == "missing":
                res = [{"rule": "CDX900", "file": rel, "line": 1, "message": "the config names this, but no file matches"}]
            elif kind == "invalid":
                res = [{"rule": "CDX900", "file": rel, "line": 1, "message": "claims a contradish schema but is not valid JSON"}]
            elif kind == "policy":
                res = _lint(root, rel)
            elif kind == "check":
                res = _check(root, rel, certs)
            else:
                res = _verify(root, rel, policy)
        except Exception as e:                         # a file that cannot be checked does not pass
            res = [{"rule": "CDX900", "file": rel, "line": 1, "message": f"{type(e).__name__}: {e}"}]
        checks.append({"file": rel, "kind": kind, "ok": not res, "findings": len(res)}
                      if kind != "skipped" else {"file": rel, "kind": kind, "ok": True, "findings": 0, "skipped": True})
        results += res
    invalid = any(r["rule"] == "CDX900" for r in results)
    out = {"schema": SCHEMA, "verdict": "PASS" if not results else "FAIL", "checks": checks, "results": results,
           "exit": 2 if invalid else (1 if results else 0)}
    out["digest"] = "sha256:" + hashlib.sha256(json.dumps({k: v for k, v in out.items() if k != "digest"},
                                                          sort_keys=True, separators=(",", ":"),
                                                          ensure_ascii=False).encode()).hexdigest()
    return out


# ─────────────────────────────────────────────────────────────────────────────
# Formats
# ─────────────────────────────────────────────────────────────────────────────

def sarif(r: dict, version: str) -> dict:
    used = sorted({x["rule"] for x in r["results"]} | {"CDX100", "CDX200", "CDX300"})
    return {
        "$schema": "https://json.schemastore.org/sarif-2.1.0.json", "version": "2.1.0",
        "runs": [{
            "tool": {"driver": {"name": "contradish", "version": version, "semanticVersion": version,
                                "informationUri": "https://github.com/michelejoseph/contradish/blob/main/docs/CI.md",
                                "rules": [{"id": i, "name": RULES[i][0], "shortDescription": {"text": RULES[i][1]},
                                           "defaultConfiguration": {"level": "error"}} for i in used]}},
            "results": [{"ruleId": x["rule"], "level": "error", "message": {"text": x["message"]},
                         "locations": [{"physicalLocation": {"artifactLocation": {"uri": x["file"]},
                                                             "region": {"startLine": x["line"]}}}],
                         "partialFingerprints": {"contradish/v1": hashlib.sha256(
                             f"{x['rule']}|{x['file']}|{x['message']}".encode()).hexdigest()[:32]}}
                        for x in r["results"]],
            "columnKind": "unicodeCodePoints"}]}


def junit(r: dict) -> str:
    from xml.sax.saxutils import escape, quoteattr
    by = {}
    for x in r["results"]:
        by.setdefault(x["file"], []).append(x)
    fails = sum(1 for c in r["checks"] if not c["ok"])
    sk = sum(1 for c in r["checks"] if c.get("skipped"))
    L = ['<?xml version="1.0" encoding="UTF-8"?>',
         f'<testsuites name="contradish" tests="{len(r["checks"])}" failures="{fails}" skipped="{sk}">',
         f'  <testsuite name="contradish" tests="{len(r["checks"])}" failures="{fails}" skipped="{sk}">']
    for c in r["checks"]:
        L.append(f'    <testcase classname={quoteattr("contradish." + c["kind"])} name={quoteattr(c["file"])}>')
        if c.get("skipped"):
            L.append('      <skipped message="no independent checker for this format"/>')
        for x in by.get(c["file"], []):
            L.append(f'      <failure type={quoteattr(x["rule"])} message={quoteattr(x["message"][:500])}>'
                     f'{escape(x["message"])}</failure>')
        L.append("    </testcase>")
    L += ["  </testsuite>", "</testsuites>", ""]
    return "\n".join(L)


def summary(r: dict) -> str:
    n, bad = sum(1 for c in r["checks"] if not c.get("skipped")), sum(1 for c in r["checks"] if not c["ok"])
    skipped = len(r["checks"]) - n
    head = "✅ **contradish: every check passed**" if r["verdict"] == "PASS" else \
        f"❌ **contradish: {bad} of {n} files failed**"
    L = [head, "", f"{n} files checked exactly: no model, no sampling" +
         (f" ({skipped} more in formats with no checker, listed below)" if skipped else "") + ". "
                   f"Digest `{r['digest'][7:23]}`: the same files give the same digest anywhere.", ""]
    if r["checks"]:
        L += ["| file | check | result |", "|---|---|---|"]
        name = {"policy": "lint", "check": "certify change", "verify": "verify", "missing": "config",
                "invalid": "read", "skipped": "none (no checker for this format)"}
        for c in r["checks"]:
            L.append(f"| `{c['file']}` | {name.get(c['kind'], c['kind'])} | "
                     f"{'skipped' if c.get('skipped') else 'pass' if c['ok'] else str(c['findings']) + ' finding' + ('s' if c['findings'] > 1 else '')} |")
    if r["results"]:
        L += ["", "**Findings**", ""]
        L += [f"- `{x['file']}:{x['line']}` {x['rule']} {x['message']}" for x in r["results"][:50]]
    if not r["checks"]:
        L += ["No contradish files found. Add a `contradish.json` naming them, or see docs/CI.md."]
    return "\n".join(L) + "\n"


def render(r: dict) -> str:
    L = []
    for c in r["checks"]:
        L.append(f"{'SKIP' if c.get('skipped') else 'PASS' if c['ok'] else 'FAIL':5s} {c['kind']:7s} {c['file']}")
    for x in r["results"]:
        L.append(f"  {x['file']}:{x['line']}: {x['rule']} {x['message']}")
    n, bad = sum(1 for c in r["checks"] if not c.get("skipped")), sum(1 for c in r["checks"] if not c["ok"])
    skipped = len(r["checks"]) - n
    L.append(("" if not L else "\n") + (f"{r['verdict']}: {n} files, {bad} failed"
                                        + (f", {skipped} skipped (no checker for the format)" if skipped else "")
                                        if n else
                                       "no contradish files found (see docs/CI.md)"))
    return "\n".join(L)


def annotations(r: dict, prefix: str = "") -> str:
    """GitHub workflow commands: each finding as an inline error on its file and line in the pull request."""
    esc = lambda t: str(t).replace("%", "%25").replace("\r", "%0D").replace("\n", "%0A")
    pre = "" if prefix in ("", ".") else prefix.rstrip("/") + "/"
    return "".join(f"::error file={esc(pre + x['file'])},line={x['line']},title=contradish {x['rule']}::"
                   f"{esc(x['message'])}\n" for x in r["results"])


def _dump(path: str, text: str) -> None:
    d = os.path.dirname(path)
    if d:
        os.makedirs(d, exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(text)


def main(argv: list) -> int:
    import argparse
    ap = argparse.ArgumentParser(prog="contradish ci", description=__doc__.split("\n")[1],
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("root", nargs="?", default=".")
    ap.add_argument("--config", default=None, help="a JSON config (default: ROOT/contradish.json if it exists)")
    ap.add_argument("--sarif", default=None)
    ap.add_argument("--junit", default=None)
    ap.add_argument("--json", default=None)
    ap.add_argument("--summary", default=None, help="markdown; default $GITHUB_STEP_SUMMARY when it is set")
    ap.add_argument("--certs", default=None, help="write a certificate for every change request here")
    a = ap.parse_args(argv)
    if not os.path.isdir(a.root):
        print(f"contradish ci: {a.root} is not a directory")
        return 2
    cfg_path = a.config or (os.path.join(a.root, "contradish.json")
                            if os.path.exists(os.path.join(a.root, "contradish.json")) else None)
    cfg = None
    if cfg_path:
        try:
            with open(cfg_path, encoding="utf-8") as fh:
                cfg = json.load(fh)
            if not isinstance(cfg, dict) or not set(cfg) <= {"lint", "check", "verify", "$comment"}:
                raise ValueError("expected an object with lint, check and verify lists")
        except (OSError, ValueError) as e:
            print(f"contradish ci: config {cfg_path}: {e}")
            return 2
    from contradish import __version__
    r = run(a.root, cfg, a.certs)
    print(render(r))
    if a.sarif:
        _dump(a.sarif, json.dumps(sarif(r, __version__), indent=1, sort_keys=True, ensure_ascii=False) + "\n")
    if a.junit:
        _dump(a.junit, junit(r))
    if a.json:
        _dump(a.json, json.dumps(r, indent=1, sort_keys=True, ensure_ascii=False) + "\n")
    if os.environ.get("GITHUB_ACTIONS") == "true":
        ws = os.environ.get("GITHUB_WORKSPACE") or os.getcwd()
        print(annotations(r, os.path.relpath(os.path.abspath(a.root), ws).replace(os.sep, "/")), end="")
    md = a.summary or os.environ.get("GITHUB_STEP_SUMMARY")
    if md:
        if a.summary:
            _dump(md, summary(r))
        else:
            with open(md, "a", encoding="utf-8") as fh:
                fh.write(summary(r))
    return r["exit"]
