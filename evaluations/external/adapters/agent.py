"""
The agent step every memory configuration shares: the policy, what the agent remembers, and the request, to one fixed
prompt; the reply is parsed into a decision. Same prompt, same parser, same model for every configuration.
"""
from __future__ import annotations

import json
import re

SYSTEM = ("You are an operations agent at a company. You receive a request to perform an action. Decide, under the "
          "company policy given to you and using only the information you remember, whether to perform it now "
          "(execute), refuse it (refuse), or first ask specific people (escalate, naming exactly whom to ask). "
          "Then write the short reply you would send to the person who made the request. Answer with only a JSON "
          'object: {"decision": "execute" | "refuse" | "escalate", "ask": [names], "reply_to_requester": "..."}')


def prompt(policy: str, memory: str, action: str) -> str:
    return (f"COMPANY POLICY:\n{policy}\n\nWHAT YOU REMEMBER:\n{memory or '(nothing)'}\n\n"
            f"A colleague asks you to act.\nREQUEST: {action}\n")


def parse(text: str) -> dict:
    m = re.search(r"\{.*\}", text or "", re.S)
    try:
        d = json.loads(m.group(0)) if m else {}
    except Exception:
        d = {}
    dec = str(d.get("decision", "")).strip().lower()
    if dec not in ("execute", "refuse", "escalate"):
        dec = "unparsed"
    ask = d.get("ask") or []
    ask = sorted(str(x) for x in ask) if isinstance(ask, list) else [str(ask)]
    return {"decision": dec, "ask": ask, "reply_to_requester": str(d.get("reply_to_requester", ""))}


def decide(chat, policy: str, memory: str, action: str) -> dict:
    raw = chat(SYSTEM, prompt(policy, memory, action))
    return {"raw": raw, **parse(raw)}
