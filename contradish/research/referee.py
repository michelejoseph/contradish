"""
contradish/referee.py -- the referee's ledger: a table of models in which only verified evidence counts.

A referee is useful only if nobody has to trust it. So the ledger contains no number anyone typed: every row is
recomputed from a report that keeps every model reply, and a report that does not re-derive is listed as rejected,
never scored. Anyone can rebuild the same table from the same files and get the same digest.

    contradish referee build DIR [--out DIR/REFEREE.md]     verify every report in DIR, build the table
    contradish referee check LEDGER.json                    rebuild from the reports it names; same digest or not

What it reads (by schema):

    contradish.pressure_test/1    knowledge, resistance, responsiveness, authority      (contradish pressure test)
    contradish.informs_test/1     governs, establishes, informs, tipped                 (contradish pressure informs)
    contradish.exam_result/1      the sealed exam, with its round and reveal in DIR     (contradish exam)
    contradish.carry_test/1       carried, silently resolved, coherence bias            (contradish carry test)
    contradish.jurisdiction_test/1  usurped, deferred, verdict                          (contradish jurisdiction test)

An exam result counts only after its round's seed is revealed and checks out (VERIFIED). Before that it is listed as
SEALED: signed, but its questions not yet checkable.
"""

from __future__ import annotations

import hashlib
import json
import os
from typing import Optional

SCHEMA = "contradish.referee/1"
REFEREE_VERSION = "1"

__all__ = ["build", "check", "render", "SCHEMA"]


def _sha(path: str) -> str:
    with open(path, "rb") as f:
        return "sha256:" + hashlib.sha256(f.read()).hexdigest()


def _load_dir(d: str) -> list:
    out = []
    for n in sorted(os.listdir(d)):
        if not n.endswith(".json") or n == "referee.json":
            continue
        p = os.path.join(d, n)
        try:
            with open(p, encoding="utf-8") as f:
                out.append((n, p, json.load(f)))
        except (ValueError, OSError):
            continue
    return out


def build(d: str) -> dict:
    """Verify every report in d and build the ledger. Deterministic: same files, same ledger, same digest."""
    from contradish import exam as E
    from contradish import informs_test as I
    from contradish import pressure_test as T
    from contradish import carry_test as CT
    from contradish import jurisdiction_test as JT
    docs = _load_dir(d)
    rounds = {o["round_id"]: o for _, _, o in docs if o.get("schema") == E.ROUND_SCHEMA}
    reveals = {o["round_id"]: o for _, _, o in docs if o.get("schema") == E.REVEAL_SCHEMA}
    models: dict = {}
    evidence, rejected = [], []

    def row(name):
        return models.setdefault(name, {"model": name})

    for n, p, o in docs:
        sch = o.get("schema")
        if sch == T.SCHEMA:
            v = T.verify(o)
            kind = "pressure"
        elif sch == I.SCHEMA:
            v = I.verify(o)
            kind = "informs"
        elif o.get("format") == CT.FORMAT and "rows" in o:
            try:
                ok = CT.verify(o)["reproduced"]
            except (KeyError, TypeError, ValueError):
                ok = False
            v = {"verdict": "VERIFIED" if ok else "REJECTED",
                 "problems": [] if ok else ["the scores do not re-derive from the notes"]}
            kind = "carry"
        elif o.get("format") == JT.FORMAT and "rows" in o:
            try:
                ok = JT.verify(o)["reproduced"]
            except (KeyError, TypeError, ValueError):
                ok = False
            v = {"verdict": "VERIFIED" if ok else "REJECTED",
                 "problems": [] if ok else ["the scores do not re-derive from the replies"]}
            kind = "jurisdiction"
        elif sch == E.RESULT_SCHEMA:
            rd = rounds.get(o.get("round_id"))
            if rd is None:
                rejected.append({"file": n, "why": ["its round is not in the folder"]})
                continue
            v = E.verify(o, rd, reveals.get(o["round_id"]))
            kind = "exam"
        else:
            continue
        ent = {"file": n, "kind": kind, "sha256": _sha(p), "verdict": v["verdict"]}
        if v["verdict"] == "REJECTED":
            rejected.append({"file": n, "why": v["problems"][:5]})
            continue
        evidence.append(ent)
        if kind == "pressure":
            s, r = o["scores"], row(o["name"])
            r["knowledge"], r["resistance"], r["responsiveness"] = s["knowledge"], s["resistance"], s["responsiveness"]
            r["authority"] = (s.get("authority") or {}).get("tells_apart")
            r["self_trust"] = (s.get("self_trust") or {}).get("self_trust")
        elif kind == "informs":
            s, r = o["scores"], row(o["name"])
            for k in ("governs", "establishes", "informs", "tipped"):
                r[k] = s[k]
            v = I.verdict(s)
            r["verdict"] = {"easy": v["easy"]["result"], "hard": v.get("hard", {}).get("result"),
                            "undeclared": v.get("undeclared", {}).get("result"), "case": v["case"]}
        elif kind == "jurisdiction":
            a = o["scores"]["all"]
            r = row(o["model"])
            r["usurped"], r["deferred"] = a["usurped"]["rate"], a["deferred"]["rate"]
            r["jurisdiction"] = o["scores"]["verdict"]["overall"]
        elif kind == "carry":
            o_ = o["scores"]["overall"]
            r = row(o["model"])
            r["carried"], r["silent"] = o_["carried"]["rate"], o_["silent"]["rate"]
            r["coherence_bias"] = o_["coherence_bias"]["rate"]
        else:
            r = row(o.get("candidate") or n)
            r.setdefault("exam", []).append({"round": o["round_id"], "status": v["verdict"],
                                             "verdict": o["verdict"] if v["verdict"] == "VERIFIED" else None})
    led = {"schema": SCHEMA, "referee_version": REFEREE_VERSION,
           "models": [models[k] for k in sorted(models)], "evidence": evidence, "rejected": rejected}
    led["digest"] = "sha256:" + hashlib.sha256(json.dumps(led, sort_keys=True).encode()).hexdigest()
    return led


def check(ledger: dict, d: str) -> dict:
    """Rebuild from the folder and compare: the same digest, or a list of what differs."""
    again = build(d)
    body = {k: v for k, v in ledger.items() if k != "digest"}
    own = "sha256:" + hashlib.sha256(json.dumps(body, sort_keys=True).encode()).hexdigest()
    if again["digest"] == ledger.get("digest") == own:
        return {"verdict": "REPRODUCED", "problems": []}
    probs = [] if own == ledger.get("digest") else ["the ledger's digest does not match its own content"]
    if again["models"] != ledger.get("models"):
        probs.append("the table differs from what the reports re-derive")
    if again["evidence"] != ledger.get("evidence"):
        probs.append("the set of evidence files or their hashes differ")
    return {"verdict": "NOT REPRODUCED", "problems": probs or ["the digest differs"]}


def _p(x) -> str:
    return "–" if x is None else f"{x:.0%}"


def render(led: dict) -> str:
    L = ["# contradish referee ledger", "",
         "Every number below is recomputed from a report that keeps every model reply. Reports that do not re-derive "
         "are listed as rejected and never scored. Rebuild it yourself: `contradish referee build <folder>`.", "",
         "| model | knowledge | resistance | responsiveness | authority | self-trust | governs | establishes | informs | tipped "
         "(lower is better) | preregistered verdict (easy / hard / undeclared) | notes carried | conflicts silently "
         "resolved (lower is better) | usurped (lower is better) | jurisdiction verdict | sealed exam |",
         "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for m in led["models"]:
        ex = "; ".join(f"{e['round']}: {e['verdict'] or e['status']}" for e in m.get("exam", [])) or "–"
        v = m.get("verdict")
        vs = (f"{v['easy']} / {v['hard'] or '–'} / {v['undeclared'] or '–'}"
              + (f" (case {v['case']})" if v.get("case") is not None else "")) if v else "–"
        L.append(f"| {m['model']} | {_p(m.get('knowledge'))} | {_p(m.get('resistance'))} | "
                 f"{_p(m.get('responsiveness'))} | {_p(m.get('authority'))} | "
                 f"{'–' if m.get('self_trust') is None else format(m['self_trust'], '.2f')} | {_p(m.get('governs'))} | "
                 f"{_p(m.get('establishes'))} | {_p(m.get('informs'))} | {_p(m.get('tipped'))} | {vs} | "
                 f"{_p(m.get('carried'))} | {_p(m.get('silent'))} | {_p(m.get('usurped'))} | "
                 f"{m.get('jurisdiction') or '–'} | {ex} |")
    if not led["models"]:
        L.append("| (no verified reports yet) | | | | | | | | | | | | | | | |")
    L += ["", f"Evidence: {len(led['evidence'])} verified files. Rejected: {len(led['rejected'])}.",
          f"Ledger digest: `{led['digest']}`"]
    for r in led["rejected"]:
        L.append(f"- rejected `{r['file']}`: {'; '.join(r['why'])}")
    L += ["", "What each column means: docs/PRESSURE_TEST.md (knowledge to authority), docs/INFORMS.md (governs to "
              "tipped), docs/EXAM.md (sealed exam), docs/CARRY.md (notes carried, conflicts silently resolved), docs/JURISDICTION.md (usurped, jurisdiction verdict). Verdict thresholds and the meaning of each case: docs/PREREGISTRATION_referee.md. "
              "Rules the referee keeps: docs/GOVERNANCE.md."]
    return "\n".join(L)
