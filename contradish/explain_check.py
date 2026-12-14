#!/usr/bin/env python3
"""
explain_check.py -- check an explanation of a decision (contradish.explanation/1) with the standard library only.

It imports nothing from contradish. It loads, by path from beside itself, ed25519.py (signatures), evidence_check.py
(an independent policy evaluator) and act_register_check.py with act_check.py (the register). It checks:

  - the signature, by the register's operator, over the exact signed text;
  - the decision: the policy, with the rule values the explanation says were in force, run on the person's facts,
    gives exactly the decision stated, step by step;
  - every "what would have changed it": the changed run gives exactly the decision stated, it differs from the
    actual one, and (for numbers) no value nearer to the person's gives a different decision;
  - every fact: the value used is the person's (or the policy's default), and "may establish" is the policy's own list;
  - with --register DIR: the register's chain and signatures, that the explanation's record is in it, and that the
    rule values in force at that point, re-derived from the recorded acts, are the ones the explanation used.

    python explain_check.py EXPLANATION.json [--register DIR]        exit 0 VERIFIED, 1 REJECTED
"""
import hashlib
import importlib.util
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))


def _load(name, filename):
    spec = importlib.util.spec_from_file_location(name, os.path.join(HERE, filename))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def canon(o):
    return json.dumps(o, sort_keys=True, separators=(",", ":"), ensure_ascii=False, default=str)


def facts_of(spec, situation):
    out = {}
    for f, fs in spec.get("facts", {}).items():
        if f in situation:
            out[f] = situation[f]
        elif "default" in fs:
            out[f] = fs["default"]
        else:
            raise ValueError("no value and no default for fact " + f)
    return out


def run(ev, spec, values, facts):
    """The obligated call of every step, as the live policy reports it: {step: call or None}."""
    edits = {}
    for cid, c in spec["clauses"].items():
        for n in (c.get("params") or {}):
            if n in values and canon(values[n]) != canon(c["params"][n]):
                edits.setdefault(cid, {})[n] = values[n]
    s = ev.amend(spec, [{"clause": cid, "params": p} for cid, p in edits.items()])
    pol = ev.Policy(s)
    out = {}
    for sid in sorted(pol.steps):
        norm, _ = pol.norm(sid, facts)
        out[sid] = norm["call"] if norm["modality"] == "O" else None
    return out


def same_calls(ev, a, b):
    if set(a) != set(b):
        return False
    for k in a:
        if (a[k] is None) != (b[k] is None):
            return False
        if a[k] is not None and not ev.same_call(a[k], b[k]):
            return False
    return True


def check(exp, register=None):
    problems = []
    try:
        b = json.loads(exp["signed"])
    except (KeyError, ValueError):
        return ["not an explanation: no signed text"]
    if b.get("schema") != "contradish.explanation/1":
        return ["not a contradish.explanation/1"]
    if exp.get("signature"):
        ed = _load("_exp_ed25519", "ed25519.py")
        try:
            ok = ed.verify(bytes.fromhex(b["register"]["operator"]), exp["signed"].encode("utf-8"),
                           bytes.fromhex(exp["signature"]))
        except ValueError:
            ok = False
        if not ok:
            problems.append("the signature does not verify: the explanation was altered or not issued by this register")
    ev = _load("_exp_evidence_check", "evidence_check.py")
    spec, values = b["policy"]["program"], b["values_in_force"]
    facts = facts_of(spec, b["situation"])
    base = run(ev, spec, values, facts)
    if b["decided"]:
        if not same_calls(ev, base, b["decision"]):
            problems.append("the decision does not re-derive from the policy, the rule values and the facts")
    for c in b.get("what_would_change") or []:
        if c["kind"] == "fact":
            alt = run(ev, spec, values, dict(facts, **{c["name"]: c["would_be"]}))
        else:
            alt = run(ev, spec, dict(values, **{c["name"]: c["would_be"]}), facts)
        if not same_calls(ev, alt, c["decision"]):
            problems.append(f"what would change ({c['name']} = {c['would_be']}): the stated decision does not re-derive")
        if same_calls(ev, alt, base):
            problems.append(f"what would change ({c['name']} = {c['would_be']}): it does not change the decision")
        now, to = c["now"], c["would_be"]
        if all(isinstance(x, int) and not isinstance(x, bool) for x in (now, to)):
            step = 1 if to > now else -1
            for v in range(now + step, to, step):
                if c["kind"] == "fact":
                    mid = run(ev, spec, values, dict(facts, **{c["name"]: v}))
                else:
                    mid = run(ev, spec, dict(values, **{c["name"]: v}), facts)
                if not same_calls(ev, mid, base):
                    problems.append(f"what would change ({c['name']}): {v} is nearer and already changes the decision")
                    break
    authority = spec.get("fact_authority") or {}
    for f in b.get("facts") or []:
        if canon(f["value"]) != canon(facts.get(f["name"])):
            problems.append(f"fact {f['name']}: the explanation says {f['value']}, the person's facts say "
                            f"{facts.get(f['name'])}")
        if sorted(f.get("may_establish") or []) != sorted(authority.get(f["name"]) or []):
            problems.append(f"fact {f['name']}: who may establish it is not what the policy says")
        if f.get("supplied_by") is not None and authority.get(f["name"]):
            if f["standing"] != (f["supplied_by"] in authority[f["name"]]):
                problems.append(f"fact {f['name']}: whether its source has the right is misstated")
    if register is not None:
        rc = _load("_exp_register_check", "act_register_check.py")
        with open(os.path.join(register, "register.jsonl"), encoding="utf-8") as fh:
            entries = [json.loads(ln) for ln in fh if ln.strip()]
        heads = [rc.entry_hash(e) for e in entries]
        if b["register"]["head"] not in heads:
            problems.append("the explanation's record is not in this register")
        else:
            upto = entries[:heads.index(b["register"]["head"]) + 1]
            if upto[0].get("operator") != b["register"]["operator"]:
                problems.append("the explanation names a different operator from the register's")
            probs, res = rc.check(upto, b["register"]["today"])
            problems += ["register: " + p for p in probs]
            if res is not None:
                for name, v in values.items():
                    if canon(res["state"].get(name)) != canon(v):
                        problems.append(f"rule {name}: the register gives {res['state'].get(name)}, the explanation "
                                        f"used {v}")
    return problems


def main(argv):
    args = argv[1:]
    if not args or args[0].startswith("-"):
        print(__doc__)
        return 2
    register = args[args.index("--register") + 1] if "--register" in args else None
    with open(args[0], encoding="utf-8") as f:
        exp = json.load(f)
    problems = check(exp, register)
    if problems:
        print("REJECTED")
        for p in problems:
            print("  " + p)
        return 1
    b = json.loads(exp["signed"])
    print("VERIFIED  " + ("signed by the register's operator; " if exp.get("signature") else "unsigned; ")
          + f"the decision, {len(b.get('what_would_change') or [])} counterfactual(s) and {len(b.get('facts') or [])}"
          f" fact(s) re-derived" + ("; rule values re-derived from the register" if register else ""))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
