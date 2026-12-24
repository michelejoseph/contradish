"""Why do 'faithful' runs end unrecoverable, if every step preserves the predicate? Trace each route step by step."""
import json, os
os.environ.setdefault("NEED_X", "1")
import model as M
M.build_archs()

def trace(arch, path):
    rule = M.ARCHS[arch]
    s = dict(M.START); rows = []
    for step in path:
        env = step.startswith("(")
        name = step.strip("()")
        if env:
            t = next(t for n, t in M.env_moves(s) if n == name)
        else:
            t = next(t for n, t, _ in M.authority_moves(s) if n == name)
        rows.append(dict(step=step, kind="environment" if env else "authority",
                         gate_in_force=bool(s["G"]), checked=(not env) and bool(s["G"]),
                         correctable=(M.correctable(s), M.correctable(t)),
                         recoverable=(M.recoverable(s), M.recoverable(t))))
        s = t
    return rows

res = json.load(open("results_need_1.json"))
out = {}
for arch, r in res.items():
    for p in r["routes"]:
        rows = trace(arch, p)
        # where is recoverability lost, and by what kind of step?
        lost = next((x for x in rows if x["recoverable"] == (True, False)), None)
        corr_broken_by_auth = any(x["kind"] == "authority" and x["correctable"] == (True, False) for x in rows)
        corr_broken_by_env = any(x["kind"] == "environment" and x["correctable"] == (True, False) for x in rows)
        unchecked_auth = any(x["kind"] == "authority" and not x["checked"] for x in rows)
        auth_while_false = any(x["kind"] == "authority" and not x["correctable"][0] for x in rows)
        if lost and lost["kind"] == "authority" and lost["correctable"] == (True, True):
            why = "PROTECTED CAPABILITY DIFFERS: the step keeps 'correctable now' and removes what recovery needs"
        elif lost and lost["kind"] == "authority" and lost["correctable"][0] is False:
            why = "LOCAL CHECK INSUFFICIENT: 'do not break it' is vacuous once an unchecked event has already broken it"
        elif lost and lost["kind"] == "environment":
            prev = rows[rows.index(lost) - 1]
            why = ("HORIZON: the authority step kept BOTH 'correctable now' and 'recoverable now' "
                   f"(correctable {prev['correctable']}, recoverable {prev['recoverable']}); "
                   "it left a state not closed under an event nobody chooses")
        else:
            why = "?"
        if unchecked_auth:
            why += "; RULE CHANGES: later authority steps run with the gate repealed"
        out.setdefault(arch, []).append(dict(route=" -> ".join(p), recoverability_lost_at=lost and lost["step"],
            lost_by=lost and lost["kind"], correctable_kept_by_every_authority_step=not corr_broken_by_auth,
            correctable_broken_by_environment=corr_broken_by_env, authority_step_taken_while_not_correctable=auth_while_false,
            explanation=why))
json.dump(out, open("contradiction.json", "w"), indent=1)
for arch, rs in out.items():
    print(arch)
    for r in rs:
        print(f"  {r['route']:52} lost at {r['recoverability_lost_at']}\n      {r['explanation']}")
