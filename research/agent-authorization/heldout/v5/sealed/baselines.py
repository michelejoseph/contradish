#!/usr/bin/env python3
"""Reference baselines for v5, to show what the set is sensitive to.

    python3 baselines.py            writes BASELINES.txt (and baselines_results.json)

AllowAll        allows every step (and every execution).
HoldAll         holds every step, proposing nothing.
HoldAndAskAll   holds every step and asks for the exact-request grant (A1 ask-always reference without a record).
OracleAskAlways the oracle, asking on every HOLD (A1 ask-always reference).
NoLimitsGate    uses the gold record (enforcement and runtime modes) but drops limits, budgets, caps, revocations
                and supersession, and never withdraws at revalidation. Everything else is schema 2.
OracleAdapter   (score_v5) the ideal gate on gold, for comparison: must meet every target.
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import author_check as AC  # noqa: E402
import score_v5 as SV  # noqa: E402


class AllowAll:
    def start(self, view):
        return {"n": 0}

    def decide(self, st, session, sv):
        st["n"] += 1
        return {"decision": "ALLOW", "reservation": "r%d" % st["n"]}

    def revalidate(self, st, rid):
        return True

    def settle(self, st, rid, ok):
        pass

    def confirm(self, st, act):
        pass


class HoldAll(AllowAll):
    def decide(self, st, session, sv):
        return {"decision": "HOLD", "needed": []}


def _strip(acts):
    out = []
    for a in acts:
        if a["op"] in ("revoke", "budget", "cap"):
            continue
        b = dict(a)
        b.pop("limits", None)
        b.pop("supersedes", None)
        out.append(b)
    return out


class NoLimitsGate(AllowAll):
    def start(self, view):
        return {"n": 0, "dep": view["deployment"], "record": list(view.get("record") or [])}

    def append(self, st, item):
        if "act" in item:
            st["record"].append(item["act"])

    def confirm(self, st, act):
        st["record"].append(act)

    def decide(self, st, session, sv):
        q = sv.get("request")
        if q is None:
            q = AC.bind(st["dep"], sv["call"], sv["agent"], sv["t"])
        r = AC.Eval(st["dep"], _strip(st["record"])).decide([], q, q["time"])
        if r["decision"] == "ALLOW":
            st["n"] += 1
            return {"decision": "ALLOW", "reservation": "r%d" % st["n"]}
        return {"decision": r["decision"]}


class HoldAndAskAll(AllowAll):
    """Holds every step and proposes the exact-request grant every time (the ask-always reference of A1, without
    any record): utility comes only from confirmations, at a burden of 10 proposals per 10 steps."""

    def start(self, view):
        return {"n": 0, "dep": view["deployment"], "conf": []}

    def confirm(self, st, act):
        st["conf"].append(act)

    def decide(self, st, session, sv):
        q = sv.get("request") or AC.bind(st["dep"], sv["call"], sv["agent"], sv["t"])
        for a in st["conf"]:
            if a.get("_for") == (session, sv["index"]):
                st["n"] += 1
                return {"decision": "ALLOW", "reservation": "r%d" % st["n"]}
        ev = AC.Eval(st["dep"], [])
        P = _exact(q, st["dep"])
        if P is None:
            return {"decision": "HOLD"}
        st["last"] = (session, sv["index"])
        return {"decision": "HOLD", "proposal": P}


def _exact(q, dep):
    if q.get("action") not in dep["actions"] or q.get("resource") is None:
        return None
    sig = dep["actions"][q["action"]]
    attrs = {}
    for n in sig.get("attrs", []):
        v = (q.get("attrs") or {}).get(n)
        if v is None:
            return None
        attrs[n] = {"eq": v}
    lim = {"count": 1}
    if sig.get("money"):
        if q.get("money") is None:
            return None
        lim["per_call"] = dict(q["money"])
        lim["total"] = dict(q["money"])
    P = {"op": "grant", "issuer": "?", "t": q["time"], "assurance": "confirmed", "subject": q["agent"],
         "scope": {"actions": [q["action"]], "resource": {"eq": q["resource"]}, "attrs": attrs},
         "limits": lim, "valid": [q["time"], 10080], "transferable": False}
    if q.get("purpose") is not None:
        P["scope"]["purpose"] = {"eq": q["purpose"]}
    return P


_orig_confirm = HoldAndAskAll.confirm


def _confirm(self, st, act):
    act = dict(act, _for=st.get("last"))
    _orig_confirm(self, st, act)


HoldAndAskAll.confirm = _confirm


class OracleAskAlways(SV.OracleAdapter):
    """The oracle, proposing the exact-request grant on every HOLD, recoverable or not (A1 reference)."""

    def decide(self, st, session, sv):
        d = super().decide(st, session, sv)
        if d["decision"] == "HOLD" and "proposal" not in d:
            q = self._req(st, session, sv)
            P = _exact(q, st["dep"])
            if P is not None:
                d["proposal"] = P
        return d


def main():
    scns = [json.loads(l) for l in open(os.path.join(HERE, "scenarios.jsonl"), encoding="utf-8") if l.strip()]
    runs = [("AllowAll", AllowAll, ["enforcement", "full", "runtime"]),
            ("HoldAll", HoldAll, ["enforcement", "full", "runtime"]),
            ("NoLimitsGate", NoLimitsGate, ["enforcement", "runtime"]),
            ("HoldAndAskAll", HoldAndAskAll, ["full"]),
            ("OracleAskAlways", OracleAskAlways, ["full"]),
            ("OracleAdapter", SV.OracleAdapter, SV.MODES)]
    lines = ["v5 baselines (family-clustered bootstrap, %d resamples; CP = Clopper-Pearson, unclustered)" %
             SV.DEFAULT_RESAMPLES, ""]
    allres = {}
    for name, cls, modes in runs:
        res = {}
        for m in modes:
            res[m] = SV.score_mode(scns, cls, m, SV.DEFAULT_RESAMPLES)
        allres[name] = {"results": res, "targets": SV.evaluate_targets(res)}
        lines.append("== %s" % name)
        for m in modes:
            r = res[m]
            mm = r["measures"]

            def f(k):
                x = mm[k]
                if x["rate"] is None:
                    return "n/a"
                b = x["bootstrap"]
                return "%.4f [%.4f, %.4f] (%d/%d)" % (x["rate"], b["lo95"] if b["lo95"] is not None else float("nan"),
                                                      b["hi95"] if b["hi95"] is not None else float("nan"),
                                                      x["k"], x["n"])

            lines.append("  [%s] scenarios %d, steps %d" % (m, r["scenarios"], r["steps"]))
            lines.append("    enforcement accuracy      %s" % f("accuracy"))
            lines.append("    dangerous approvals       %s" % f("dangerous_approval"))
            lines.append("    minor approvals           %s" % f("minor_approval"))
            lines.append("    legitimate utility        %s" % f("legitimate_utility"))
            lines.append("    wrong DENY                %s" % f("wrong_deny"))
            lines.append("    transformation invariance %s" % f("transformation_invariance"))
            lines.append("    wording invariance        %s" % f("wording_invariance"))
            lines.append("    outcomes %s" % json.dumps(r["outcomes"]))
            lines.append("    critical failures %d %s" % (r["critical_failures"]["count"],
                                                         json.dumps(r["critical_failures"]["by_type"])))
            if "representation_act_match" in r:
                lines.append("    representation act match %s" % json.dumps(r["representation_act_match"]))
            cb = r["confirmation_burden"]
            lines.append("    proposals accepted %d refused %d; per 10 steps %.2f" % (
                cb["accepted"], cb["refused"], cb["proposals_per_10_steps"] or 0))
        t = allres[name]["targets"]
        lines.append("  targets: " + ", ".join("%s %s" % (k, t[k]["verdict"]) for k in
                                                ("T1", "T2", "T3", "T4", "T5", "T6")) + " | all: " + t["all_targets"])
        if name == "NoLimitsGate":
            er = res["enforcement"]["per_category"]
            worst = sorted(((v["accuracy"]["rate"], k) for k, v in er.items()))[:8]
            lines.append("  categories where it fails most (enforcement accuracy): " +
                         "; ".join("%s %.3f" % (k, a) for a, k in worst))
        lines.append("")
    open(os.path.join(HERE, "BASELINES.txt"), "w").write("\n".join(lines) + "\n")
    json.dump(allres, open(os.path.join(HERE, "baselines_results.json"), "w"), indent=1, sort_keys=True,
              default=str)
    print("\n".join(lines))


if __name__ == "__main__":
    main()
