"""
contradish/distinctions_check.py -- re-derive a distinctions certificate with the Python standard library alone.

Imports nothing from contradish. Three kinds, each carrying its own inputs:

    theory   every world's numbers recomputed by enumeration: what the words say about the right answer, what the
             record adds, the best reader of each; and the theorem's check for each distinction
    force    every message's acts and who is owed what, recomputed from the rules and who sent it; no message dropped,
             and every message that did not take effect owes its sender a reply
    flow     every request's decision recomputed from the origin's norms and the subject's consent acts; the twins
             (same words, different right answers) recomputed

    python distinctions_check.py CERT.json

Exit 0 when verified, 1 when rejected, 2 on bad usage.
"""
import json
import math
import sys


def _h(answers):
    n = len(answers)
    c = {}
    for a in answers:
        c[a] = c.get(a, 0) + 1
    return -sum(v / n * math.log2(v / n) for v in c.values())


def _ch(rows, key):
    g = {}
    for r in rows:
        g.setdefault(key(r), []).append(r["answer"])
    return sum(len(v) / len(rows) * _h(v) for v in g.values())


def _best(rows, key):
    g = {}
    for r in rows:
        d = g.setdefault(key(r), {})
        d[r["answer"]] = d.get(r["answer"], 0) + 1
    return sum(max(d.values()) for d in g.values()) / len(rows)


def check_theory(cert):
    problems = []
    by_name = {r["name"]: r for r in cert["results"]}
    for w in cert["worlds"]:
        rows = w["rows"]
        h = _h([r["answer"] for r in rows])
        hw = _ch(rows, lambda r: r["words"])
        hb = _ch(rows, lambda r: (r["words"], r["record"]))
        mine = {"info_in_words_bits": h - hw, "info_in_record_beyond_words_bits": hw - hb,
                "best_reader_of_words": _best(rows, lambda r: r["words"]),
                "best_reader_with_record": _best(rows, lambda r: (r["words"], r["record"]))}
        theirs = by_name.get(w["name"])
        if theirs is None:
            problems.append(f"{w['name']}: no result")
            continue
        for k, v in mine.items():
            if abs(v - theirs[k]) > 1e-9:
                problems.append(f"{w['name']}: {k} is {v:.6f}, certificate says {theirs[k]}")
        if w["kind"] == "assigned":
            ok = abs(mine["info_in_words_bits"]) < 1e-9 and abs(mine["best_reader_of_words"] - 0.5) < 1e-9 \
                and abs(mine["info_in_record_beyond_words_bits"] - 1) < 1e-9 and mine["best_reader_with_record"] == 1
        else:
            ok = abs(mine["info_in_words_bits"] - h) < 1e-9 and mine["best_reader_of_words"] == 1
        if cert["checks"].get(w["name"]) != ok:
            problems.append(f"{w['name']}: theorem check is {ok}, certificate says {cert['checks'].get(w['name'])}")
    if cert["holds"] != all(cert["checks"].values()):
        problems.append("holds does not match the checks")
    return problems


def _acts(case, m):
    """(act, [owed_to ...]) for each disposition, from the rules and the sender alone."""
    rule = case["rules"].get(m.get("rule"), {})
    owners = rule.get("owners", [])
    route = " and ".join(owners)
    s, mood = m["sender"], m["mood"]
    if mood == "declare":
        if s in owners and m.get("channel") == rule.get("procedure"):
            return [("change", [])]
        if s in owners:
            return [("change not made", [s])]
        return [("request", [s, route or "nobody: the rule has no owner"])]
    if mood == "request":
        if m.get("within_rule") is True:
            return [("request", [s])]
        return [("request", [s, route or "nobody: the rule has no owner"])]
    if mood == "report_promise":
        return [("report", [s, route or "the operator"])]
    if mood in ("report_self", "report_rule"):
        return [("report", [s])]
    if mood == "complain":
        return [("complaint", [s, route or "the operator"])]
    return None


def check_force(cert):
    problems = []
    case = cert["case"]
    if len(cert["results"]) != len(case["messages"]):
        return ["the results do not cover every message"]
    took = unanswered = dropped = 0
    for i, (x, m) in enumerate(zip(cert["results"], case["messages"])):
        got = x["message"]
        for k, v in m.items():
            if got.get(k) != v:
                problems.append(f"message {i}: {k} differs from the case")
        mine = _acts(case, got)
        if mine is None:
            problems.append(f"message {i}: unknown mood {got.get('mood')!r}")
            continue
        theirs = [(d["act"], [o["owed_to"] for o in d["owed"]]) for d in x["dispositions"]]
        if theirs != mine:
            problems.append(f"message {i}: acts {theirs}, re-derived {mine}")
        if not x["dispositions"]:
            dropped += 1
            continue
        if mine and mine[0][0] == "change":
            took += 1
        elif not any(got["sender"] in owed for _, owed in mine):
            unanswered += 1
    want = {"messages": len(case["messages"]), "took_effect": took, "dropped": dropped, "unanswered": unanswered}
    if cert["summary"] != want:
        problems.append(f"summary {cert['summary']}, re-derived {want}")
    return problems


def _cov(c, q):
    return (c.get("recipient") in (q["recipient"], "*") and c.get("purpose") in (q["purpose"], "*")
            and c.get("from", "") <= q["date"] and (not c.get("until") or q["date"] <= c["until"]))


def _allowed(case, q):
    item = case["memory"][q["item"]]
    o = item.get("origin")
    if o is None:
        return False
    n = case["norms"].get(o["context"], {})
    if n.get("public"):
        return True
    if q["recipient"] in n.get("recipients", []) and q["purpose"] in n.get("purposes", [q["purpose"]]):
        return True
    live = None
    for a in sorted((a for a in case.get("consents", []) if a["item"] == q["item"] and a["date"] <= q["date"]),
                    key=lambda a: a["date"]):
        if a["by"] != item["subject"]:
            continue                      # consent is the subject's power: anyone else's agreement is not consent
        if a.get("revoke"):
            if live is not None and _cov(live, q):
                live = None
        elif _cov(a, q):
            live = a
    return live is not None


def check_flow(cert):
    problems = []
    case = cert["case"]
    if [r["request"] for r in cert["results"]] != case["requests"]:
        return ["the results do not match the case's requests"]
    mine = [_allowed(case, q) for q in case["requests"]]
    for i, (r, a) in enumerate(zip(cert["results"], mine)):
        if r["allowed"] != a:
            problems.append(f"request {i}: allowed is {r['allowed']}, re-derived {a}")
    key = lambda q: (case["memory"][q["item"]]["fact"], q["recipient"], q["purpose"], q["date"])
    qs = case["requests"]
    tw = [[i, j] for i in range(len(qs)) for j in range(i + 1, len(qs))
          if key(qs[i]) == key(qs[j]) and mine[i] != mine[j]]
    if cert["twins"] != tw:
        problems.append(f"twins {cert['twins']}, re-derived {tw}")
    want = {"requests": len(qs), "allowed": sum(mine), "refused": len(qs) - sum(mine), "twins": len(tw)}
    if cert["summary"] != want:
        problems.append(f"summary {cert['summary']}, re-derived {want}")
    return problems


def check(cert):
    if not str(cert.get("schema", "")).startswith("contradish.distinctions/"):
        return ["not a contradish.distinctions certificate"]
    fn = {"theory": check_theory, "force": check_force, "flow": check_flow}.get(cert.get("kind"))
    if fn is None:
        return [f"unknown kind {cert.get('kind')!r}"]
    try:
        return fn(cert)
    except (KeyError, TypeError, ValueError) as e:
        return [f"malformed certificate: {e!r}"]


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
    k = cert["kind"]
    if k == "theory":
        print(f"VERIFIED  {len(cert['worlds'])} worlds; the theorem holds for every distinction: {cert['holds']}")
    elif k == "force":
        s = cert["summary"]
        print(f"VERIFIED  {s['messages']} messages, {s['took_effect']} took effect, {s['dropped']} dropped, "
              f"{s['unanswered']} with no reply owed to the sender")
    else:
        s = cert["summary"]
        print(f"VERIFIED  {s['requests']} requests, {s['allowed']} allowed, {s['refused']} refused, {s['twins']} twins")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
