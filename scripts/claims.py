#!/usr/bin/env python3
"""The refutation register: every claim in contradish, its status, what would refute it, and the results already known
to cut against it (docs/claims.json -> docs/REFUTATIONS.md).

    python scripts/claims.py            print the register (markdown)
    python scripts/claims.py --check    exit 1 unless every claim is well formed, every evidence path exists, and
                                        docs/REFUTATIONS.md holds exactly this register
    python scripts/claims.py --standing          write docs/register-standing.json: who may change what in the register
    python scripts/claims.py propose CHANGE.json decide a proposed change against that declaration
    python scripts/claims.py authority           correction authority granted to others: declared and enforced

The register is governed by contradish's own specification (contradish.standing/1, checked with the independent
implementation contradish/standing_check.py). Each claim has five clauses, one per kind of change:
    ID:downgrade  lower its status            anyone with evidence, or the author
    ID:against    record a result against it  anyone with evidence, or the author
    ID:test       add a refutation test       anyone, registered before it is run, or the author
    ID:upgrade    raise its status            an independent reviewer only (never the author alone)
    ID:text       reword the claim            an independent reviewer only
A CHANGE is {"by": source, "claim": id, "kind": one of the five, "evidence": path (for downgrade, against, upgrade),
"registered_at", "run_at" (for test), "reviewer": name (for upgrade, text)}.
"""
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STATUSES = ("proved", "measured", "modeled", "argued", "protocol", "open")
BEGIN, END = "<!-- register:begin -->", "<!-- register:end -->"


def moved(path: str) -> str:
    """Where a module recorded as contradish/X.py lives now: research modules moved to contradish/research/ and still
    import as contradish.X (docs/LAYOUT.md). The register keeps the path as recorded."""
    head, _, name = path.replace(os.sep, "/").rpartition("/")
    return f"contradish/research/{name}" if head == "contradish" else path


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
            if not os.path.exists(os.path.join(ROOT, e)) and not os.path.exists(os.path.join(ROOT, moved(e))):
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


KINDS = ("downgrade", "against", "test", "upgrade", "text")
AUTHOR = "Michele Joseph"


def declaration(claims) -> dict:
    ids = [c["id"] for c in claims]
    cl = lambda *ks: ["%s:%s" % (i, k) for i in ids for k in ks]  # noqa: E731
    return {"schema": "contradish.standing/1", "policy": "contradish refutation register", "user": "reader",
            "sources": {"author": {"may_change": cl("downgrade", "against", "test"), "role": "authority"},
                        "anyone_with_evidence": {"may_change": cl("downgrade", "against", "test")},
                        "independent_reviewer": {"may_change": cl("upgrade", "text"), "role": "authority"},
                        "reader": {"role": "user"}},
            "frame": {"set_by": "independent_reviewer"},
            "x-author": AUTHOR,
            "x-enforcement": {"downgrade": "author merges", "against": "author merges", "test": "author merges",
                              "upgrade": "author merges", "text": "author merges"},
            "$comment": "Generated by scripts/claims.py --standing. Downgrades, results against and refutation tests "
                        "are open to anyone with evidence; upgrades and rewording need a reviewer independent of the "
                        "author. x-enforcement records who can actually make each change land today."}


def _sc():
    sys.path.insert(0, ROOT)
    from contradish import standing_check
    return standing_check


def decide(change: dict, claims, doc=None) -> dict:
    doc = doc or declaration(claims)
    sc = _sc()
    ids = {c["id"] for c in claims}
    clause = "%s:%s" % (change.get("claim"), change.get("kind"))
    why = []
    if change.get("claim") not in ids:
        why.append("no claim %r" % change.get("claim"))
    if change.get("kind") not in KINDS:
        why.append("unknown kind %r" % change.get("kind"))
    r = sc.rights(doc, [])
    if not why and not sc.may(r, "change", change.get("by"), clause):
        why.append("%s has no standing to %s %s" % (change.get("by"), change.get("kind"), change.get("claim")))
    k = change.get("kind")
    if k in ("downgrade", "against", "upgrade") and not (change.get("evidence") and
                                                         os.path.exists(os.path.join(ROOT, change["evidence"]))):
        why.append("no evidence in the repository for this %s" % k)
    if k == "test" and not (change.get("registered_at") and change.get("run_at") and
                            change["registered_at"] < change["run_at"]):
        why.append("a refutation test must be registered before it is run")
    if k in ("upgrade", "text") and (not change.get("reviewer") or change.get("reviewer") == doc.get("x-author")):
        why.append("needs a reviewer independent of the author")
    return {"clause": clause, "admitted": not why, "why_not": why}


def authority(claims, doc=None) -> dict:
    """Correction authority granted to others. DECLARED: the share of claims that someone other than the author has
    standing to force a change to (downgrade or record a result against). ENFORCED: the share where that change can
    land without the author, by who can actually merge it today."""
    doc = doc or declaration(claims)
    sc = _sc()
    r = sc.rights(doc, [])
    declared = [c["id"] for c in claims if any(sc.may(r, "change", s, "%s:%s" % (c["id"], k))
                                                for s in doc["sources"] if s != "author"
                                                for k in ("downgrade", "against"))]
    enf = doc.get("x-enforcement", {})
    enforced = [i for i in declared if any(enf.get(k) not in (None, "author merges") for k in ("downgrade", "against"))]
    return {"claims": len(claims), "declared": round(len(declared) / len(claims), 2),
            "enforced": round(len(enforced) / len(claims), 2),
            "errors": sc.errors(doc, ["%s:%s" % (c["id"], k) for c in claims for k in KINDS], [])}


def main(argv):
    if argv[:1] == ["--standing"]:
        json.dump(declaration(load()), open(os.path.join(ROOT, "docs", "register-standing.json"), "w"), indent=1)
        print("wrote docs/register-standing.json")
        return 0
    if argv[:1] == ["propose"] and len(argv) > 1:
        doc = json.load(open(os.path.join(ROOT, "docs", "register-standing.json")))
        print(json.dumps(decide(json.load(open(argv[1])), load(), doc), indent=2))
        return 0
    if argv[:1] == ["authority"]:
        doc = json.load(open(os.path.join(ROOT, "docs", "register-standing.json")))
        a = authority(load(), doc)
        print("correction authority granted to others: declared %.0f%% of claims, enforced %.0f%%" % (
            100 * a["declared"], 100 * a["enforced"]))
        print("declaration valid under contradish.standing/1: %s" % ("yes" if not a["errors"] else a["errors"]))
        return 0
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
