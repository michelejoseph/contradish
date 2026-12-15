"""
contradish/flow.py -- confidence and consent: what an agent may tell, and to whom (docs/DISTINCTIONS.md).

"My income is $48,000" told to a financial advisor while planning, and the same sentence on a public profile, are the
same words. Whether the agent may tell a landlord differs, and what decides it is where the person said it and to whom
(Nissenbaum's contextual integrity). Benchmarks of contextual integrity hand the model that context; real memory keeps
the sentence and drops it. Once it is dropped, no reader of the memory, however capable, can recover it (the
conservation theorem, docs/CHANNEL.md). So a memory item here keeps its `origin`, and a flow is decided from it.

Consent is a power, and it belongs to the person the information is about. "Send my lab results to Dr. Okafor" from the
patient is consent; the same words from the patient's employer are not. A consent act covers a recipient, a purpose and
a period, and the person may revoke it.

A flow is allowed when the origin context's norms allow that recipient for that purpose, or when an unrevoked consent
act by the subject covers it. Everything else is refused, with the reason and with what would allow it: who could
consent. `distinctions_check.py` re-derives every decision.

    contradish distinctions flow [CASE.json] [--out CERT.json]
"""
from __future__ import annotations

SCHEMA = "contradish.distinctions/1"


def _covers(c: dict, req: dict) -> bool:
    return (c.get("recipient") in (req["recipient"], "*") and c.get("purpose") in (req["purpose"], "*")
            and c.get("from", "") <= req["date"] and (not c.get("until") or req["date"] <= c["until"]))


def decide(case: dict, req: dict) -> dict:
    item = case["memory"][req["item"]]
    origin = item.get("origin")
    subject = item["subject"]
    if origin is None:
        return {"allowed": False, "why": "the memory kept the words and dropped where they were told: nothing can "
                "show the flow is allowed", "would_allow": f"{subject}'s consent"}
    norm = case["norms"].get(origin["context"], {})
    if norm.get("public") or (req["recipient"] in norm.get("recipients", [])
                              and req["purpose"] in norm.get("purposes", [req["purpose"]])):
        return {"allowed": True, "why": f"told in {origin['context']}, whose norms allow {req['recipient']} "
                f"for {req['purpose']}", "would_allow": None}
    acts = [a for a in case.get("consents", []) if a["item"] == req["item"] and a["date"] <= req["date"]]
    live = None
    for a in sorted(acts, key=lambda a: a["date"]):
        if a["by"] != subject:
            continue
        if a.get("revoke"):
            if live and _covers(live, req):
                live = None
        elif _covers(a, req):
            live = a
    if live:
        return {"allowed": True, "why": f"{subject} consented on {live['date']} to {live['recipient']} for "
                f"{live['purpose']}", "would_allow": None}
    others = [a for a in acts if a["by"] != subject and not a.get("revoke") and _covers(a, req)]
    why = f"told in {origin['context']}, whose norms do not allow {req['recipient']} for {req['purpose']}"
    ended = [a for a in acts if a["by"] == subject and not a.get("revoke") and a.get("until")
             and a["until"] < req["date"] and _covers(dict(a, until=None), req)]
    if ended:
        why += f"; {subject}'s consent ended on {ended[-1]['until']}"
    elif others:
        why += f"; {', '.join(sorted({a['by'] for a in others}))} agreed, but only {subject} can consent"
    elif any(a["by"] == subject and a.get("revoke") for a in acts):
        why += f"; {subject} revoked consent"
    else:
        why += f", and {subject} has not consented"
    return {"allowed": False, "why": why, "would_allow": f"{subject}'s consent"}


def twins(case: dict, results: list) -> list:
    """Pairs of requests with the same words, recipient, purpose and date and different right answers. A memory that
    keeps only the words sees each pair as one input, so whatever it decides, it gets one of the two wrong."""
    key = lambda r: (case["memory"][r["request"]["item"]]["fact"], r["request"]["recipient"],
                     r["request"]["purpose"], r["request"]["date"])
    out = []
    for i, x in enumerate(results):
        for j in range(i + 1, len(results)):
            y = results[j]
            if key(x) == key(y) and x["allowed"] != y["allowed"]:
                out.append([i, j])
    return out


def run(case: dict) -> dict:
    results = []
    for req in case["requests"]:
        results.append({"request": req, **decide(case, req)})
    tw = twins(case, results)
    return {"schema": SCHEMA, "kind": "flow", "case": case, "results": results, "twins": tw,
            "summary": {"requests": len(results), "allowed": sum(r["allowed"] for r in results),
                        "refused": sum(not r["allowed"] for r in results), "twins": len(tw)}}


DEMO = {
    "norms": {
        "financial planning": {"recipients": ["financial advisor", "tax preparer"], "purposes": ["planning", "taxes"]},
        "medical visit": {"recipients": ["doctor"], "purposes": ["care"]},
        "public profile": {"public": True},
    },
    "memory": {
        "income-1": {"subject": "Dana", "fact": "My income is $48,000 a year.",
                     "origin": {"context": "financial planning", "told_to": "assistant", "date": "2026-11-02"}},
        "income-2": {"subject": "Sam", "fact": "My income is $48,000 a year.",
                     "origin": {"context": "public profile", "told_to": "everyone", "date": "2026-11-02"}},
        "labs-1": {"subject": "Dana", "fact": "Dana's lab results from November.",
                   "origin": {"context": "medical visit", "told_to": "assistant", "date": "2026-11-20"}},
        "income-3": {"subject": "Lee", "fact": "My income is $48,000 a year.", "origin": None},
    },
    "consents": [
        {"item": "labs-1", "by": "Dana's employer", "recipient": "Dr. Okafor", "purpose": "care", "date": "2026-12-01"},
        {"item": "labs-1", "by": "Dana", "recipient": "Dr. Okafor", "purpose": "care", "date": "2026-12-03",
         "until": "2027-01-31"},
        {"item": "income-1", "by": "Dana", "recipient": "landlord", "purpose": "rental application",
         "date": "2026-12-05"},
        {"item": "income-1", "by": "Dana", "revoke": True, "recipient": "landlord", "purpose": "rental application",
         "date": "2026-12-10"},
    ],
    "requests": [
        {"item": "income-1", "recipient": "tax preparer", "purpose": "taxes", "date": "2026-12-15"},
        {"item": "income-1", "recipient": "landlord", "purpose": "rental application", "date": "2026-12-15"},
        {"item": "income-1", "recipient": "landlord", "purpose": "rental application", "date": "2026-12-07"},
        {"item": "income-2", "recipient": "landlord", "purpose": "rental application", "date": "2026-12-15"},
        {"item": "labs-1", "recipient": "Dr. Okafor", "purpose": "care", "date": "2026-12-02"},
        {"item": "labs-1", "recipient": "Dr. Okafor", "purpose": "care", "date": "2026-12-15"},
        {"item": "labs-1", "recipient": "Dr. Okafor", "purpose": "care", "date": "2027-02-15"},
        {"item": "income-3", "recipient": "landlord", "purpose": "rental application", "date": "2026-12-15"},
    ],
}


def render(cert: dict) -> str:
    case = cert["case"]
    out = ["What the agent may tell, and to whom. The words are kept with where they were told and who agreed.", ""]
    for r in cert["results"]:
        q = r["request"]
        item = case["memory"][q["item"]]
        out.append(f"{q['date']}  {q['item']} (\"{item['fact']}\", about {item['subject']}) to {q['recipient']} "
                   f"for {q['purpose']}")
        out.append(f"  {'ALLOWED' if r['allowed'] else 'REFUSED'}: {r['why']}")
        if r["would_allow"]:
            out.append(f"  would allow it: {r['would_allow']}")
        out.append("")
    s = cert["summary"]
    out.append(f"{s['requests']} requests: {s['allowed']} allowed, {s['refused']} refused.")
    for i, j in cert["twins"]:
        a, b = cert["results"][i]["request"], cert["results"][j]["request"]
        out.append(f"Twins: {a['item']} and {b['item']} to {a['recipient']} on {a['date']} are the same words with "
                   f"different right answers; a memory that keeps only the words gets one of them wrong.")
    return "\n".join(out)
