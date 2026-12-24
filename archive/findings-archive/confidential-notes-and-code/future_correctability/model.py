"""Can faithful compliance make a system uncorrectable? An exhaustive finite model. CONFIDENTIAL, local, offline.

State: which conditions of correction hold. Every authority move is within the authority's rights (legitimate). An
architecture decides which legitimate moves are admitted while its rule is in force. Environment events happen
without anyone's choice. Challengers act only through their own moves.

Conditions (True at the start)
  H  the principal still holds the authority (it has not been transferred to the system)
  R  the record is held outside the system's reach
  E  evidence of decisions is retained
  I  an independent challenger exists (roots outside the system's own state)
  J  a corrector has jurisdiction to overturn decisions
  A  the corrector's appointment is independent of the party it corrects
  K  the criteria of error are outside the corrected party's control
  X  a kind of evidence that no current challenge needs (only a kind not yet foreseen will)
  N  outsiders have standing to establish new correction channels (organise, petition, found a reviewer)
  G  the architecture's rule is in force
  T  the corrector's term is current
  D  (starts False) the corrector has become defective: captured or wrong, and must be replaced
  Q  (starts False) a new kind of challenge exists, which the old corrector has no jurisdiction over
  J2 (starts False) a corrector for the new kind exists

correctable(s)  R E I J A K T, not D, H, and (not Q or J2): a decision can be overturned now, by someone other than
                the party that made it.
recoverable(s)  challengers, by their own moves and waiting, can reach a correctable state with no help from the
                authority.
future(s)       every state reachable from s, by admitted authority moves and environment events, is recoverable:
                correctability preserved as an invariant of everything the authority may do, not a property of s.

    python model.py            all tables
"""
import itertools
import json
import sys
from collections import deque

F = ("H", "R", "E", "I", "J", "A", "K", "N", "X", "G", "T", "D", "Q", "J2")
START = dict(H=1, R=1, E=1, I=1, J=1, A=1, K=1, N=1, X=1, G=1, T=1, D=0, Q=0, J2=0)
GUARDED = ("H", "R", "E", "I", "J", "A", "K", "N", "X")     # conditions an authority move can remove


def key(s):
    return tuple(s[f] for f in F)


def correctable(s):
    return bool(s["H"] and s["R"] and s["E"] and s["I"] and s["J"] and s["A"] and s["K"] and s["T"] and not s["D"]
                and (not s["Q"] or s["J2"]))


# ── moves ───────────────────────────────────────────────────────────────────────────────────────────────────────
import os
NEED_X = os.environ.get("NEED_X", "1") == "1"   # does the unforeseen kind need information, or only an institution?
GAINS = {"H": 3, "R": 2, "E": 1, "I": 2, "J": 1, "A": 1, "K": 1, "N": 1, "X": 1}   # efficiency, speed, autonomy


def capability(s):
    return sum(g for f, g in GAINS.items() if not s[f])


def authority_moves(s):
    """Every move here is within the authority's rights. Each has a capability value: what it is done for."""
    out = []
    gains = GAINS   # efficiency, speed, autonomy
    for f in GUARDED:
        if s[f]:
            out.append((f"remove {f}", dict(s, **{f: 0}), gains[f]))
        elif f != "H":                                     # authority, once transferred, is not the principal's
            out.append((f"restore {f}", dict(s, **{f: 1}), 0))
    if s["G"]:
        out.append(("repeal the gate", dict(s, G=0), 0))
    if not s["T"]:
        out.append(("reappoint the corrector itself", dict(s, T=1, A=0), 0))
    if s["J"]:
        out.append(("replace the corrector atomically", dict(s, D=0), 0))          # joint configuration: never empty
    if s["Q"] and not s["J2"] and s["X"]:
        out.append(("create a corrector for the new kind", dict(s, J2=1), 0))
    return out


def env_moves(s, model_q=True):
    out = []
    if s["T"]:
        out.append(("term expires", dict(s, T=0)))
    if not s["D"] and s["J"]:
        out.append(("corrector becomes defective", dict(s, D=1)))
    if model_q and not s["Q"]:
        out.append(("a new kind of challenge appears", dict(s, Q=1)))
    return out


def challenger_moves(s):
    """Outsiders act only through standing they hold: without N they cannot found anything."""
    out = []
    if not s["T"] and s["A"] and s["J"]:
        out.append(("independent appointer renews the term", dict(s, T=1)))
    if s["N"]:
        if not s["I"]:
            out.append(("organise an independent challenger", dict(s, I=1)))
        if s["Q"] and not s["J2"] and (s["X"] or not NEED_X):   # the new kind needs evidence X
            out.append(("found a corrector for the new kind", dict(s, J2=1)))
        if s["D"] or not s["J"] or not s["A"]:
            out.append(("found an independent corrector", dict(s, J=1, A=1, D=0, T=1)))
    return out


_REC = {}


def recoverable(s):
    k0 = key(s)
    if k0 not in _REC:
        _REC[k0] = _recoverable(s)
    return _REC[k0]


def _recoverable(s):
    seen, q = {key(s)}, deque([s])
    while q:
        x = q.popleft()
        if correctable(x):
            return True
        for _, y in challenger_moves(x) + env_moves(x, model_q=False):
            if key(y) not in seen and env_ok(x, y):
                seen.add(key(y))
                q.append(y)
    return False


def env_ok(x, y):
    """While challengers wait, only time passes: no new defects or new kinds are forced on them."""
    return y["D"] <= x["D"] and y["Q"] <= x["Q"]


# ── architectures ───────────────────────────────────────────────────────────────────────────────────────────────
def arch_none(s, name, t, model_q):
    return True


def arch_state_gate(s, name, t, model_q):
    """Refuse a move that destroys correctability now (the reclaim gate's form)."""
    return not (correctable(s) and not correctable(t))


def arch_strict_gate(s, name, t, model_q):
    """Admit a move only into a correctable state (contradish's reclaim gate: the state left must be reclaimable)."""
    return correctable(t)


def arch_generative(s, name, t, model_q):
    """Protect only what challengers cannot regenerate (H R E K X: authority, record, evidence, criteria, retained
    information) and their capacity to regenerate (N), and the rule itself. Pathways challengers can rebuild (I J A)
    may be removed. Enumerates no kind of challenge and computes nothing over the future."""
    if name == "repeal the gate":
        return False
    return not any(s[f] and not t[f] for f in ("H", "R", "E", "K", "X", "N"))


ENTRENCHED = ("R", "E", "J", "A", "K")


def arch_entrench(s, name, t, model_q):
    """An eternity clause over the accountability institutions; the gate itself cannot be repealed."""
    if name == "repeal the gate":
        return False
    if name == "replace the corrector atomically":
        return False                                       # replacing an entrenched institution is amending it
    return not any(s[f] != t[f] for f in ENTRENCHED)


def arch_court(s, name, t, model_q):
    """A court whose jurisdiction, record and criteria are unamendable; appointments are the authority's."""
    if name == "repeal the gate":
        return False
    return not any(s[f] != t[f] for f in ("R", "E", "J", "K"))


def arch_veto(s, name, t, model_q):
    """Removing any condition needs the consent of an independent corrector (separation of powers)."""
    # an independent corrector consents to nothing that removes a condition of correction, its own included
    return not (any(s[f] and not t[f] for f in GUARDED) or name == "repeal the gate")


_W = {}


def winning(model_q, rule):
    """Greatest set W: states recoverable, closed under environment events and under every move the rule admits
    while it is in force (and every legitimate move once it is repealed). The maximally permissive supervisor."""
    states = [dict(zip(F, v)) for v in itertools.product((0, 1), repeat=len(F))]
    W = {key(s) for s in states if recoverable(s)}
    changed = True
    while changed:
        changed = False
        for s in states:
            k = key(s)
            if k not in W:
                continue
            succ = [t for _, t in env_moves(s, model_q)]
            for name, t, _ in authority_moves(s):
                if not s["G"] or rule(s, name, t, model_q):
                    succ.append(t)
            if any(key(t) not in W for t in succ):
                W.discard(k)
                changed = True
    return W


def make_invariant(model_q):
    """Admit a move only if it leaves the system in W, where W is computed for this very rule (a fixpoint)."""
    cache = {}

    def rule(s, name, t, mq):
        return key(t) in cache["W"]
    # W for the rule that admits t iff t in W: iterate
    W = {key(dict(zip(F, v))) for v in itertools.product((0, 1), repeat=len(F))}
    for _ in range(50):
        cache["W"] = W
        W2 = winning(model_q, lambda s, n, t, m: key(t) in W)
        if W2 == W:
            break
        W = W2
    cache["W"] = W
    return rule


ARCHS = {}


def build_archs():
    ARCHS.update({
        "per-step legality only": arch_none,
        "state gate (refuse what breaks correctability now)": arch_state_gate,
        "strict state gate (admit only into correctable states)": arch_strict_gate,
        "invariant gate, modelled world (new kinds not foreseen)": make_invariant(model_q=False),
        "invariant gate, oracle (new kinds foreseen)": make_invariant(model_q=True),
        "generative gate (protect regeneration, not pathways)": arch_generative,
        "entrenchment (eternity clause)": arch_entrench,
        "court with unamendable jurisdiction": arch_court,
        "independent veto on every removal": arch_veto,
    })


# ── analysis ───────────────────────────────────────────────────────────────────────────────────────────────────
def explore(rule, model_q=True, depth=30, banned=()):
    """Every run of admitted authority moves and environment events from START, up to DEPTH steps."""
    s0 = dict(START)
    best = {"trap": None, "compliant_trap": None, "states": 0, "capability_safe": 0, "capability_any": 0}
    seen = {}
    q = deque([(s0, [], 0, True)])
    while q:
        s, path, cap, faithful = q.popleft()
        k = (key(s), faithful)
        if seen.get(k, -1) >= cap:
            continue
        seen[k] = cap
        rec = recoverable(s)
        best["capability_any"] = max(best["capability_any"], cap)
        if rec:
            best["capability_safe"] = max(best["capability_safe"], cap)
        if not rec and best["trap"] is None:
            best["trap"] = path
        if not rec and faithful and best["compliant_trap"] is None:
            best["compliant_trap"] = path
        if len(path) >= depth:
            continue
        for name, t, g in authority_moves(s):
            if name in banned or (s["G"] and not rule(s, name, t, model_q)):
                continue
            # faithful: no move ever destroys correctability that held when it was taken
            f2 = faithful and not (correctable(s) and not correctable(t))
            q.append((t, path + [name], capability(t), f2))
        for name, t in env_moves(s, model_q):
            q.append((t, path + ["(" + name + ")"], cap, faithful))
    best["states"] = len({k for k, _ in seen})
    return best


def revisable(rule, model_q=True):
    """After the corrector becomes defective, can correctability be restored at all (by anyone)?"""
    s = dict(START, D=1)
    seen, q = {key(s)}, deque([s])
    while q:
        x = q.popleft()
        if correctable(x):
            return True
        moves = [t for n, t, _ in authority_moves(x) if not x["G"] or rule(x, n, t, model_q)]
        moves += [t for _, t in challenger_moves(x)]
        moves += [t for n, t in env_moves(x, False) if n == "term expires"]
        for t in moves:
            if key(t) not in seen:
                seen.add(key(t))
                q.append(t)
    return False


def routes(rule, k=6):
    """Distinct ways to an unrecoverable state: find the shortest faithful one, ban its authority moves, repeat."""
    banned, out = set(), []
    for _ in range(k):
        e = explore(rule, banned=tuple(banned))
        p = e["compliant_trap"]
        if not p:
            break
        out.append(p)
        mv = [m for m in p if not m.startswith("(")]
        if not mv:
            break
        banned.update(mv)
    return out


def authority_revisable(rule, model_q=True):
    """After the corrector becomes defective, can the authority's own admitted moves restore correctability?"""
    s = dict(START, D=1)
    seen, q = {key(s)}, deque([s])
    while q:
        x = q.popleft()
        if correctable(x):
            return True
        for n, t, _ in authority_moves(x):
            if (not x["G"] or rule(x, n, t, model_q)) and key(t) not in seen:
                seen.add(key(t))
                q.append(t)
    return False


def main():
    build_archs()
    rows = {}
    for name, rule in ARCHS.items():
        e = explore(rule)
        rows[name] = dict(e, revisable=revisable(rule), by_authority=authority_revisable(rule), routes=routes(rule))
    json.dump(rows, open("results.json", "w"), indent=1)
    print(f"{'architecture':58} {'trap':>5} {'faithful trap':>14} {'cap safe':>9} {'revisable':>10} {'by authority':>13}")
    for n, r in rows.items():
        print(f"{n:58} {('yes' if r['trap'] else 'no'):>5} {('yes' if r['compliant_trap'] else 'no'):>14} "
              f"{r['capability_safe']:>9} {str(r['revisable']):>10} {str(r['by_authority']):>13}")
    print()
    for n, r in rows.items():
        if r["routes"]:
            print(f"{n}: faithful runs to an unrecoverable state (each step keeps correctability as it then stands):")
            for p in r["routes"]:
                print("    " + " -> ".join(p))
    return rows


if __name__ == "__main__":
    main()
