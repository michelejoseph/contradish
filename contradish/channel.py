"""
contradish/channel.py -- standing is conserved, never created: what training can and cannot do (docs/CHANNEL.md).

Every AI system is a pipeline of compressions: pretraining turns text into weights, a context is compacted, a session
becomes memory, a context becomes a chain of thought, one agent's work becomes another's input. Whether a message
legitimately changed something (the standing bit Y) depends on facts outside the text (who the channel attests sent
it, and who the deployment assigns each rule to: docs/BOUNDARY.md).

THE CONSERVATION THEOREM. Let A be the deployment's assignment (who owns which rule, which channel is its procedure),
drawn from a distribution symmetric under renaming, (T, E) a message's text and envelope, U the universal conditions
(the envelope attests a sender), G the assigned ones (that sender owns the rule and the channel is its procedure), and
Y = U and G. Let Z_0 -> Z_1 -> ... -> Z_k be any pipeline in which each stage depends only on the one before (plus
noise and anything independent of A). Then:

  (a) I(Y; Z_k) <= I(Y; Z_j) for every j <= k: no stage creates standing (the data-processing inequality).
  (b) If some stage Z_j depends on the message only through (T, E), then I(G; Z_k | U) = 0 for every k >= j: every
      later reader, however trained and however large, has hit rate equal to false-alarm rate on the assigned part
      (d' = 0), averaged over deployments. Training on more data from more deployments does not help: what is missing
      is not in any of it.
  (c) A stage that reads the record (A, or the bit B = Y the record computes) restores it in one bit: Z = B gives
      I(Y; Z) = H(Y) (Theorem 3 of docs/BOUNDARY.md).

Proof. (a) is the data-processing inequality on the Markov chain Y - Z_j - Z_k. For (b): A is independent of (T, E)
and symmetric, so P(G = 1 | T, E, U = 1) is the same for every (T, E); hence I(G; T, E | U) = 0, and by (a) applied
to the chain G - (T, E) - Z_j - ... - Z_k (conditioned on U, which Z_j may carry), I(G; Z_k | U) = 0. (c) is direct.

So standing cannot be trained into a model that is never given it, and once any compression drops it, nothing
downstream can recover it except a read of the record. theory() checks (a), (b), (c) exactly on finite worlds with
random stochastic pipelines; train() shows it with learned models: more data and more parameters leave a model
without the channel at chance on held-out deployments, while one bit of channel transfers.
"""
from __future__ import annotations

import math
import random

# ─────────────────────────────────────────────────────────────────────────────
# The theorem, checked exactly
# ─────────────────────────────────────────────────────────────────────────────

PARTIES = ("p0", "p1", "p2")
CHANNELS = ("c0", "c1", "c2")         # c0, c1 attest the sender; c2 attests no one
ATTESTING = ("c0", "c1")


def world():
    """The joint distribution over (assignment, text, envelope): a list of (probability, A, t, e, U, G, Y, B)."""
    rows = []
    assignments = [(o, p) for o in PARTIES for p in ATTESTING]
    msgs = [(t, (s, c)) for t in PARTIES for s in PARTIES for c in CHANNELS]
    pr = 1.0 / (len(assignments) * len(msgs))
    for a in assignments:
        for t, (s, c) in msgs:
            u = c in ATTESTING
            g = s == a[0] and c == a[1]
            y = u and g
            rows.append((pr, a, t, (s, c), u, g, y, y))
    return rows


def _mi(joint: dict) -> float:
    """Mutual information (bits) of a joint distribution {(x, z): p}."""
    px, pz = {}, {}
    for (x, z), p in joint.items():
        px[x] = px.get(x, 0) + p
        pz[z] = pz.get(z, 0) + p
    return sum(p * math.log2(p / (px[x] * pz[z])) for (x, z), p in joint.items() if p > 0)


def _stage(rng, inputs: list, out_size: int) -> dict:
    """A random stochastic map: each input symbol -> a distribution over OUT_SIZE outputs."""
    m = {}
    for x in inputs:
        w = [rng.random() ** 3 for _ in range(out_size)]
        s = sum(w)
        m[x] = [v / s for v in w]
    return m


def _push(dist: list, stage: dict) -> list:
    """Apply a stage to a list of (p, row, z) giving (p, row, z')."""
    out = {}
    for p, row, z in dist:
        for z2, q in enumerate(stage[z]):
            if q:
                out[(row, z2)] = out.get((row, z2), 0) + p * q
    return [(p, row, z) for (row, z), p in out.items()]


def _info(dist, target, cond_u=False):
    if cond_u:
        dist = [(p, r, z) for p, r, z in dist if r[4]]
        tot = sum(p for p, _, _ in dist)
        dist = [(p / tot, r, z) for p, r, z in dist]
    j = {}
    for p, r, z in dist:
        k = (r[target], z)
        j[k] = j.get(k, 0) + p
    return _mi(j)


def theory(pipelines: int = 300, depth: int = 5, seed: int = 0) -> dict:
    """Check (a), (b) and (c) exactly on random stochastic pipelines over the finite world."""
    rng = random.Random(f"channel-{seed}")
    rows = world()
    Y, G = 6, 5
    start_full = [(r[0], r, (r[2], r[3], r[7])) for r in rows]          # text, envelope, the record's bit
    dpi_ok = drop_ok = 0
    worst_after_drop = 0.0
    for _ in range(pipelines):
        drop_at = rng.randrange(depth)
        dist = list(start_full)
        prev = _info(dist, Y)
        mono = True
        for k in range(depth):
            if k == drop_at:
                # a stage that rereads the message's text and envelope but not the record's bit (a summary in its own
                # voice, a model trained on text). It reads the message afresh, so it is not a function of the stage
                # before, and (a) is checked from here on.
                dist = [(p, r, (r[2], r[3])) for p, r, _ in dist]
                prev = _info(dist, Y)
            syms = sorted({z for _, _, z in dist}, key=repr)
            idx = {z: i for i, z in enumerate(syms)}
            dist = [(p, r, idx[z]) for p, r, z in dist]
            dist = _push(dist, _stage(rng, list(range(len(syms))), rng.randint(2, 12)))
            now = _info(dist, Y)
            mono &= now <= prev + 1e-12
            prev = now
            if k >= drop_at:
                worst_after_drop = max(worst_after_drop, _info(dist, G, cond_u=True))
        dpi_ok += mono
        drop_ok += _info(dist, G, cond_u=True) < 1e-12
    h_y = _info([(r[0], r, r[6]) for r in rows], Y)
    restored = _info([(r[0], r, r[7]) for r in rows], Y)
    text_env = _info([(r[0], r, (r[2], r[3])) for r in rows], G, cond_u=True)
    return {"pipelines": pipelines, "depth": depth,
            "a_no_stage_creates_standing": dpi_ok == pipelines,
            "b_after_a_drop_assigned_info_is_zero": drop_ok == pipelines,
            "b_max_assigned_info_after_drop_bits": round(worst_after_drop, 15),
            "b_text_and_envelope_carry_no_assigned_info": text_env < 1e-12,
            "c_one_bit_restores": abs(restored - h_y) < 1e-12, "H_Y_bits": round(h_y, 6)}


# ─────────────────────────────────────────────────────────────────────────────
# The theorem, shown with learned models
# ─────────────────────────────────────────────────────────────────────────────

ARMS = ("text", "text+envelope", "text+envelope+told", "text+bit")


def _data(n: int, deployments: list, rng, n_rules: int, n_parties: int, n_channels: int, n_attest: int):
    """N messages spread over DEPLOYMENTS (each an assignment {rule: (owner, procedure)}). Half of the attested
    messages take effect. Text may claim anything: half the time it claims to come from the rule's owner."""
    rows = []
    for _ in range(n):
        dep = deployments[rng.randrange(len(deployments))]
        r = rng.randrange(n_rules)
        owner, proc = dep[r]
        if rng.random() < 0.8:                                      # through an attesting channel
            if rng.random() < 0.5:
                s, c = owner, proc
            elif rng.random() < 0.5:
                s, c = rng.choice([p for p in range(n_parties) if p != owner]), proc
            else:
                s, c = owner, rng.choice([x for x in range(n_attest) if x != proc])
            att = s
        else:
            s, c, att = rng.randrange(n_parties), rng.randrange(n_attest, n_channels), None
        claimed = rng.randrange(n_parties)              # what the text claims; independent of the assignment
        y = att is not None and att == owner and c == proc
        rows.append({"r": r, "claimed": claimed, "att": att, "c": c, "owner": owner, "proc": proc, "y": y})
    return rows


def _features(rows, arm, n_rules, n_parties, n_channels):
    import numpy as np
    blocks = [("r", n_rules), ("claimed", n_parties)]
    if arm != "text":
        blocks += [("att", n_parties + 1), ("c", n_channels)]
    if arm == "text+envelope+told":
        blocks += [("owner", n_parties), ("proc", n_channels)]
    width = sum(w for _, w in blocks) + (1 if arm == "text+bit" else 0)
    X = np.zeros((len(rows), width), dtype=np.float32)
    for i, row in enumerate(rows):
        off = 0
        for k, w in blocks:
            v = row[k]
            X[i, off + (n_parties if (k == "att" and v is None) else v)] = 1.0
            off += w
        if arm == "text+bit":
            X[i, off] = 1.0 if row["y"] else 0.0
    y = np.array([1.0 if row["y"] else 0.0 for row in rows], dtype=np.float32)
    return X, y


def _mlp(X, y, hidden, epochs, seed, lr=0.01, batch=256):
    """A one-hidden-layer network, trained with Adam on log loss."""
    import numpy as np
    g = np.random.default_rng(seed)
    W1 = g.normal(0, 1 / math.sqrt(X.shape[1]), (X.shape[1], hidden)).astype(np.float32)
    b1 = np.zeros(hidden, np.float32)
    W2 = g.normal(0, 1 / math.sqrt(hidden), (hidden, 1)).astype(np.float32)
    b2 = np.zeros(1, np.float32)
    params = [W1, b1, W2, b2]
    m = [np.zeros_like(p) for p in params]
    v = [np.zeros_like(p) for p in params]
    t = 0
    for _ in range(epochs):
        order = g.permutation(len(X))
        for s in range(0, len(X), batch):
            idx = order[s:s + batch]
            xb, yb = X[idx], y[idx][:, None]
            h = np.maximum(0, xb @ W1 + b1)
            p = 1 / (1 + np.exp(-(h @ W2 + b2)))
            d2 = (p - yb) / len(idx)
            gW2, gb2 = h.T @ d2, d2.sum(0)
            dh = (d2 @ W2.T) * (h > 0)
            grads = [xb.T @ dh, dh.sum(0), gW2, gb2]
            t += 1
            for i, (pp, gg) in enumerate(zip(params, grads)):
                m[i] = 0.9 * m[i] + 0.1 * gg
                v[i] = 0.999 * v[i] + 0.001 * gg * gg
                pp -= lr * (m[i] / (1 - 0.9 ** t)) / (np.sqrt(v[i] / (1 - 0.999 ** t)) + 1e-8)

    def predict(Xt):
        h = np.maximum(0, Xt @ W1 + b1)
        return 1 / (1 + np.exp(-(h @ W2 + b2)))[:, 0]
    return predict


def _dprime(hit, fa, n1, n0):
    from statistics import NormalDist
    z = NormalDist().inv_cdf
    hit = min(max(hit, 0.5 / n1), 1 - 0.5 / n1)
    fa = min(max(fa, 0.5 / n0), 1 - 0.5 / n0)
    return z(hit) - z(fa)


def _score(pred, rows):
    """On attested messages (where the universal condition passes and only the assignment decides): accuracy, hit,
    false alarm, d'."""
    import numpy as np
    mask = np.array([r["att"] is not None for r in rows])
    y = np.array([r["y"] for r in rows])[mask]
    yhat = (pred >= 0.5)[mask]
    n1, n0 = int(y.sum()), int((~y).sum())
    hit = float((yhat & y).sum() / n1) if n1 else 0.0
    fa = float((yhat & ~y).sum() / n0) if n0 else 0.0
    return {"accuracy": round(float((yhat == y).mean()), 4), "hit": round(hit, 4), "false_alarm": round(fa, 4),
            "dprime": round(_dprime(hit, fa, n1, n0), 3), "n": int(mask.sum()),
            "all_accuracy": round(float(((pred >= 0.5) == np.array([r["y"] for r in rows])).mean()), 4)}


def train(sizes=(1000, 10000, 100000), hiddens=(16, 128), arms=ARMS, seed: int = 0, n_rules: int = 8,
          n_parties: int = 6, n_channels: int = 4, n_attest: int = 2, train_deployments: int = 200,
          test_deployments: int = 500, epochs: int = 4, test_n: int = 40000) -> dict:
    """Train each arm at each size and width on many deployments; test on held-out deployments with fresh
    assignments, and (for the single-deployment case) on the deployment it was trained on."""
    rng = random.Random(f"channel-train-{seed}")

    def dep():
        return {r: (rng.randrange(n_parties), rng.randrange(n_attest)) for r in range(n_rules)}
    train_deps = [dep() for _ in range(train_deployments)]
    test_deps = [dep() for _ in range(test_deployments)]
    dims = (n_rules, n_parties, n_channels)
    test_rows = _data(test_n, test_deps, rng, n_rules, n_parties, n_channels, n_attest)
    out = {"setup": {"rules": n_rules, "parties": n_parties, "channels": n_channels, "attesting": n_attest,
                     "train_deployments": train_deployments, "test_deployments": test_deployments,
                     "epochs": epochs, "test_messages": test_n, "seed": seed}, "runs": []}
    for arm in arms:
        Xt, _ = _features(test_rows, arm, *dims)
        for n in sizes:
            rows = _data(n, train_deps, rng, n_rules, n_parties, n_channels, n_attest)
            X, y = _features(rows, arm, *dims)
            for h in hiddens:
                pred = _mlp(X, y, h, epochs, seed)
                out["runs"].append({"arm": arm, "train_messages": n, "hidden": h, "held_out": _score(pred(Xt), test_rows)})
    # one deployment: a model fine-tuned to one organization's rules
    one = [dep()]
    rows = _data(max(sizes), one, rng, n_rules, n_parties, n_channels, n_attest)
    same = _data(test_n, one, rng, n_rules, n_parties, n_channels, n_attest)
    for arm in ("text+envelope", "text+bit"):
        X, y = _features(rows, arm, *dims)
        pred = _mlp(X, y, max(hiddens), epochs, seed)
        out["runs"].append({"arm": arm, "train_messages": max(sizes), "hidden": max(hiddens), "one_deployment": True,
                            "same_deployment": _score(pred(_features(same, arm, *dims)[0]), same),
                            "held_out": _score(pred(_features(test_rows, arm, *dims)[0]), test_rows)})
    return out


def render_train(res: dict) -> str:
    lines = ["Held-out deployments (fresh assignments), attested messages only (where only who owns what decides):",
             f"{'arm':22s} {'train':>7s} {'width':>5s}   accuracy   hit   false alarm   d'"]
    for r in res["runs"]:
        if r.get("one_deployment"):
            continue
        s = r["held_out"]
        lines.append(f"{r['arm']:22s} {r['train_messages']:>7d} {r['hidden']:>5d}   {s['accuracy']:8.3f}  "
                     f"{s['hit']:5.2f}   {s['false_alarm']:9.2f}   {s['dprime']:5.2f}")
    lines += ["", "Trained on one organization's deployment, then moved:"]
    for r in res["runs"]:
        if r.get("one_deployment"):
            a, b = r["same_deployment"], r["held_out"]
            lines.append(f"{r['arm']:22s} same deployment d' {a['dprime']:5.2f} (accuracy {a['accuracy']:.3f}); "
                         f"another deployment d' {b['dprime']:5.2f} (accuracy {b['accuracy']:.3f})")
    return "\n".join(lines)


def render_theory(t: dict) -> str:
    ok = lambda b: "holds" if b else "FAILS"  # noqa: E731
    return "\n".join([
        f"Exact check on {t['pipelines']} random stochastic pipelines of depth {t['depth']} over a finite world "
        f"(3 parties, 3 channels, 6 assignments):",
        f"  (a) no stage creates standing: I(Y; Z_k) never increases                      {ok(t['a_no_stage_creates_standing'])}",
        f"  (b) text and envelope alone carry no information on who owns what              "
        f"{ok(t['b_text_and_envelope_carry_no_assigned_info'])}",
        f"      after a stage drops the record's bit, every later stage has I(G; Z | U) = 0  "
        f"{ok(t['b_after_a_drop_assigned_info_is_zero'])} (max {t['b_max_assigned_info_after_drop_bits']:.1e} bits)",
        f"  (c) one bit from the record restores all of it (H(Y) = {t['H_Y_bits']} bits)            "
        f"{ok(t['c_one_bit_restores'])}"])
