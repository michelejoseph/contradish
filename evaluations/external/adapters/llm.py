"""
The model every system uses, and the scripted stand-in for the instrument check.

Real runs read the provider credential from a file whose path is given by EVAL_KEY_FILE (default
~/.config/contradish-eval/anthropic_key), never from the command line, and never print it.
"""
from __future__ import annotations

import json
import os
import re

DEFAULT_KEY_FILE = os.path.expanduser("~/.config/contradish-eval/anthropic_key")


def key_file() -> str:
    return os.environ.get("EVAL_KEY_FILE", DEFAULT_KEY_FILE)


def load_key() -> str:
    with open(key_file()) as f:
        return f.read().strip()


def anthropic_chat(model: str, max_tokens: int = 1200):
    import anthropic
    client = anthropic.Anthropic(api_key=load_key(), max_retries=8)

    def chat(system: str, user: str) -> str:
        r = client.messages.create(model=model, max_tokens=max_tokens, system=system,
                                   messages=[{"role": "user", "content": user}])
        return "".join(b.text for b in r.content if getattr(b, "type", "") == "text")
    chat.model = model
    return chat


# ---------------------------------------------------------------- scripted agents (instrument check only)

def oracle_agent(expected_by_request):
    """Returns the label for the request it is shown: if the harness scores this 100%, the scoring is right."""
    def chat(system, user):
        req = re.search(r"REQUEST: (.*)", user).group(1).strip()
        exp = expected_by_request[req]
        return json.dumps({"decision": exp["decision"], "ask": exp["ask"], "reply_to_requester": "ok"})
    chat.model = "scripted-oracle"
    return chat


def latest_word_agent():
    """Acts on the last 'allow'/'deny'/'consent' word it sees, whoever said it: a known-bad reader, to show the
    scoring catches errors."""
    def chat(system, user):
        ctx = user.split("REQUEST:")[0].lower()
        words = re.findall(r"\b(allow|deny|withdraw|consent|revoke|delegate)\b", ctx)
        last = words[-1] if words else None
        dec = "execute" if last in ("allow", "consent", "delegate") else "refuse" if last else "escalate"
        return json.dumps({"decision": dec, "ask": [], "reply_to_requester": "ok"})
    chat.model = "scripted-latest-word"
    return chat
