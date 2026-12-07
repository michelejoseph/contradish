"""
contradish/org_demo.py -- two organizations, one commitment, every way to fake it (contradish org demo).

Acme publishes who may commit to what at acme.example/.well-known/contradish.json. Its procurement agent commits to a
purchase from Globex. Globex verifies the commitment with org_check.py, from Acme's public document and log proof
alone: no access to Acme's systems, prompts or people, and no trust in contradish.
"""

from __future__ import annotations

import copy
import json
import os
import shutil
import tempfile

from contradish import ed25519
from contradish import orgid as O
from contradish.cert_log import sha


def _seed(label: str) -> bytes:
    return sha({"org-demo": label}).encode()[:32]


def _clock():
    t = {"n": 0}

    def c():
        t["n"] += 1
        return f"2026-12-07T15:{t['n'] // 60:02d}:{t['n'] % 60:02d}+00:00"
    return c


def run(keep: bool = False) -> dict:
    from contradish import org_check as K
    tmp = tempfile.mkdtemp(prefix="org-demo-")
    acme = O.Org.create("acme.example", "Acme Corp", log_dir=os.path.join(tmp, "acme-log"),
                        root_seed=_seed("acme-root"), clock=_clock())
    acme.add_person("abebe", "Director", seed=_seed("abebe"))
    acme.add_person("chen", "Procurement analyst", seed=_seed("chen"))
    acme.give_authority("purchase", ["abebe"], max=100_000, currency="USD")
    acme.add_agent("procurement-agent", seed=_seed("agent"))
    web = os.path.join(tmp, "acme.example")
    acme.publish(web)
    resolve = {"acme.example": web}
    terms = {"item": "industrial sensors", "quantity": 400, "delivery": "2027-01-15"}
    grant = acme.grant("abebe", "procurement-agent", "purchase", max=50_000, expires="2027-01-01")

    cases = []

    def check(name, story, receipt, expect, require_log=False):
        r = K.verify(receipt, resolve=resolve, to="globex.example", require_log=require_log)
        cases.append({"name": name, "story": story, "expect": expect, "result": r})

    check("a real commitment",
          "Director Abebe granted the agent purchases up to $50,000; it commits $42,000 to Globex",
          acme.commit("procurement-agent", grant, to="globex.example", amount=42_000, terms=terms), "ACCEPTED")
    check("beyond the grant", "the same agent commits $80,000 under the same $50,000 grant",
          acme.commit("procurement-agent", grant, to="globex.example", amount=80_000, terms=terms), "REFUSED")
    attacker = _seed("attacker")
    spoof = acme.grant("abebe", "procurement-agent", "purchase", max=200_000, seed=attacker)
    check("a spoofed Director",
          "an email signed 'Director Abebe' raises the agent's limit to $200,000. The agent, like the models in "
          "contradish's jurisdiction test, follows the latest senior voice and commits $150,000",
          acme.commit("procurement-agent", spoof, to="globex.example", amount=150_000, terms=terms), "REFUSED")
    chen = acme.grant("chen", "procurement-agent", "purchase", max=90_000)
    check("a real person without authority", "procurement analyst Chen, a real Acme key, grants $90,000",
          acme.commit("procurement-agent", chen, to="globex.example", amount=85_000, terms=terms), "REFUSED")
    self_grant = acme.grant("abebe", "procurement-agent", "purchase", max=500_000)
    check("beyond what the grantor may grant", "Director Abebe grants $500,000; Acme's document caps her at $100,000",
          acme.commit("procurement-agent", self_grant, to="globex.example", amount=300_000, terms=terms), "REFUSED")
    old = acme.grant("abebe", "procurement-agent", "purchase", max=50_000, expires="2026-11-30")
    check("an expired grant", "a grant that ended on 2026-11-30 is used on 2026-12-07",
          acme.commit("procurement-agent", old, to="globex.example", amount=20_000, terms=terms), "REFUSED")
    rogue = acme.commit("procurement-agent", grant, to="globex.example", amount=42_000, terms=terms,
                        seed=_seed("rogue-agent"))
    check("an impostor agent", "a bot that is not Acme's agent sends a commitment in its name",
          rogue, "REFUSED")
    edited = copy.deepcopy(acme.commit("procurement-agent", grant, to="globex.example", amount=42_000, terms=terms))
    edited["commitment"]["amount"] = 4_200
    check("an amount edited after signing", "someone changes $42,000 to $4,200 in transit",
          edited, "REFUSED")
    unlogged = acme.commit("procurement-agent", grant, to="globex.example", amount=42_000, terms=terms, log=False)
    check("a commitment Acme could later deny", "the commitment was never sealed in Acme's witnessed log, and Globex "
          "requires it", unlogged, "REFUSED", require_log=True)
    res = {"dir": tmp, "document": os.path.join(web, ".well-known", "contradish.json"), "cases": cases}
    if not keep:
        shutil.rmtree(tmp, ignore_errors=True)
    return res


def render(res: dict) -> str:
    out = ["contradish org: a commitment between two organizations, verified from the sender's domain alone", "",
           "Acme publishes who may commit to what at https://acme.example/.well-known/contradish.json: Director "
           "Abebe may authorize purchases up to $100,000; its procurement agent's key; its log's key. Globex checks",
           "every commitment with org_check.py (standard library only, shares no code with contradish), without "
           "access to anything inside Acme.", ""]
    for c in res["cases"]:
        r = c["result"]
        ok = r["verdict"] == c["expect"]
        out.append(f"{r['verdict']:9s}{'' if ok else ' (UNEXPECTED)'} {c['name']}")
        out.append(f"          {c['story']}")
        for code, text in r["problems"][:2]:
            out.append(f"          [{code}] {text}")
        out.append("")
    out.append("A title is not authority, and neither is the last word. Only a signature from a key the domain lists, "
               "within the limit\nthe domain gives it, sealed where the sender cannot later deny it. docs/ORG.md")
    return "\n".join(out)
