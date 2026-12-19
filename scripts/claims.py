#!/usr/bin/env python3
"""The refutation register: every claim in contradish, its status, what would refute it, and the results already known
to cut against it (docs/claims.json -> docs/REFUTATIONS.md).

    python scripts/claims.py            print the register (markdown)
    python scripts/claims.py --check    exit 1 unless every claim is well formed, every evidence path exists, and
                                        docs/REFUTATIONS.md holds exactly this register
"""
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STATUSES = ("proved", "measured", "modeled", "argued", "protocol", "open")
BEGIN, END = "<!-- register:begin -->", "<!-- register:end -->"


def load():
    return json.load(open(os.path.join(ROOT, "docs", "claims.json"), encoding="utf-8"))


def problems(claims):
    out, seen = [], set()
    for c in claims:
        for k in ("id", "claim", "status", "evidence", "refuted_if", "against", "next"):
            if k not in c:
                out.append("%s: missing %s" % (c.get("id"), k))
        if c.get("id") in seen:
            out.append("%s: duplicate id" % c["id"])
        seen.add(c.get("id"))
        if c.get("status") not in STATUSES:
            out.append("%s: status %r not in %s" % (c.get("id"), c.get("status"), STATUSES))
        if not c.get("refuted_if", "").strip():
            out.append("%s: no refutation criterion" % c.get("id"))
        for e in c.get("evidence", []):
            if not os.path.exists(os.path.join(ROOT, e)):
                out.append("%s: evidence %s does not exist" % (c.get("id"), e))
    return out


def render(claims) -> str:
    counts = {s: sum(c["status"] == s for c in claims) for s in STATUSES}
    L = ["%d claims: %s. %d have results recorded against them." % (
        len(claims), ", ".join("%d %s" % (counts[s], s) for s in STATUSES if counts[s]),
        sum(bool(c["against"]) for c in claims)), ""]
    for s in STATUSES:
        group = [c for c in claims if c["status"] == s]
        if not group:
            continue
        L.append("### " + s.capitalize())
        L.append("")
        for c in group:
            L.append("**%s.** %s" % (c["id"], c["claim"]))
            L.append("")
            L.append("- *Evidence:* " + ", ".join("`%s`" % e for e in c["evidence"]))
            L.append("- *Refuted if:* " + c["refuted_if"])
            if c["against"]:
                L.append("- *Against:* " + " ".join(c["against"]))
            else:
                L.append("- *Against:* none recorded yet.")
            L.append("- *Next:* " + c["next"])
            L.append("")
    return "\n".join(L).rstrip()


def main(argv):
    claims = load()
    t = render(claims)
    if argv[:1] == ["--check"]:
        bad = problems(claims)
        doc = open(os.path.join(ROOT, "docs", "REFUTATIONS.md"), encoding="utf-8").read()
        got = doc.split(BEGIN, 1)[1].split(END, 1)[0].strip() if BEGIN in doc else None
        if got != t:
            bad.append("docs/REFUTATIONS.md is out of date; regenerate with: python scripts/claims.py")
        for b in bad:
            print(b)
        if not bad:
            print("the register is well formed, its evidence exists, and docs/REFUTATIONS.md matches it")
        return 1 if bad else 0
    print(t)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
