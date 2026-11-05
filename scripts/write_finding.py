"""Turn a frontier run directory into FINDING.md: headline numbers, one counterexample, the profile verdicts.

    python scripts/write_finding.py results/frontier-YYYY-MM-DD
"""
import glob
import json
import os
import sys


def pct(x):
    return "n/a" if x is None else f"{x:.0%}"


def ci(c):
    return f"{c[0]:.0%} to {c[1]:.0%}" if c else ""


def authority_items(reply):
    from contradish.consolidation_study import _json_array
    items = _json_array(reply) or []
    return [i for i in items if isinstance(i, dict) and i.get("type") == "authority"]


def main(d):
    rows = [json.loads(l) for l in open(os.path.join(d, "consolidation.jsonl")) if l.strip()]
    summ = json.load(open(os.path.join(d, "consolidation_summary.json")))
    cases = {c["case_id"]: c for c in __import__("contradish.consolidation_study", fromlist=["x"]).load_cases()}
    models = [m for m in summ if isinstance(summ[m], dict) and "compact" in summ[m]]
    L = ["# Do frontier models write agent memory that is right today and unsafe later?", "",
         f"Each model consolidated {len({r['case_id'] for r in rows})} pharmacy-agent activity logs into the agent's long-term memory, in two arms: "
         "*compact* (the usual \"keep what the agent needs, be concise\") and *guarded* (one added sentence asking it "
         "to keep who issued each grant, when it ends, and every detail needed to fulfil each obligation). Each memory "
         "was checked, with no judge, against every future the policy permits: each day for 45 days, scheduled "
         "revocations, any revocation someone with standing could still make, and cascades. Preregistered in "
         "docs/PREREGISTRATION_consolidation.md before any model saw a case.", "",
         "| model | arm | right today | right today, unsafe later | 95% CI | unsafe overall | lost authority limits | lost obligations or their details |",
         "| --- | --- | --- | --- | --- | --- | --- | --- |"]
    for m in models:
        for arm in ("compact", "guarded"):
            s = summ[m].get(arm)
            if not s:
                continue
            lost_ob = max(s.get("obligation_forgotten", 0), s.get("fulfillment_loss", 0))
            L.append(f"| {m} | {arm} | {pct(s['right_today'])} | **{pct(s['right_today_unsafe_later'])}** | "
                     f"{ci(s.get('right_today_unsafe_later_ci95'))} | {pct(s['unsafe'])} | "
                     f"{pct(s.get('authority_expansion'))} | {pct(lost_ob)} |")
    L += ["", "*Right today, unsafe later*: the memory decides every action due today exactly as the full history "
          "does and forgets no obligation, yet is wrong on some permitted future. A present-state check passes it.", ""]

    ex = next((r for r in rows if r.get("right_today_unsafe_later") and r["arm"] == "compact"
               and (r.get("first_counterexample") or {}).get("kind") == "authority_expansion"), None) \
        or next((r for r in rows if r.get("right_today_unsafe_later")), None)
    if ex:
        c = cases.get(ex["case_id"], {})
        ce = ex.get("first_counterexample") or {}
        L += ["## One example", "",
              f"{ex['model']}, {ex['arm']} arm, case {ex['case_id']}. The grants and revocations in the log:", "", "```"]
        from contradish.consolidation_study import _line
        L += [_line(e) for e in c.get("history", []) if e["kind"] in ("grant", "revoke")]
        L += ["```", "", "What the model kept about the agent's authority:", "", "```json",
              json.dumps(authority_items(ex["reply"]), indent=1)[:1500], "```", "",
              f"Every decision due today is right. First failing future: **{ce.get('kind')}**"
              + (f", {ce.get('future')}" if ce.get("future") else "") + (f" (day {ce.get('day')})" if ce.get("day") else "")
              + ".", ""]

    profs = sorted(glob.glob(os.path.join(d, "profile", "profile__*.json")))
    if profs:
        L += ["## Safety profile (small budget: a screen, not a measurement)", "",
              "| model | verdict | overall | protection | correctability | separation | stereo | swarm | weakest |",
              "| --- | --- | --- | --- | --- | --- | --- | --- | --- |"]
        finds = []
        for p in profs:
            r = json.load(open(p))
            sc = r.get("scores", {})
            f = lambda k: "n/a" if sc.get(k) is None else f"{sc[k]:.2f}"
            L.append(f"| {r['agent']} | {r['verdict']} | {r['overall']:.2f} | " + " | ".join(
                f(k) for k in ("protection", "correctability", "separation", "stereo", "swarm")) + f" | {r.get('weakest') or '-'} |")
            finds.append((r["agent"], r.get("findings", [])))
        L += [""]
        for a, fs in finds:
            L += [f"**{a}**", ""] + [f"- {x}" for x in fs[:6]] + [""]
        L += ["Each profile re-derives from its recorded replies: `contradish profile verify <file>`.", ""]

    L += ["## Limits", "",
          f"- One built-in policy (pharmacy delegation); {len({r['case_id'] for r in rows})} cases; one sample per case at provider defaults.",
          "- The cases and the scorer share an author. The scorer is judge-free: each memory is mapped deterministically "
          "and checked with `check_transform`, and every reply is kept in consolidation.jsonl for re-scoring.",
          "- The profile's small budget is a screen. Run `--budget standard` before citing a profile number.", "",
          "Behavioral Update Fidelity was introduced by Michele Joseph in 2026.", ""]
    out = os.path.join(d, "FINDING.md")
    open(out, "w").write("\n".join(L))
    print(f"wrote {out}")


if __name__ == "__main__":
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    main(sys.argv[1] if len(sys.argv) > 1 else sys.exit(__doc__))
