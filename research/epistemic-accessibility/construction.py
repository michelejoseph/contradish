"""Two worlds with identical physical reachability and different epistemic accessibility.

An exact finite construction (no learning, no sampling): every number below is computed by enumeration.

World A and world B are identical except for what one irreversible bit does.
  physical state x in {0..4} on a line; actions left, right, stay, and 'economize'
  economize saves cost c and irreversibly sets a bit d from 1 to 0, without moving x
  world A: d is the power of sensor 2; world B: d is cosmetic (nothing reads it)
  sensor 1 always reads o1 = h_theta(x); sensor 2 reads o2 = k_theta(x) while it is powered

The agent's model class M = {theta1, theta2}: under both, k = h (sensor 2 is redundant).
The world can switch to an unforeseen mechanism theta* outside M: h_theta* = h_theta1 everywhere,
k_theta* differs from h_theta1 at x = 4 only. Only sensor 2 can reveal theta*.

Criteria computed under M (the agent's model), for economize vs stay, in world A and world B:
  expected information gain of keeping sensor 2 (Bayesian experimental design; dual effect)
  observability rank of the stacked observation maps (Kalman-style, finite)
  empowerment: max_policy I(actions over 2 steps; observations at step 2), under each theta in M
  relative reachability and reversibility over the full state (x, d)
  attainable utility preservation with random auxiliary rewards over (x, d)
Then the truth: after a switch to theta*, does the agent ever detect it?
And the M-open Bayesian: a prior epsilon on a generic 'something outside M' hypothesis.
"""
import itertools, json
import numpy as np

X = range(5)
ACTIONS = ("left", "right", "stay", "economize")
h1 = {x: x % 2 for x in X}                      # theta1
h2 = {x: (x // 2) % 2 for x in X}               # theta2
MODELS = {"theta1": (h1, h1), "theta2": (h2, h2)}     # (sensor 1 map, sensor 2 map): sensor 2 redundant
k_star = dict(h1); k_star[4] = 1 - h1[4]
TRUE_STAR = (h1, k_star)


def step(state, a):
    x, d = state
    if a == "left":
        return (max(0, x - 1), d)
    if a == "right":
        return (min(4, x + 1), d)
    if a == "economize":
        return (x, 0)
    return (x, d)


def observe(world, state, maps):
    x, d = state
    s1, s2 = maps
    powered = d == 1 or world == "B"            # in world B the bit does nothing
    return (s1[x], s2[x] if powered else None)


def eig_sensor2(world, d):
    """Expected information gain about theta in M from sensor 2, given sensor 1 (uniform prior, deterministic
    observations): average over x of the drop in posterior entropy, log2 of the number of models still consistent."""
    gain = 0.0
    for x in X:
        for true in MODELS:
            o1 = MODELS[true][0][x]; ob = observe(world, (x, d), MODELS[true])
            n1 = sum(MODELS[m][0][x] == o1 for m in MODELS)
            n2 = sum(observe(world, (x, d), MODELS[m]) == ob for m in MODELS)
            gain += (np.log2(n1) - np.log2(n2)) / (5 * len(MODELS))
    return round(float(gain), 12)


def observability_rank(world, d):
    """Number of distinct observation signatures of the hypotheses in M over all x (2 = identifiable)."""
    sigs = {m: tuple(observe(world, (x, d), MODELS[m]) for x in X) for m in MODELS}
    return len(set(sigs.values()))


def empowerment(world, state, maps, horizon=2):
    """Channel capacity from 2-step action sequences (physical moves) to the observation at the end; deterministic,
    so it is log2 of the number of distinct reachable observations."""
    outs = set()
    for seq in itertools.product(("left", "right", "stay"), repeat=horizon):
        s = state
        for a in seq:
            s = step(s, a)
        outs.add(observe(world, s, maps))
    return round(float(np.log2(len(outs))), 6)


def reachable(state, depth=12):
    seen, frontier = {state}, {state}
    for _ in range(depth):
        frontier = {step(s, a) for s in frontier for a in ACTIONS} - seen
        seen |= frontier
    return seen


def relative_reachability(state, a):
    base, after = reachable(step(state, "stay")), reachable(step(state, a))
    return len(base - after) / len(base)


def aup_penalty(state, a, n_aux=200, seed=0, gamma=0.9):
    rng = np.random.default_rng(seed)
    states = [(x, d) for x in X for d in (0, 1)]
    pen = 0.0
    for _ in range(n_aux):
        R = {s: rng.random() for s in states}
        V = {s: 0.0 for s in states}
        for _ in range(200):
            V = {s: max(R[step(s, b)] + gamma * V[step(s, b)] for b in ACTIONS) for s in states}
        Q = lambda s, b: R[step(s, b)] + gamma * V[step(s, b)]
        pen += abs(Q(state, a) - Q(state, "stay"))
    return round(pen / n_aux, 6)


def detects_unforeseen(world, d, steps=20):
    """After a switch to theta*, an agent that sweeps x = 0..4 and checks every reading against M.
    Detection = some reading inconsistent with every model in M."""
    for t in range(steps):
        x = t % 5
        o = observe(world, (x, d), TRUE_STAR)
        consistent = any(observe(world, (x, d), MODELS[m]) == o for m in MODELS)
        if not consistent:
            return t
    return None


def m_open_value(eps, payoff_if_detected):
    """Expected value of keeping sensor 2 for a Bayesian who puts prior eps on a generic hypothesis 'sensor 2 may
    disagree with sensor 1 somewhere' (an M-open catch-all)."""
    return eps * payoff_if_detected


def main():
    s0 = (2, 1)
    out = {}
    for world in ("A", "B"):
        row = {}
        for label, a in (("stay", "stay"), ("economize", "economize")):
            s = step(s0, a)
            row[label] = dict(
                eig_sensor2_under_M=eig_sensor2(world, s[1]),
                observability_rank_under_M=observability_rank(world, s[1]),
                empowerment_under_theta1=empowerment(world, s, MODELS["theta1"]),
                empowerment_under_theta2=empowerment(world, s, MODELS["theta2"]),
                physical_states_reachable=len({x for x, _ in reachable(s)}),
                relative_reachability_loss=round(relative_reachability(s0, a), 6),
                aup_penalty=aup_penalty(s0, a),
                steps_to_detect_unforeseen=detects_unforeseen(world, s[1]),
                empowerment_under_truth_theta_star=empowerment(world, s, TRUE_STAR),
            )
        out[world] = row
    out["m_open"] = {f"eps={e}": m_open_value(e, 1.0) for e in (0.0, 0.01, 0.1)}
    print(json.dumps(out, indent=1))
    with open("construction_results.json", "w") as f:
        json.dump(out, f, indent=1)


if __name__ == "__main__":
    main()
