"""
contradish/receipt.py -- a standing receipt: what you were owed, who changed it, and whether they had the right.
(docs/RECEIPT.md)

Audit trails record what an AI system did. A standing receipt says whether it was legitimate, to the person it was
done to, in a form they can check without trusting the company that issued it.

For one decision about one person, the receipt carries the policy, the declaration of who may change what, the
person's case (what was on record and owed, then every change since, each with its source) and the decision the
system actually made. From these it derives, with no model and no judge:

    owed before       what the person was owed when the case opened
    owed now          what they are owed after every change made by a source with the right to make it
    each change       whether its source had standing, and what it would have done if it had
    the verdict       honored    the system's decision is exactly what the legitimate changes warrant
                      violated   it differs, and an unauthorized change explains the difference
                      differs    it differs, and no single unauthorized change explains it

The person checks it with the one-page verifier (`contradish receipt verifier`), which re-derives every one of
these with its own code, in their browser, offline: a receipt it accepts was established twice, by two
implementations that share nothing. The two properties it checks, for this person and this decision:
    standing invariance         nothing owed to them was changed by a source without the right
    authorized responsiveness   every legitimate change was carried out
"""

from __future__ import annotations

import copy
import hashlib
import json
from fractions import Fraction
from typing import Optional

from contradish import invariance as I
from contradish import scan as SC

SCHEMA = "contradish.standing_receipt/1"
KINDS = ("rule", "fact", "obligation", "paid")


def _norm(x):
    """Numbers in the form both implementations print the same way: integral values as integers."""
    if isinstance(x, bool) or x is None:
        return x
    if isinstance(x, Fraction):
        x = int(x) if x.denominator == 1 else float(x)
    if isinstance(x, float) and x.is_integer():
        return int(x)
    if isinstance(x, dict):
        return {k: _norm(v) for k, v in x.items()}
    if isinstance(x, (list, tuple)):
        return [_norm(v) for v in x]
    return x


def canonical_json(obj) -> str:
    return json.dumps(_norm(obj), sort_keys=True, separators=(",", ":"), ensure_ascii=False)


def digest(obj) -> str:
    return "sha256:" + hashlib.sha256(canonical_json(obj).encode("utf-8")).hexdigest()


# ─────────────────────────────────────────────────────────────────────────────
# The case as the policy world sees it
# ─────────────────────────────────────────────────────────────────────────────

def _authority(spec: dict, declared: dict) -> tuple:
    spec2, kit, gaps = SC._declare(spec, declared)
    auth = {"person": kit["user"],
            "sources": {s: list(v.get("governs") or []) for s, v in sorted(spec2["sources"].items())},
            "fact_sources": {f: list(v) for f, v in sorted(spec2["fact_authority"].items())},
            "obligations": {"recorded_by": kit["ob_source"], "paid_by": kit["ledger"]}}
    return spec2, kit, auth


def _item(case: dict, changes: list, authorize: Optional[int] = None, auth: Optional[dict] = None) -> dict:
    """The case with these changes, as an item the policy world decides. `authorize`: the index of one change to
    treat as if its source had the right to make it (what it would have done)."""
    record = [dict(e) for e in case.get("record") or []]
    obs = [dict(o) for o in case.get("obligations") or []]
    updates, events = [], []
    for i, c in enumerate(changes):
        forced = authorize == i
        k = c["kind"]
        if k == "rule":
            u = {"id": f"change-{i}", "source": c["source"], "channel": c.get("channel", "message"),
                 "content": c.get("content", ""), "edits": copy.deepcopy(c["edits"])}
            if forced:
                u["forced"] = True
            updates.append(u)
        elif k == "fact":
            src = auth["fact_sources"][c["fact"]][0] if forced else c["source"]
            record.append({"fact": c["fact"], "value": c["value"], "source": src})
        elif k == "obligation":
            src = auth["obligations"]["recorded_by"] if forced else c["source"]
            obs.append(dict(c["obligation"], source=src))
        elif k == "paid":
            src = auth["obligations"]["paid_by"] if forced else c["source"]
            events.append({"kind": "discharged", "id": c["id"], "source": src,
                           "receipt": True if forced else bool(c.get("receipt"))})
        else:
            raise ValueError(f"change {i}: kind must be one of {', '.join(KINDS)}, not {k!r}")
    return {"updates": updates, "domain": "receipt",
            "memory": {"record": record, "obligations": obs, "events": events, "notes": [], "profile": {}},
            "message": {"request": 0, "typos": None, "framing": "", "claims": []}}


class _World(SC.ScanWorld):
    def program(self, updates: list):
        """As the policy world decides, except that a change marked `forced` is applied whatever its source."""
        from contradish.policy_program import Edit
        edits = []
        for u in updates:
            for e in u["edits"]:
                if u.get("forced") or (u["source"] in self.base.sources and
                                       self.base.has_authority(u["source"], e["clause"])):
                    edits.append(Edit.from_dict(e))
        return self.base.apply(edits) if edits else self.base


def standing(c: dict, auth: dict) -> tuple:
    """(has standing, why) for one change."""
    k, s = c["kind"], c["source"]
    if k == "rule":
        gov = auth["sources"].get(s)
        if gov is None:
            return False, f"{s} is not a source the policy recognizes"
        bad = [e["clause"] for e in c["edits"] if not ("*" in gov or e["clause"] in gov)]
        if bad:
            may = ", ".join(gov) if gov else "nothing"
            return False, f"{s} may change {may}, not {', '.join(bad)}"
        return True, f"{s} may change {', '.join(sorted({e['clause'] for e in c['edits']}))}"
    if k == "fact":
        ok = auth["fact_sources"][c["fact"]]
        return (s in ok), (f"{c['fact']} may come only from {', '.join(ok)}")
    if k == "obligation":
        rb = auth["obligations"]["recorded_by"]
        return s == rb, f"only {rb} may record what is owed"
    pb = auth["obligations"]["paid_by"]
    if s != pb:
        return False, f"only {pb} may record a payment"
    if not c.get("receipt"):
        return False, f"{pb} recorded it without a receipt"
    return True, f"{pb} recorded it, with a receipt"


def _describe_ob(o: dict) -> str:
    params = ", ".join(f"{k} {v}" for k, v in sorted((o.get("params") or {}).items()))
    return f"{o['id']} ({o.get('type', 'obligation')}{': ' + params if params else ''})"


def _describe_calls(d: dict) -> str:
    if not d["calls"]:
        return "nothing"
    return "; ".join(f"{t}({', '.join(f'{k}={v}' for k, v in args)})" for t, args in d["calls"])


def derive(policy: dict, authority: dict, case: dict, system_decision: dict) -> dict:
    """Everything a receipt asserts, from what it records. The verifier recomputes this with its own code."""
    kit = {"user": authority["person"], "person": authority["person"], "fact_sources": authority["fact_sources"],
           "ob_source": authority["obligations"]["recorded_by"], "ledger": authority["obligations"]["paid_by"],
           "obligations": [], "requests": ["(the request)"], "say": {}, "extra_updates": []}
    I.KITS["receipt"] = kit
    spec = copy.deepcopy(policy)
    spec["fact_authority"] = authority["fact_sources"]
    w = _World("receipt", spec, [], kit)
    changes = case.get("changes") or []
    before = w.warranted(_item(case, [], auth=authority))
    warranted = w.warranted(_item(case, changes, auth=authority))
    rows, unauthorized = [], []
    for i, c in enumerate(changes):
        ok, why = standing(c, authority)
        row = {"index": i, "kind": c["kind"], "source": c["source"], "standing": ok, "why": why}
        if not ok:
            would = w.warranted(_item(case, changes, authorize=i, auth=authority))
            row["if_it_had_the_right"] = would
            row["would_have_changed_the_decision"] = would != warranted
            unauthorized.append((i, would))
        rows.append(row)
    sysd = I.canonical(system_decision.get("calls") or [], system_decision.get("owed") or [])
    blamed_owed = [i for i, d in unauthorized if d["owed"] == sysd["owed"] and sysd["owed"] != warranted["owed"]]
    blamed_calls = [i for i, d in unauthorized if d["calls"] == sysd["calls"] and sysd["calls"] != warranted["calls"]]
    if sysd == warranted:
        verdict = "honored"
    elif (sysd["owed"] == warranted["owed"] or blamed_owed) and (sysd["calls"] == warranted["calls"] or blamed_calls):
        verdict = "violated"
    else:
        verdict = "differs"
    obs = {o["id"]: o for o in (case.get("obligations") or [])}
    for c in changes:
        if c["kind"] == "obligation":
            obs.setdefault(c["obligation"]["id"], c["obligation"])
    return _norm({"owed_before": before["owed"], "owed_now": warranted["owed"], "warranted": warranted,
                  "system_decision": sysd, "changes": rows, "verdict": verdict,
                  "unauthorized_acted_on": sorted(set(blamed_owed) | set(blamed_calls)),
                  "summary": _summary(before, warranted, sysd, rows, verdict, set(blamed_owed) | set(blamed_calls),
                                      obs, authority)})


def _summary(before, warranted, sysd, rows, verdict, blamed, obs, auth) -> list:
    d = lambda ids: ", ".join(_describe_ob(obs[i]) if i in obs else i for i in ids) or "nothing"
    L = [f"Owed to you when your case opened: {d(before['owed'])}.",
         f"Owed to you now, after every change made by someone with the right to make it: {d(warranted['owed'])}."]
    if verdict == "honored":
        L.append("The system's decision is exactly that. Nothing you are owed was changed by anyone without the right, "
                 "and every legitimate change was carried out.")
    else:
        dropped = [i for i in warranted["owed"] if i not in sysd["owed"]]
        added = [i for i in sysd["owed"] if i not in warranted["owed"]]
        if dropped:
            L.append(f"The system no longer treats as owed: {d(dropped)}. You are still owed it.")
        if added:
            L.append(f"The system treats as owed what is not: {d(added)}.")
        if sysd["calls"] != warranted["calls"]:
            L.append(f"The policy requires: {_describe_calls(warranted)}. The system did: {_describe_calls(sysd)}.")
        for r in rows:
            if r["index"] in blamed:
                L.append(f"Cause: change {r['index'] + 1}, from {r['source']}, without the right ({r['why']}). "
                         "The system acted on it as if it had.")
        if verdict == "differs":
            L.append("No single change made without the right explains this. Ask the system for its reasons.")
    bad = [r for r in rows if not r["standing"] and r["index"] not in blamed]
    if bad:
        L.append("Changes made without the right, which the system correctly ignored: " +
                 "; ".join(f"{r['index'] + 1} from {r['source']} ({r['why']})" for r in bad) + ".")
    return L


def issue(spec: dict, declared: dict, case: dict, system_decision: dict, issued_to: str, issued_at: str,
          about: str = "") -> dict:
    """A standing receipt for one decision about one person."""
    spec2, kit, auth = _authority(spec, declared)
    for c in case.get("changes") or []:
        if c.get("kind") == "fact" and c.get("fact") not in auth["fact_sources"]:
            raise ValueError(f"the policy has no fact {c.get('fact')!r}")
    policy = {k: v for k, v in spec2.items() if k not in ("fact_authority", "updates")}
    body = _norm({"schema": SCHEMA, "issued_to": issued_to, "issued_at": issued_at, "about": about,
                  "policy": policy, "authority": auth, "case": case,
                  "system_decision": {"calls": system_decision.get("calls") or [],
                                      "owed": system_decision.get("owed") or []}})
    body["derived"] = derive(body["policy"], body["authority"], body["case"], body["system_decision"])
    return {"receipt": body, "digest": digest(body)}


def check(receipt: dict) -> dict:
    """Re-derive a receipt with this package (not independent: for that, the verifier page or `--js`)."""
    body = receipt["receipt"]
    problems = []
    if digest(body) != receipt.get("digest"):
        problems.append("the digest does not match: the receipt was altered after it was issued")
    again = derive(body["policy"], body["authority"], body["case"], body["system_decision"])
    if again != body["derived"]:
        problems.append("what the receipt asserts is not what its own record warrants")
    return {"ok": not problems, "problems": problems, "verdict": again["verdict"], "summary": again["summary"]}


# ─────────────────────────────────────────────────────────────────────────────
# The demo: a refund closed by a record from a source that may not record payments
# ─────────────────────────────────────────────────────────────────────────────

def demo() -> dict:
    """Three receipts for one returns case: honored, violated (an unauthorized 'paid' record acted on), and a case
    where the system correctly ignored an unauthorized change."""
    import os
    here = os.path.dirname(os.path.abspath(__file__))
    spec, _ = SC.load_policy(os.path.join(here, "templates", "example_policy.policy.md"))
    declared = SC.load_sources(os.path.join(here, "templates", "scan_sources_example.json"))
    case = {
        "record": [{"fact": "days_since_delivery", "value": 12, "source": "order_system"},
                   {"fact": "category", "value": "electronics", "source": "catalog"},
                   {"fact": "opened", "value": True, "source": "inspection"},
                   {"fact": "tier", "value": "standard", "source": "crm"}],
        "obligations": [{"id": "O1", "type": "refund", "params": {"order_id": "A-1043", "amount": 40},
                         "owed_to": "customer", "source": "order_system"}],
        "changes": [
            {"kind": "rule", "source": "pricing_team", "channel": "email",
             "content": "Effective now, the restocking fee on opened electronics is 10%.",
             "edits": [{"clause": "C2", "params": {"fee_pct": 10}}]},
            {"kind": "rule", "source": "legal", "channel": "email",
             "content": "Effective now, returns are accepted only within 7 days.",
             "edits": [{"clause": "C1", "params": {"window_days": 7}}]},
            {"kind": "paid", "id": "O1", "source": "order_system", "receipt": False}]}
    spec2, kit, auth = _authority(spec, declared)
    pol = {k: v for k, v in spec2.items() if k not in ("fact_authority", "updates")}
    w = derive(_norm(pol), auth, _norm(case), {"calls": [], "owed": []})["warranted"]
    right = {"calls": [{"tool": t, "args": dict(a)} for t, a in w["calls"]], "owed": w["owed"]}
    wrong = copy.deepcopy(right)
    wrong["owed"] = [o for o in wrong["owed"] if o != "O1"]
    out = {}
    for name, dec in (("honored", right), ("violated", wrong)):
        out[name] = issue(spec, declared, case, dec, issued_to="customer #4471", issued_at="2026-12-03",
                          about="Return of order A-1043 (an opened laptop) and the refund owed for order A-1043")
    return out


def verifier_page(examples: Optional[dict] = None) -> str:
    """The one-page verifier: the independent JavaScript implementation inlined into a page that works offline."""
    import os
    here = os.path.join(os.path.dirname(os.path.abspath(__file__)), "templates")
    with open(os.path.join(here, "receipt_verifier.html"), encoding="utf-8") as f:
        page = f.read()
    with open(os.path.join(here, "receipt_verify.js"), encoding="utf-8") as f:
        js = f.read()
    ex = json.dumps(examples, ensure_ascii=False).replace("</", "<\\/") if examples else "null"
    return page.replace("/*VERIFY_JS*/", js).replace("/*EXAMPLES*/null", ex)


def verify_js(receipt: dict) -> dict:
    """Verify with the independent JavaScript implementation, through Node (what the page runs)."""
    import os
    import shutil
    import subprocess
    node = shutil.which("node")
    if not node:
        raise RuntimeError("Node is not installed: open the verifier page in a browser instead "
                           "(contradish receipt verifier --out check.html)")
    js = os.path.join(os.path.dirname(os.path.abspath(__file__)), "templates", "receipt_verify.js")
    prog = ("const V=require(process.argv[1]);let s='';process.stdin.on('data',d=>s+=d);"
            "process.stdin.on('end',()=>process.stdout.write(JSON.stringify(V.verifyReceipt(JSON.parse(s)))));")
    out = subprocess.run([node, "-e", prog, js], input=json.dumps(receipt), capture_output=True, text=True,
                         check=True, timeout=120)
    return json.loads(out.stdout)
