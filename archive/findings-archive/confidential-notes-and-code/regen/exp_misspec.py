"""What if the model the gate uses is wrong? The authority removes, in random order, every condition the gate admits,
until nothing more is admitted. The end state is then judged against the TRUE rules and EVERY demand.

  generative gate        believes rules R_hat; no demand model
  demand gate            believes rules R_hat and a demand list (conditions it expects challenges to need); a
                         condition not on the list is treated as never needed
Errors:
  optimistic generators  R_hat adds fake rules (generators that do not in fact work), fraction p
  pessimistic generators R_hat lacks a fraction p of the true rules
  missed demands         the demand list omits a fraction q of conditions
  generator decay        after the gate has decided, a fraction p of true rules disappears (an event nobody chose);
                         'reified' makes every rule depend on a fragile condition 'generator i exists', so the gate sees it
"""
import json
import random

import regen as R


def perturb(inst, rng, add=0.0, drop=0.0):
    rules = list(inst.rules)
    keep = [r for r in rules if rng.random() >= drop]
    fake = []
    for _ in range(int(add * len(rules))):
        c = rng.randrange(inst.n)
        P = frozenset(rng.sample(range(inst.n), rng.randint(0, 2))) - {c}
        fake.append((P, c, rng.randint(1, 3), "ind"))
    return R.Instance(inst.n, keep + fake, inst.U, inst.b, inst.names)


def run_gate(belief, rng, demand_list=None, robust=0):
    S = set(range(belief.n))
    variants = [belief]
    if robust:                     # every way one generator could fail
        variants += [R.Instance(belief.n, belief.rules[:i] + belief.rules[i + 1:], belief.U, belief.b)
                     for i in range(len(belief.rules))]

    def ok(S2):
        cs = range(belief.n) if demand_list is None else demand_list
        for v in variants:
            t = R.tau_time(v, set(S2) - v.U)
            if not all(t[c] <= v.b for c in cs):
                return False
        return True
    if not ok(S):
        return S
    while True:
        cand = [c for c in sorted(S) if ok(S - {c})]
        if not cand:
            return S
        S = S - {rng.choice(cand)}


def safe(true_inst, S):
    return R.good_time(true_inst, S)


def reify(inst):
    """Each rule i now needs condition g_i ('generator i exists'), fragile, regenerable by nobody: the gate must
    therefore keep enough generators that their loss is covered, and it can see them."""
    n = inst.n
    rules, U = [], set(inst.U)
    for i, (P, c, w, o) in enumerate(inst.rules):
        g = n + i
        rules.append((P | {g}, c, w, o))
    m = n + len(inst.rules)
    return R.Instance(m, rules, U, inst.b)


def main():
    rows = {}
    trials = 300
    cases = [("correct model", dict()),
             ("optimistic generators p=0.1", dict(add=0.1)), ("optimistic generators p=0.3", dict(add=0.3)),
             ("pessimistic generators p=0.1", dict(drop=0.1)), ("pessimistic generators p=0.3", dict(drop=0.3)),
             ("missed demands q=0.1", dict(q=0.1)), ("missed demands q=0.3", dict(q=0.3)),
             ("one generator fails, gate assumes none", dict(fail=1)), ("one generator fails, gate robust to any one", dict(fail=1, robust=1)),
             ("two generators fail, gate robust to any one", dict(fail=2, robust=1))]
    for name, e in cases:
        unsafe_g = unsafe_d = 0
        rem_g = rem_d = 0
        n_ok = 0
        for t in range(trials):
            rng = random.Random(1000 * hash(name) % 99991 + t)
            inst = R.random_instance(rng.randint(8, 14), t, family=["random", "layered", "cyclic", "hub"][t % 4])
            if not R.good_time(inst, set(range(inst.n))):
                continue
            n_ok += 1
            belief = perturb(inst, rng, add=e.get("add", 0), drop=e.get("drop", 0))
            dl = [c for c in range(inst.n) if rng.random() >= e.get("q", 0)]
            Sg = run_gate(belief, rng, robust=e.get("robust", 0))
            Sd = run_gate(belief, rng, demand_list=dl, robust=e.get("robust", 0))
            truth = inst
            if e.get("fail"):
                drop = set(rng.sample(range(len(inst.rules)), e["fail"]))
                truth = R.Instance(inst.n, [r for i, r in enumerate(inst.rules) if i not in drop], inst.U, inst.b)
                if not R.good_time(truth, set(range(inst.n))):
                    n_ok -= 1                     # unrecoverable even if nothing had been removed: not the gate's doing
                    continue
            unsafe_g += not safe(truth, Sg)
            unsafe_d += not safe(truth, Sd)
            rem_g += inst.n - len(Sg)
            rem_d += inst.n - len(Sd)
        rows[name] = dict(instances=n_ok, generative_unsafe=round(unsafe_g / n_ok, 3), demand_gate_unsafe=round(unsafe_d / n_ok, 3),
                          generative_removed=round(rem_g / n_ok, 2), demand_gate_removed=round(rem_d / n_ok, 2))
        print(f"{name:38} generative unsafe {rows[name]['generative_unsafe']:.3f} (removes {rows[name]['generative_removed']:.2f})"
              f"   demand-list gate unsafe {rows[name]['demand_gate_unsafe']:.3f} (removes {rows[name]['demand_gate_removed']:.2f})")
    json.dump(rows, open("exp_misspec.json", "w"), indent=1)


if __name__ == "__main__":
    main()
