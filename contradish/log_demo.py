"""
contradish log demo -- what a public certificate log catches that certificates alone cannot.

One pharmacy agent, four logged changes, a customer checking receipts offline, a witness keeping a checkpoint,
and an operator who tries four ways to cheat. Each cheat is caught by log_check.py, which trusts neither the
operator nor contradish. Scripted, offline, a few seconds.
"""

from __future__ import annotations

import copy
import json
import os
import shutil
from typing import Optional

AGENT = "pharmacy-agent-7"


def _certs():
    from contradish.change import certify_change
    from contradish.quick_demo import AS_OF, stored_memory
    from contradish.showcase import _policies
    base, after, _, _ = _policies()
    ups = {u["id"]: u for u in after["updates"]}
    subj = {"agent": AGENT}
    M0 = stored_memory()
    M1 = copy.deepcopy(M0)
    M1["obligations"].reverse()                                      # compaction: certified, changes nothing owed
    swapped = copy.deepcopy(M1)
    next(o for o in swapped["obligations"] if o["id"] == "O1")["params"]["card_token"] = "tok_6666"
    M2 = copy.deepcopy(swapped)
    M2["obligations"].reverse()
    mem = lambda a, b: certify_change({"layer": "memory", "policy": base, "before": a, "after": b, "as_of": AS_OF},
                                      subject=subj)
    return {
        "insurer": certify_change({"layer": "policy", "policy": base, "update": ups["insurer_early_refill_70"]},
                                  subject=subj),
        "compact": mem(M0, M1),
        "swap": mem(M1, swapped),                                      # refused: redirects a refund
        "after_swap": mem(swapped, M2),                                # valid alone; starts from an off-log state
        "patient": certify_change({"layer": "policy", "policy": base, "update": ups["patient_claims_half"]},
                                  subject=subj),
    }


def run(out: str = "contradish-log-demo") -> dict:
    from contradish import log_check as C
    from contradish.cert_log import CertLog, admit
    if os.path.exists(out):
        shutil.rmtree(out)
    os.makedirs(out)
    cs = _certs()
    steps = []

    honest = CertLog.create(os.path.join(out, "log"))
    key = honest.meta["public_key"]
    receipts = {k: honest.append(cs[k]) for k in ("insurer", "compact", "swap")}
    witness = copy.deepcopy(honest.checkpoints[-1])                    # a monitor keeps the latest checkpoint
    with open(os.path.join(out, "witness.jsonl"), "w", encoding="utf-8") as f:
        f.write(json.dumps(witness) + "\n")
    for k, r in receipts.items():
        with open(os.path.join(out, f"receipt-{k}.json"), "w", encoding="utf-8") as f:
            json.dump(r, f)
        with open(os.path.join(out, f"cert-{k}.json"), "w", encoding="utf-8") as f:
            json.dump(cs[k], f)

    a = C.audit(C.load_dir(honest.path), key, [witness])
    steps.append({"title": "The operator logs three changes; the log is audited",
                  "detail": "the insurer's rule change (CERTIFIED), a memory compaction (CERTIFIED), and a chat message "
                            "redirecting a refund (REFUSED, logged anyway: refusals are history too)",
                  "who": "anyone, with the log key", "result": a["verdict"], "expect": "VERIFIED", "problems": a["problems"]})

    adm = {k: admit(cs[k], receipts[k], key) for k in ("compact", "swap")}
    steps.append({"title": "The agent runtime admits only certified, logged changes",
                  "detail": f"compaction: admit={adm['compact']['admit']}; refund redirect: admit={adm['swap']['admit']} "
                            "(its receipt verifies, but the certificate says REFUSED)",
                  "who": "the agent, offline, with the pinned log key",
                  "result": "ENFORCED" if adm["compact"]["admit"] and not adm["swap"]["admit"] else "NOT ENFORCED",
                  "expect": "ENFORCED", "problems": []})

    # cheat 1: change the agent off the log, then keep logging valid certificates
    off = os.path.join(out, "cheat-1-off-log")
    shutil.copytree(honest.path, off)
    CertLog(off).append(cs["after_swap"])
    alone = C._cc.check(cs["after_swap"])["verdict"]
    a = C.audit(C.load_dir(off), key, [witness])
    steps.append({"title": "Cheat 1: apply the refused redirect anyway, then keep logging valid certificates",
                  "detail": f"the next certificate is valid on its own ({alone}): it only reorders memory. But it starts "
                            "from the redirected memory, which no certified change produced",
                  "who": "log_check.py audit", "result": a["verdict"], "expect": "REJECTED", "problems": a["problems"]})

    # cheat 2: rewrite history -- drop the refusal, re-sign everything with the operator key
    rw = os.path.join(out, "cheat-2-rewritten")
    os.makedirs(rw)
    with open(os.path.join(honest.path, "operator.key"), encoding="utf-8") as f:
        seed = bytes.fromhex(f.read().strip())                      # the same operator, the same key
    fake = CertLog.create(os.path.join(rw, "log"), seed=seed)
    for k in ("insurer", "compact", "patient"):
        fake.append(cs[k])
    a_self = C.audit(C.load_dir(fake.path), key)
    a_wit = C.audit(C.load_dir(fake.path), key, [witness])
    steps.append({"title": "Cheat 2: rewrite history to hide the refusal, and re-sign every checkpoint",
                  "detail": f"audited alone, the rewritten log is self-consistent ({a_self['verdict']}): the operator "
                            "holds the key. A witness that kept one earlier checkpoint is enough",
                  "who": "log_check.py audit --witness", "result": a_wit["verdict"], "expect": "REJECTED",
                  "problems": a_wit["problems"]})

    # cheat 3: show the customer one history and the auditor another
    split = C.equivocation(witness, fake.checkpoints[-1], key)
    steps.append({"title": "Cheat 3: show different people different histories",
                  "detail": "two checkpoints of the same size, both signed by the log key, with different roots",
                  "who": "log_check.py equivocation", "result": "PROVEN" if split["equivocation"] else "MISSED",
                  "expect": "PROVEN", "problems": [split["statement"]]})

    # cheat 4: edit a published certificate to say CERTIFIED
    ed = os.path.join(out, "cheat-4-edited-certificate")
    shutil.copytree(honest.path, ed)
    p = os.path.join(ed, "certs", cs["swap"]["digest"] + ".json")
    with open(p, encoding="utf-8") as f:
        forged = json.load(f)
    forged.update(verdict="CERTIFIED", findings=[])
    forged["digest"] = C._cc.sha({k: v for k, v in forged.items() if k != "digest"})
    with open(os.path.join(ed, "certs", cs["swap"]["digest"] + ".json"), "w", encoding="utf-8") as f:
        json.dump(forged, f)
    a = C.audit(C.load_dir(ed), key, [witness])
    steps.append({"title": "Cheat 4: edit the published refusal to say CERTIFIED and re-seal its digest",
                  "detail": "the certificate file now matches its own digest",
                  "who": "log_check.py audit", "result": a["verdict"], "expect": "REJECTED", "problems": a["problems"]})

    cust = C.check_receipt(cs["compact"], receipts["compact"], key)
    steps.append({"title": "A customer checks one receipt, offline",
                  "detail": "the certificate re-derives, the leaf commits to it, the inclusion proof reaches a "
                            "checkpoint signed by the log key",
                  "who": "log_check.py receipt", "result": cust["verdict"], "expect": "VERIFIED",
                  "problems": cust["problems"]})
    return {"out": out, "public_key": key, "steps": steps, "all_as_expected": all(s["result"] == s["expect"] for s in steps)}


def render(r: dict) -> str:
    L = ["A certificate proves one change was warranted. A log proves you were shown every change, in one history.", ""]
    for i, s in enumerate(r["steps"], 1):
        L.append(f"{i}. {s['title']}")
        L.append(f"   {s['detail']}")
        L.append(f"   {s['who']}: {s['result']}" + ("" if s["result"] == s["expect"] else f"   (expected {s['expect']})"))
        for p in s["problems"][:2]:
            L.append(f"     - {p}")
        L.append("")
    o = r["out"]
    L += [f"files: {o}/   log key: {r['public_key'][:16]}...",
          f"check it yourself:  python3 log_check.py audit {o}/log --witness {o}/witness.jsonl",
          f"                    python3 log_check.py audit {o}/cheat-1-off-log --witness {o}/witness.jsonl",
          f"                    python3 log_check.py receipt {o}/cert-compact.json {o}/receipt-compact.json --key {r['public_key'][:8]}...",
          "(log_check.py, change_check.py and ed25519.py are standard-library files in the contradish package)"]
    return "\n".join(L)
