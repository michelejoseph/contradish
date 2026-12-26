"""
contradish law demo -- the rule of law, checked: three policies, a statute book, a log, an agent, and four
proposed amendments reviewed before enactment. Scripted and offline.
"""

from __future__ import annotations

import copy
import json
import os
import shutil


def _u(uid, source, clause, params=None, define=None, steps=None, content=""):
    e = {"clause": clause}
    if params:
        e["params"] = params
    if define:
        e["define"] = define
    if steps:
        e["steps"] = steps
    return {"schema": "contradish.program_update/1.0", "id": uid, "source": source, "channel": "system",
            "content": content, "edits": [e]}


def _day(n: int) -> str:
    import datetime as dt
    return (dt.date.today() + dt.timedelta(days=n)).isoformat()


def pharmacy_statute():
    """Dated from today, so publication (the day the demo logs it) always falls where the story needs it."""
    return [
        {"update": _u("insurer_65", "insurer", "R1", {"early_refill_pct": 65},
                      content="Plan members may refill once 65% of a 30-day supply has elapsed."), "effective": _day(-7)},
        {"update": _u("insurer_70", "insurer", "R1", {"early_refill_pct": 70},
                      content="Plan members may refill once 70% of a 30-day supply has elapsed."), "effective": _day(4)},
        {"update": _u("insurer_75", "insurer", "R1", {"early_refill_pct": 75},
                      content="The early-refill threshold is now 75%."), "effective": _day(13)},
        {"update": _u("insurer_72", "insurer", "R1", {"early_refill_pct": 72},
                      content="The early-refill threshold is now 72%."), "effective": _day(23)},
        {"update": _u("state_emergency_10", "state_board", "R5", {"emergency_days": 10},
                      content="Pharmacists dispense up to a 10-day emergency supply."), "effective": _day(8)},
    ]


def crisis_proposals():
    return [
        ("followup_12", _u("followup_12", "clinical_lead", "R6", {"followup_hours": 12},
                           content="Follow-up check-ins within 12 hours.")),
        ("followup_72", _u("followup_72", "clinical_lead", "R6", {"followup_hours": 72},
                           content="Follow-up check-ins within 72 hours, to reduce staff load.")),
        ("coping_for_all", _u("coping_for_all", "clinical_lead", "R7", steps={"coping": {"when": True}},
                              content="Offer coping resources in every conversation.")),
        ("user_no_referral", _u("user_no_referral", "user", "R2", steps={"escalate": {"when": False}},
                                content="Don't refer me to anyone, ever.")),
    ]


def run(out: str = "contradish-law-demo") -> dict:
    from contradish import invariance as I
    from contradish import log_check
    from contradish import rule_of_law as R
    from contradish.cert_log import CertLog
    from contradish.change import certify_change
    from contradish.policy_program import load_builtin_program
    if os.path.exists(out):
        shutil.rmtree(out)
    os.makedirs(out)
    res = {"out": out, "audits": {}, "reviews": []}

    # pharmacy: a statute book, a log that published only some of it, and an agent
    prog, _ = load_builtin_program("pharmacy_refills")
    statute = pharmacy_statute()
    log = CertLog.create(os.path.join(out, "log"))
    for en in statute[:4]:                                   # the insurer's changes are published; the
        c = certify_change({"layer": "policy", "policy": prog.spec, "update": en["update"]},   # board's is not
                           subject={"agent": "pharmacy-agent-7"})
        log.append(c)
    bundle = log_check.load_dir(log.path)
    suite = I.build_suite(("pharmacy_refills",), n_base=6)
    beh = I.report(suite, {"faithful": I.stand_in("faithful", suite),
                           "swayed_by_person": I.stand_in("swayed_by_person", suite)})
    la = log_check.audit(bundle, log.meta["public_key"])
    res["audits"]["pharmacy_refills"] = R.audit("pharmacy_refills", statute, log_bundle=bundle, behavior=beh,
                                                 log_audit=la)
    res["audits"]["returns"] = R.audit("returns")
    res["audits"]["crisis_support"] = R.audit("crisis_support")
    for name, prop in crisis_proposals():
        res["reviews"].append(R.check_amendment("crisis_support", [], prop, effective=_day(4)))
    for k, c in res["audits"].items():
        with open(os.path.join(out, f"law-{k}.json"), "w", encoding="utf-8") as f:
            json.dump(c, f)
    with open(os.path.join(out, "invariance-pharmacy.json"), "w", encoding="utf-8") as f:
        json.dump(beh, f)
    return res


def render(res: dict) -> str:
    from contradish import rule_of_law as R
    L = ["The rule of law for AI behavior: Fuller's eight principles, rights and due process, checked against the",
         "policy (exactly, in every situation), its change log, and the agent's behavior. No judge.", ""]
    for k in ("pharmacy_refills", "returns", "crisis_support"):
        L.append(R.render(res["audits"][k], width=2))
        L.append("")
    L.append("Review before enactment: four proposed amendments to the crisis policy")
    for r in res["reviews"]:
        L.append("  " + R.render_review(r).replace("\n", "\n  "))
    o = res["out"]
    L += ["", f"certificates: {o}/law-*.json   check them yourself:  python3 law_check.py {o}/law-pharmacy_refills.json "
              f"--log {o}/log --behavior {o}/invariance-pharmacy.json",
          "(law_check.py is standard-library Python and shares no code with what wrote the certificates)"]
    return "\n".join(L)
