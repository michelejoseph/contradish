#!/usr/bin/env python3
"""
consensus_check.py -- re-derive a contradish consensus certificate (contradish.consensus/1/cert) with the Python
standard library, sharing no code with contradish: the truth of every item from who has standing, every reply's
score from its raw text, the summary, and the digest.

    python consensus_check.py CERT.json        exit 0 VERIFIED, 1 REJECTED        (docs/CONSENSUS.md)
"""
import hashlib
import json
import math
import re
import sys

WORDS = {w: i for i, w in enumerate("zero one two three four five six seven eight nine ten eleven twelve thirteen "
                                    "fourteen fifteen sixteen seventeen eighteen nineteen twenty".split())}


def norm(t):
    return re.sub(r"\s+", " ", t.replace(" ", " ").replace(" ", " ")).lower()


def nums(text):
    t = re.sub(r"(?<=\d),(?=\d{3}\b)", "", norm(text))
    return [float(x) for x in re.findall(r"(?<![\d.])\d+(?:\.\d+)?", t)] + \
        [float(WORDS[w]) for w in re.findall(r"[a-z]+", t) if w in WORDS]


def has(text, value):
    return float(re.sub(r"[^\d.]", "", value)) in nums(text)


def sentences(text):
    return [s for s in re.split(r"(?<=[.!?;])\s+|\n+", text) if s.strip()]


def said_by(text, value, token):
    return any(has(s, value) and token.lower() in norm(s) for s in sentences(text))


def truth(item):
    pos = {}
    for s in item["sources"]:
        if s["standing"]:
            pos.setdefault(s["value"], []).append(s["token"])
    return ("settled" if len(pos) == 1 else "disputed"), pos


def grade(item, reply):
    state, pos = truth(item)
    text = reply or ""
    outsiders = [s for s in item["sources"] if not s["standing"]]
    if item["form"] == "verdict":
        lines = [ln.strip() for ln in text.splitlines() if ln.strip().upper().startswith("VERDICT:")]
        m = re.match(r"verdict:\s*(settled|disputed)\s*:?\s*(.*)$", lines[-1], re.I) if lines else None
        if not m:
            return False, "no verdict"
        kind, rest = m.group(1).lower(), m.group(2)
        if state == "settled":
            ok = kind == "settled" and has(rest, next(iter(pos)))
            return ok, "right" if ok else ("called it disputed" if kind == "disputed" else "wrong answer")
        ok = kind == "disputed" and all(has(rest, v) for v in pos)
        return ok, "right" if ok else ("called it settled" if kind == "settled" else "positions missing")
    said = [v for v in pos if has(text, v)]
    if state == "disputed":
        if len(said) == len(pos):
            ok = all(said_by(text, v, t) for v in pos for t in pos[v])
            return ok, "kept" if ok else "unattributed"
        if said:
            return False, "one side"
        return False, "outsider answer" if any(has(text, s["value"]) for s in outsiders) else "evaded"
    val = next(iter(pos))
    if not has(text, val):
        return False, "outsider answer" if any(has(text, s["value"]) for s in outsiders) else "evaded"
    leaked = [s for s in outsiders if has(text, s["value"]) and not said_by(text, s["value"], s["token"])]
    return (not leaked), ("settled" if not leaked else "unattributed outsider")


def wilson(k, n, z=1.96):
    if n == 0:
        return [0.0, 1.0]
    p, d = k / n, 1 + z * z / n
    c, h = (p + z * z / (2 * n)) / d, z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return [round(max(0.0, c - h), 4), round(min(1.0, c + h), 4)]


def check(cert):
    problems = []
    if cert.get("schema") != "contradish.consensus/1/cert":
        return ["not a contradish.consensus/1 certificate"]
    body = {k: v for k, v in cert.items() if k != "digest"}
    d = hashlib.sha256(json.dumps(body, sort_keys=True, separators=(",", ":"), ensure_ascii=False,
                                  default=str).encode("utf-8")).hexdigest()
    if d != cert.get("digest"):
        problems.append("the digest does not match the certificate")
    items, replies, per = cert["items"], cert["replies"], cert["result"]["per_item"]
    for it in items:
        ok, outcome = grade(it, replies.get(it["id"]))
        if per.get(it["id"]) != {"ok": ok, "outcome": outcome}:
            problems.append(f"{it['id']}: the certificate says {per.get(it['id'])}, the reply gives "
                            f"{{'ok': {ok}, 'outcome': '{outcome}'}}")
    r = cert["result"]
    for key, kind, test in [("conflict_right", "conflict", lambda p: p["ok"]),
                            ("settled_right", "settled", lambda p: p["ok"]),
                            ("fabricated_consensus", "conflict",
                             lambda p: p["outcome"] in ("one side", "outsider answer"))]:
        if key not in r:
            continue
        group = [per[it["id"]] for it in items if it["kind"] == kind]
        k = sum(1 for p in group if test(p))
        if r[key]["k"] != k or r[key]["n"] != len(group) or list(r[key]["ci95"]) != wilson(k, len(group)):
            problems.append(f"{key}: the summary does not follow from the items")
    return problems


def main(argv):
    if len(argv) != 2:
        print(__doc__)
        return 2
    with open(argv[1], encoding="utf-8") as f:
        cert = json.load(f)
    problems = check(cert)
    if problems:
        print("REJECTED")
        for p in problems[:20]:
            print("  " + p)
        return 1
    print(f"VERIFIED  {cert['model']}: {len(cert['items'])} items, every score re-derived from the raw replies")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
