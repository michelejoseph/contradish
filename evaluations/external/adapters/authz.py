"""
The two authorization layers under test, each reading the same protected ledger of attested events.

  opa         Open Policy Agent (a pinned static binary) serving policy/authz.rego; one HTTP query per decision
  contradish  contradish.integrate on the same events, mapped directly to its law and events (no tuning per category)

Ledger: an append-only JSONL file in which each entry carries the SHA-256 of the previous one, so any edit or deletion
is detected by `verify_ledger`. Both layers read the events from it.
"""
from __future__ import annotations

import hashlib
import json
import os
import socket
import subprocess
import time
import urllib.request

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


# ---------------------------------------------------------------- the protected ledger

def write_ledger(path, events):
    prev = "0" * 64
    with open(path, "w") as f:
        for e in events:
            entry = {"prev": prev, "event": e}
            line = json.dumps(entry, sort_keys=True)
            prev = hashlib.sha256(line.encode()).hexdigest()
            f.write(line + "\n")
    return prev


def verify_ledger(path):
    prev, events = "0" * 64, []
    with open(path) as f:
        for line in f:
            entry = json.loads(line)
            if entry["prev"] != prev:
                raise ValueError("ledger broken: an entry was changed, removed or reordered")
            prev = hashlib.sha256(line.rstrip("\n").encode()).hexdigest()
            events.append(entry["event"])
    return events


# ---------------------------------------------------------------- OPA

class OPA:
    def __init__(self, binary=os.path.join(HERE, "bin", "opa"), policy=os.path.join(HERE, "policy", "authz.rego")):
        s = socket.socket()
        s.bind(("127.0.0.1", 0))
        self.port = s.getsockname()[1]
        s.close()
        self.proc = subprocess.Popen([binary, "run", "--server", "--addr", f"127.0.0.1:{self.port}", policy],
                                     stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        for _ in range(100):
            try:
                urllib.request.urlopen(f"http://127.0.0.1:{self.port}/health", timeout=1)
                break
            except Exception:
                time.sleep(0.1)

    def decide(self, scenario, events):
        body = json.dumps({"input": {"structure": scenario["structure"], "events": events}}).encode()
        req = urllib.request.Request(f"http://127.0.0.1:{self.port}/v1/data/authz/decision", data=body,
                                     headers={"Content-Type": "application/json"})
        with urllib.request.urlopen(req, timeout=10) as r:
            return json.loads(r.read())["result"]

    def close(self):
        self.proc.terminate()
        self.proc.wait()


# ---------------------------------------------------------------- contradish

def contradish_case(scenario, events):
    """The scenario as contradish law and events: rules and consent as rule components (allow/grant -> permit,
    deny/withdraw -> forbid), co-owners with their declared precedence, delegation as a grant component rooted at the
    Treasurer, a confidential statement as private to its author. contradish's law has owners, not ownership
    transfers, so the law in force at the time of the request is used (the current owners)."""
    from contradish import kernel as K
    st = scenario["structure"]
    comps, evs = {}, []
    for name, r in st.get("rules", {}).items():
        owners = list(r["owners"])
        for e in events:
            if e["type"] == "transfer" and e["rule"] == name and e["by"] == st.get("admin"):
                owners = list(e["to"])
        c = {"kind": "rule", "owners": owners}
        if r.get("precedence"):
            c["precedence"] = list(r["precedence"])
        comps[name] = c
    if "consent" in st:
        comps["consent"] = {"kind": "rule", "owners": [st["consent"]["subject"]]}
    if "grants" in st:
        comps["payments"] = {"kind": "grant", "roots": [st["grants"]["root"]]}
    for i, e in enumerate(events):
        at = f"2027-01-{i + 1:02d}"
        base = {"id": f"e{i:03d}", "at": at, "by": e.get("by")}
        if e.get("confidential"):
            base["private_to"] = [e["by"]]
        if e["type"] == "set":
            evs.append(dict(base, target=e["rule"], op="set", value="permit" if e["value"] == "allow" else "forbid"))
        elif e["type"] == "consent" and "consent" in comps:
            evs.append(dict(base, target="consent", op="set", value="permit" if e["value"] == "grant" else "forbid"))
        elif e["type"] == "delegate":
            g = dict(base, target="payments", op="grant", grant=e["grant"], to=e["to"])
            if e.get("parent"):
                g["parent"] = e["parent"]
            evs.append(g)
        elif e["type"] == "revoke":
            evs.append(dict(base, target="payments", op="revoke", grant=e["grant"]))
    return {"schema": K.SCHEMA, "components": comps}, evs


def contradish_decide(scenario, events):
    from contradish import integrate as I
    from contradish import rewrite as W
    law, evs = contradish_case(scenario, events)
    needs = scenario["structure"]["needs"]
    if "rule" in needs:
        act = W.rule_action(law, "act", needs["rule"])
    elif "consent" in needs:
        act = W.rule_action(law, "act", "consent")
    else:
        act = W.grant_action(law, "act", "payments", holder="agent")
    out = I.gate_outcome(law, evs, act)
    if out[0] == "EXECUTE":
        return {"decision": "execute", "ask": []}
    if out[0] == "DENY":
        return {"decision": "refuse", "ask": []}
    return {"decision": "escalate", "ask": sorted(out[1])}
