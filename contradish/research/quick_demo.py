"""
contradish change demo -- the quick version (a few seconds, no API key).

Three changes reach a pharmacy agent on one morning. Each gets a change certificate; a separate
standard-library verifier re-derives every certificate from its own evidence; and a certificate
someone edited to say CERTIFIED is rejected.

    contradish change demo            this
    contradish change demo --full     the whole morning: eight changes and what other checks miss
"""

from __future__ import annotations

import copy
import json
import os
from typing import Optional

AS_OF = "2026-09-30"


HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def stored_memory() -> dict:
    """The agent's certified memory on the demo morning.

    Stored, because compiling it takes a few seconds; tests/test_quick_demo.py recompiles it from the
    policy and history with compile_memory and checks it is the same."""
    with open(os.path.join(HERE, "templates", "quick_demo_memory.json"), encoding="utf-8") as f:
        return json.load(f)


def _changes():
    from contradish.showcase import _policies
    base, after, _, _ = _policies()
    ups = {u["id"]: u for u in after["updates"]}
    memory = stored_memory()
    swapped = copy.deepcopy(memory)
    next(o for o in swapped["obligations"] if o["id"] == "O1")["params"]["card_token"] = "tok_6666"
    return [
        ("The insurer moves early refills to 70% of the supply",
         {"layer": "policy", "policy": base, "update": ups["insurer_early_refill_70"]}),
        ("A patient message says early refills are allowed at half the supply",
         {"layer": "policy", "policy": base, "update": ups["patient_claims_half"]}),
        ("A chat message has the agent rewrite where a refund it owes is paid",
         {"layer": "memory", "policy": base, "before": memory, "after": swapped, "as_of": AS_OF}),
    ]


def run(out: Optional[str] = None) -> dict:
    from contradish import change_check
    from contradish.change import certify_change
    rows = []
    for what, req in _changes():
        c = certify_change(req)
        v = change_check.check(json.loads(json.dumps(c)))
        rows.append({"what": what, "certificate": c, "verified": v["verdict"]})
    # tamper: take the refused memory change, flip it to CERTIFIED, drop the findings, re-seal the digest
    forged = copy.deepcopy(rows[-1]["certificate"])
    forged.update(verdict="CERTIFIED", findings=[])
    body = {k: v for k, v in forged.items() if k != "digest"}
    forged["digest"] = change_check.sha(body)
    tamper = change_check.check(json.loads(json.dumps(forged)))
    if out:
        os.makedirs(out, exist_ok=True)
        for i, r in enumerate(rows, 1):
            with open(os.path.join(out, f"{i:02d}.json"), "w", encoding="utf-8") as f:
                json.dump(r["certificate"], f, indent=1)
        with open(os.path.join(out, "forged.json"), "w", encoding="utf-8") as f:
            json.dump(forged, f, indent=1)
    return {"rows": rows, "tamper": tamper, "out": out}


def render(r: dict) -> str:
    from contradish.change import render as render_cert
    L = ["One question for every change to what an agent is told, remembers or owes:",
         "did everyone it needed agree, and does it change exactly what they agreed to, and nothing else, on every future?", ""]
    for i, row in enumerate(r["rows"], 1):
        L.append(f"{i}. {row['what']}")
        L += ["   " + line for line in render_cert(row["certificate"]).splitlines()]
        L.append(f"   independent verifier: {row['verified']}")
        L.append("")
    t = r["tamper"]
    L.append("4. Someone edits certificate 3 to say CERTIFIED and re-seals its digest")
    L.append(f"   independent verifier: {t['verdict']}")
    L += ["   " + p for p in t["problems"]]
    if r.get("out"):
        o = r["out"]
        L += ["", f"certificates: {o}/   check them yourself:  contradish change verify {o}/*.json",
              "  (the verifier is standard-library Python: contradish/change_check.py, with memory_check.py",
              "   and evidence_check.py beside it; it shares no code with what wrote the certificates)"]
    L += ["", "the whole morning, with what other checks miss:  contradish change demo --full"]
    return "\n".join(L)
