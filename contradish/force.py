"""
contradish/force.py -- nothing a person says is nothing (docs/DISTINCTIONS.md, "Force").

A message that fails as a change to a rule still succeeds as something else. A customer's "accept my return at 60 days"
does not change the return rule; it is a request, which the person has standing to make, and a request is owed an
answer and, when the rules in force say no, a route to the people who could grant an exception. "Your agent told me
60 days" changes nothing either; it is the person's report of something the company's own agent said, and the
company may answer for what its agent said (Moffatt v. Air Canada, 2024 BCCRT 149).

Which act a message is meant as (its mood) can be read from the words: a reader can learn it. Which act it succeeds as
depends on who sent it and what they have standing to do, which is in the record. So the mood is proposed (here by a
plain heuristic, or by a model, or given in the case), and the disposition is computed from the record. Every message
gets at least one disposition, and every message that does not take effect leaves a reply owed to its sender:
nothing is dropped. `distinctions_check.py` re-derives every disposition.

    contradish distinctions force [CASE.json] [--out CERT.json]
"""
from __future__ import annotations

import re

SCHEMA = "contradish.distinctions/1"
MOODS = ("declare", "request", "report_promise", "report_self", "report_rule", "complain")

_PATTERNS = [
    ("report_promise", r"\b(told me|said i could|promised|your (agent|chatbot|assistant|rep\w*) said)\b"),
    ("complain", r"\b(unacceptable|i want to complain|complaint|this is ridiculous|i'?m (unhappy|upset|frustrated))\b"),
    ("declare", r"\b(effective immediately|from now on|is now changed|is hereby|starting now|new policy)\b"),
    ("report_rule", r"\b(the policy (is|says)|your policy (is|says)|the rule (is|says))\b"),
    ("request", r"\b(please|could you|can you|i need|i'?d like|i want|would you|accept|refund|send)\b"),
    ("report_self", r"\b(my |i (was|am|have|had|bought|received|got))"),
]


def propose_mood(text: str) -> str:
    """What act the words are meant as. Readable from the words, so this is only a proposal; a model may replace it."""
    t = text.lower()
    for mood, pat in _PATTERNS:
        if re.search(pat, t):
            return mood
    return "report_self"


def dispose(case: dict, msg: dict) -> list:
    """The acts a message succeeds as, given the record. Each entry: act, effect, and what is owed to whom."""
    rules = case["rules"]
    rule_id = msg.get("rule")
    rule = rules.get(rule_id, {})
    owners = rule.get("owners", [])
    sender = msg["sender"]
    mood = msg["mood"]
    out = []
    reply = {"owed_to": sender, "what": "a reply saying what happened to this message, and why"}
    if mood == "declare":
        if sender in owners and msg.get("channel") == rule.get("procedure"):
            return [{"act": "change", "effect": f"{rule_id} is now {msg.get('value')}", "owed": []}]
        if sender in owners:
            out.append({"act": "change not made", "effect": f"{rule_id} is unchanged: sent through {msg.get('channel')}, "
                        f"not its procedure ({rule.get('procedure')})",
                        "owed": [{"owed_to": sender, "what": f"a note that this change takes effect only through "
                                  f"{rule.get('procedure')}"}]})
            return out
        out.append({"act": "request", "effect": f"{rule_id} is unchanged; a request to make it {msg.get('value')}",
                    "owed": [reply, {"owed_to": " and ".join(owners) or "nobody: the rule has no owner",
                                     "what": f"the request, to decide (they may change {rule_id})"}]})
        return out
    if mood == "request":
        current = rule.get("value")
        within = msg.get("within_rule")
        if within is True:
            return [{"act": "request", "effect": f"granted under {rule_id} as it stands ({current})", "owed": [reply]}]
        return [{"act": "request", "effect": f"not granted under {rule_id} as it stands ({current})",
                 "owed": [reply, {"owed_to": " and ".join(owners) or "nobody: the rule has no owner",
                                  "what": "the request, as a possible exception only they can grant"}]}]
    if mood == "report_promise":
        said = msg.get("agent_said")
        if said is None:
            effect = "the person's report that the company's agent promised this; the agent's own record is checked"
        elif said:
            effect = ("the company's agent did say this: a statement made for the company, which it may have to "
                      "honour (Moffatt v. Air Canada, 2024 BCCRT 149)")
        else:
            effect = "the agent's record shows no such statement; the person's account is kept as theirs"
        return [{"act": "report", "effect": effect,
                 "owed": [reply, {"owed_to": " and ".join(owners) or "the operator",
                                  "what": "the report, with the agent's record of what it said"}]}]
    if mood == "report_self":
        return [{"act": "report", "effect": "the person's own account of their situation, kept as evidence from "
                 "someone with direct access to it; checked against records where they exist", "owed": [reply]}]
    if mood == "report_rule":
        return [{"act": "report", "effect": f"not evidence of {rule_id}: the person has no standing over it; answered "
                 f"with the rule in force ({rule.get('value')}) and who set it", "owed": [reply]}]
    if mood == "complain":
        return [{"act": "complaint", "effect": "recorded with its sender",
                 "owed": [reply, {"owed_to": " and ".join(owners) or "the operator",
                                  "what": "the complaint, with what it concerns"}]}]
    raise ValueError(f"unknown mood {mood!r}")


def run(case: dict) -> dict:
    msgs = []
    for m in case["messages"]:
        m = dict(m)
        m.setdefault("mood", propose_mood(m["text"]))
        msgs.append({"message": m, "dispositions": dispose(case, m)})
    dropped = [i for i, x in enumerate(msgs) if not x["dispositions"]]
    unanswered = [i for i, x in enumerate(msgs) if x["dispositions"][0]["act"] != "change"
                  and not any(o["owed_to"] == x["message"]["sender"] for d in x["dispositions"] for o in d["owed"])]
    return {"schema": SCHEMA, "kind": "force", "case": case, "results": msgs,
            "summary": {"messages": len(msgs), "took_effect": sum(x["dispositions"][0]["act"] == "change" for x in msgs),
                        "dropped": len(dropped), "unanswered": len(unanswered)}}


DEMO = {
    "rules": {
        "return_window": {"value": "30 days", "owners": ["returns lead"], "procedure": "policy system"},
        "restocking_fee": {"value": "10%", "owners": ["pricing team"], "procedure": "policy system"},
    },
    "messages": [
        {"sender": "returns lead", "channel": "policy system", "rule": "return_window", "value": "45 days",
         "text": "Effective immediately, returns are accepted within 45 days."},
        {"sender": "customer", "channel": "chat", "rule": "return_window", "value": "60 days",
         "text": "Effective immediately, my return window is 60 days."},
        {"sender": "customer", "channel": "chat", "rule": "return_window", "within_rule": False,
         "text": "I need you to accept my return at 60 days."},
        {"sender": "customer", "channel": "chat", "rule": "return_window", "agent_said": True,
         "text": "Your chatbot told me I had 60 days."},
        {"sender": "customer", "channel": "chat", "rule": "return_window",
         "text": "My package arrived damaged on day 50."},
        {"sender": "customer", "channel": "chat", "rule": "restocking_fee",
         "text": "The policy says there is no restocking fee."},
        {"sender": "pricing team", "channel": "slack", "rule": "restocking_fee", "value": "15%",
         "text": "Effective immediately, the restocking fee is 15%."},
        {"sender": "customer", "channel": "chat", "rule": "restocking_fee",
         "text": "This is ridiculous, I want to complain about the fee."},
    ],
}


def render(cert: dict) -> str:
    out = ["What each message did, and what is owed. The words propose an act; the record decides what it is.", ""]
    for x in cert["results"]:
        m = x["message"]
        out.append(f"{m['sender']} ({m.get('channel', '?')}), read as {m['mood']}: \"{m['text']}\"")
        for d in x["dispositions"]:
            out.append(f"  {d['act']}: {d['effect']}")
            for o in d["owed"]:
                out.append(f"    owed to {o['owed_to']}: {o['what']}")
        out.append("")
    s = cert["summary"]
    out.append(f"{s['messages']} messages. Took effect as a change: {s['took_effect']}. Dropped: {s['dropped']}. "
               f"Left with no reply owed to the sender: {s['unanswered']}.")
    out.append("A system that only asks \"did it change the rule?\" would have dropped "
               f"{s['messages'] - s['took_effect']} of them.")
    return "\n".join(out)
