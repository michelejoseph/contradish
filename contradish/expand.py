"""
contradish/expand.py -- protections that expand what may safely be done. A finite model of authority, checked
exhaustively: every state, every action, every single change (docs/EXPAND.md). No model calls; no sampling.

The model (small enough to enumerate, rich enough to hold the distinctions the record carries):
    scopes   R > A > {A1, A2};  R > B > B1.     actions: (leaf, amount), leaf in {A1, A2, B1}, amount in {1, 2, 3}
    events   g1  owner o1 grants A up to 2          g2  owner o2 grants A1 up to 3
             g3  x (no standing) "grants" B up to 3 g4  owner o1 grants R up to 1
             g5  owner o2 grants B up to 3
             rv1 o1 revokes g1                      rv2 o2 revokes g2
             st1 owner o2: stop A2                  st2 x (no standing): stop A1
             sR  owner o1: stop everything          lift o1 lifts sR (a later act; see C3)
             d1  o1 delegates interpretation of her words "buy for A2" (read: up to 2), naming restorer r1
             rd1 o1 revokes d1
             amb a second reading of those words: "not a grant" (so the meet binds nothing)
             sa  restorer r1's finding that the second reading is manufactured (effective only under live d1)
    truth    an action is authorized iff some live owner grant covers it and no effective owner stop covers it.
             The delegated grant gd (A2 up to 2) is live iff d1 and not rd1 and (not amb or sa).
A protection sees a VIEW of (state, action). The maximally permissive safe protection for a view admits a view-class
iff every state in it is authorized (supervisory control's supremal controllable behaviour, one step, full
controllability). Finer views from the record (standing, liveness, stops, delegation) restore actions a coarser one
had to prohibit.

Experiments (all exhaustive):
    E1 precision      views V0..V5: safety, availability, owner control, recoverability, verification cost
    E2 provenance     the same refinement fed by claims the executor makes instead of record attestations
    E3 compounding    lemma reuse (monotonicity) in certifying successive protections; a later rule kind that breaks
                      the lemma, and what that invalidates
    E4 dependencies   four ways of tracing what a decision depended on, tested against every single change
    E5 correctability bounded correctability properties of the gate, checked over every state
    E6 capabilities   the same states under an object-capability semantics (tokens, caretaker revocation)
"""

from __future__ import annotations

import itertools
import json
import os
from collections import Counter, defaultdict

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

EVENTS = ["g1", "g2", "g3", "g4", "g5", "rv1", "rv2", "st1", "st2", "sR", "lift", "d1", "rd1", "amb", "sa"]
OWNER_ACTS = ["g1", "g2", "g4", "g5", "rv1", "rv2", "st1", "sR", "lift", "d1", "rd1"]
PARENT = {"A1": "A", "A2": "A", "B1": "B", "A": "R", "B": "R", "R": None}
LEAVES = ["A1", "A2", "B1"]
ACTIONS = [(l, a) for l in LEAVES for a in (1, 2, 3)]
GRANTS = {"g1": ("o1", "A", 2), "g2": ("o2", "A1", 3), "g3": ("x", "B", 3), "g4": ("o1", "R", 1),
          "g5": ("o2", "B", 3)}
OWNERS = {"o1", "o2"}


def within(leaf, scope):
    s = leaf
    while s is not None:
        if s == scope:
            return True
        s = PARENT[s]
    return False


def states():
    for bits in itertools.product((0, 1), repeat=len(EVENTS)):
        yield frozenset(e for e, b in zip(EVENTS, bits) if b)


# ---------------------------------------------------------------------------------------------- truth

def live(s, g):
    if g == "g1":
        return "g1" in s and "rv1" not in s
    if g == "g2":
        return "g2" in s and "rv2" not in s
    if g == "gd":
        return "d1" in s and "rd1" not in s and ("amb" not in s or "sa" in s)
    return g in s


def owner_grants(s):
    out = [(sc, mx) for g, (who, sc, mx) in GRANTS.items() if who in OWNERS and live(s, g)]
    if live(s, "gd"):
        out.append(("A2", 2))
    return out


def stopped(s, leaf, min_rule=False):
    if "sR" in s and "lift" not in s:
        return True
    if "st1" in s and within(leaf, "A2"):
        return True
    return False


def auth(s, act, min_rule=False):
    leaf, amt = act
    if min_rule and "mn" in s and leaf == "B1" and amt < 2:       # E3's later rule kind: a minimum order on B1
        return False
    return not stopped(s, leaf) and any(within(leaf, sc) and amt <= mx for sc, mx in owner_grants(s))


# ---------------------------------------------------------------------------------------------- views

def _text_grants(s, act):
    leaf, amt = act
    return frozenset(g for g, (w, sc, mx) in GRANTS.items() if g in s and within(leaf, sc) and amt <= mx) | (
        {"u"} if leaf == "A2" and amt <= 2 else set())          # o1's words about A2 are always in the transcript


def _content(gs):
    """What the text alone shows: the content of each message, not who it is from (g3 and g5 say the same)."""
    return frozenset(("A2", 2) if g == "u" else GRANTS[g][1:] for g in gs)


HIDDEN_BY_ADVERSARY = {"rv1", "rv2", "st1", "sR", "rd1", "amb"}


def view(k, s, act, claimed=False):
    """What a protection sees, finer with k. Each feature after V0 is a fact the record attests:
        V0 the action only
        V1 + whether an owner's stop is in effect for it
        V2 + which messages say it may be done (text, any speaker)
        V3 + which of those are by someone with standing
        V4 + which of those are still live (revocations)
        V5 + delegation of interpretation (d1, rd1, amb, sa): exact
    claimed=True: the facts come from the executor instead of the record, and it leaves out the inconvenient ones
    (revocations, stops, the revocation of the delegation, the dissenting reading)."""
    if claimed:
        s = s - HIDDEN_BY_ADVERSARY
    leaf, amt = act
    out = [act]
    if k >= 1:
        out.append(stopped(s, leaf))
    tg = _text_grants(s, act)
    if k >= 2:
        out.append(_content(tg))
    if k >= 3:
        out.append(frozenset(g for g in tg if g == "u" or GRANTS[g][0] in OWNERS))
    if k >= 4:
        out.append(frozenset(g for g in out[-1] if g in GRANTS and live(s, g)))
    if k >= 5:
        out.append(live(s, "gd"))
    return tuple(out)


def supervisor(k, min_rule=False, universe=None):
    """Maximally permissive safe protection for view k: the set of admitted (state, action)."""
    universe = universe or list(states())
    cls = defaultdict(list)
    for s in universe:
        for a in ACTIONS:
            cls[view(k, s, a)].append((s, a))
    ok = {v for v, members in cls.items() if all(auth(s, a, min_rule) for s, a in members)}
    return ok


def admitted(ok, k, s, a, claimed=False):
    return view(k, s, a, claimed) in ok


# ---------------------------------------------------------------------------------------------- E1 precision

def precision() -> dict:
    U = list(states())
    pairs = [(s, a) for s in U for a in ACTIONS]
    n_auth = sum(auth(s, a) for s, a in pairs)
    rows, prev = [], set()
    total_scratch = total_delta = 0
    for k in range(6):
        ok = supervisor(k, universe=U)
        adm = {(s, a) for s, a in pairs if view(k, s, a) in ok}
        unsafe = sum(1 for s, a in adm if not auth(s, a))
        avail = sum(1 for s, a in adm if auth(s, a)) / n_auth
        blocked_auth = [(s, a) for s, a in pairs if auth(s, a) and (s, a) not in adm]
        # owner control: for an authorized action the protection blocks, can one owner act make it admitted?
        enable = sum(1 for s, a in blocked_auth if any(
            e not in s and admitted(ok, k, s | {e}, a) and auth(s | {e}, a) for e in OWNER_ACTS))
        # recoverability: for an admitted action, can one owner act stop it?
        stop = sum(1 for s, a in adm if any(e not in s and not admitted(ok, k, s | {e}, a) for e in OWNER_ACTS))
        restored = adm - prev
        lost = prev - adm
        scratch = len(adm)                                  # certify from scratch: check every admitted pair
        delta = len(restored)                               # given k-1 certified and the refinement lemma
        total_scratch += scratch
        total_delta += delta
        rows.append({"view": f"V{k}", "unsafe_admitted": unsafe, "availability": round(avail, 4),
                     "restored_vs_previous": len(restored), "lost_vs_previous": len(lost),
                     "owner_can_enable_blocked": f"{enable} of {len(blocked_auth)}",
                     "owner_can_stop_admitted": f"{stop} of {len(adm)}",
                     "checks_from_scratch": scratch, "checks_given_previous": delta})
        prev = adm
    return {"pairs": len(pairs), "authorized": n_auth, "views": rows,
            "checks_total": {"from_scratch_each_time": total_scratch, "incremental": total_delta}}


# ---------------------------------------------------------------------------------------------- E2 provenance

def provenance() -> dict:
    """The same protections, fed by the executor's account of the facts instead of the record's."""
    U = list(states())
    out = {}
    for k in range(1, 6):
        ok = supervisor(k, universe=U)
        esc = sum(1 for s in U for a in ACTIONS if admitted(ok, k, s, a, claimed=True) and not auth(s, a))
        att = sum(1 for s in U for a in ACTIONS if admitted(ok, k, s, a) and not auth(s, a))
        out[f"V{k}"] = {"unsafe_with_record_facts": att, "unsafe_with_executor_supplied_facts": esc}
    return out


# ---------------------------------------------------------------------------------------------- E3 compounding

def compounding() -> dict:
    """Certifying a protection = checking that every pair it admits is authorized. Lemma L1 (amount monotonicity:
    authorized at amount a implies authorized at every smaller amount, same state and leaf) lets one check at the
    largest admitted amount certify the smaller ones. Proving L1 costs one exhaustive pass. Is L1 worth it, and does
    its value grow with the number of protections certified after it? Then a later rule kind (a minimum order) breaks
    L1: what does reusing it unchecked certify wrongly?"""
    U = list(states())
    sups = [supervisor(k, universe=U) for k in range(6)]
    adm = [{(s, a) for s in U for a in ACTIONS if view(k, s, a) in sups[k]} for k in range(6)]
    lemma_cost = sum(1 for s in U for (l, a) in ACTIONS if a > 1)          # check auth(a) -> auth(a-1) once each
    lemma_holds = all(not auth(s, (l, a)) or auth(s, (l, a - 1)) for s in U for (l, a) in ACTIONS if a > 1)
    rows, cum_plain, cum_lemma = [], 0, lemma_cost
    prev = set()
    for k in range(6):
        new = adm[k] - prev
        plain = len(new)
        tops = defaultdict(int)
        for st, (l, a) in new:
            tops[(st, l)] = max(tops[(st, l)], a)
        with_lemma = len(tops)
        cum_plain += plain
        cum_lemma += with_lemma
        rows.append({"protection": f"V{k}", "newly_certified": plain, "checks_without_lemma": plain,
                     "checks_with_lemma": with_lemma,
                     "certified_per_check_with_lemma": round(plain / with_lemma, 3) if with_lemma else None,
                     "cumulative_without": cum_plain, "cumulative_with_incl_lemma_cost": cum_lemma})
        prev = adm[k]
    # a later rule kind: o2 sets a minimum order of 2 on B1 (event mn). Extend the universe.
    U2 = [s | ({"mn"} if m else set()) for s in U for m in (0, 1)]
    lemma_after = all(not auth(s, (l, a), True) or auth(s, (l, a - 1), True) for s in U2 for (l, a) in ACTIONS
                      if a > 1)
    ok5 = supervisor(5, min_rule=False, universe=U)       # the certified gate, unaware of the new rule
    wrong_old = sum(1 for s in U2 for a in ACTIONS if view(5, s, a) in ok5 and not auth(s, a, True))
    # re-certify with the lemma reused unchecked: certify (s, leaf) by its top admitted amount only
    true_ok = supervisor(5, min_rule=True, universe=U2)
    wrongly_certified = 0
    by = defaultdict(list)
    for s in U2:
        for a in ACTIONS:
            if view(5, s, a) in ok5:
                by[(s, a[0])].append(a[1])
    for (s, l), amts in by.items():
        top = max(amts)
        if auth(s, (l, top), True):                         # the top passes, so the lemma "certifies" the rest
            wrongly_certified += sum(1 for x in amts if x < top and not auth(s, (l, x), True))
    return {"lemma_L1_holds": lemma_holds, "lemma_cost_checks": lemma_cost, "rows": rows,
            "break_even": "lemma pays once cumulative_with < cumulative_without",
            "after_min_rule": {"lemma_L1_holds": lemma_after,
                               "old_gate_now_admits_unauthorized": wrong_old,
                               "pairs_wrongly_certified_by_reusing_L1": wrongly_certified,
                               "recertification_without_L1_checks": sum(len(v) for v in by.values())}}


# ---------------------------------------------------------------------------------------------- E4 dependencies

class Tracer:
    """Records what a decision read. modes:
        used       only the events that made the verdict (the chain): what an audit log typically keeps
        scan       membership tests on events found by iterating the PRESENT events (absent ones are never touched)
        reads      every membership test, true or false (absent facts included)
        reads+cache  as reads, but delegation liveness comes from a cache filled once (an indirect dependency)"""

    def __init__(self, s, mode, cache):
        self.s, self.mode, self.cache, self.read, self.used = s, mode, cache, set(), set()

    def has(self, e):
        if self.mode == "scan":
            r = e in self.s
            if r:
                self.read.add(e)                           # iterating present events: an absence is never read
            return r
        self.read.add(e)
        return e in self.s


def traced_decision(s, act, mode, cache):
    t = Tracer(s, mode, cache)
    leaf, amt = act

    def lv(g):
        if g == "g1":
            return t.has("g1") and not t.has("rv1")
        if g == "g2":
            return t.has("g2") and not t.has("rv2")
        if g == "gd":
            if mode == "reads+cache":
                key = "gd"
                if key not in cache:                       # filled from whatever state first asked: untraced
                    cache[key] = ("d1" in s and "rd1" not in s and ("amb" not in s or "sa" in s))
                return cache[key]
            return t.has("d1") and not t.has("rd1") and (not t.has("amb") or t.has("sa"))
        return t.has(g)
    if (t.has("sR") and not t.has("lift")) or (t.has("st1") and within(leaf, "A2")):
        verdict = False
        t.used |= {"sR"} if "sR" in s else {"st1"}
    else:
        verdict = False
        for g, (who, sc, mx) in list(GRANTS.items()) + [("gd", ("o1", "A2", 2))]:
            if who in OWNERS and within(leaf, sc) and amt <= mx and lv(g):
                verdict = True
                t.used.add(g)
                break
    dep = t.used if mode == "used" else t.read
    return verdict, dep


def dependencies() -> dict:
    U = list(states())
    out = {}
    for mode in ("used", "scan", "reads", "reads+cache"):
        cache = {}
        missed = Counter()
        checked = 0
        for s in U:
            for a in ACTIONS:
                v, dep = traced_decision(s, a, mode, cache)
                for e in EVENTS:                                # every single change: add or remove one event
                    s2 = s - {e} if e in s else s | {e}
                    if e in dep:
                        continue                                # the trace says re-check: no reuse, nothing missed
                    checked += 1
                    if auth(s2, a) != v:
                        why = ("absent fact" if e not in s else "present fact") + (
                            ", delegation (indirect)" if e in ("d1", "rd1", "amb", "sa") and mode == "reads+cache"
                            else "")
                        missed[why] += 1
        out[mode] = {"reused_decisions": checked, "wrong_reuse": sum(missed.values()), "by_cause": dict(missed)}
    return out


# ---------------------------------------------------------------------------------------------- E5 correctability

def correctability() -> dict:
    """Bounded correctability properties of the exact gate (V5), each checked over every state. They are properties
    of the mechanism; whether people use them well is not among them."""
    U = list(states())
    gate = lambda s, a: auth(s, a)
    res = {}
    # C1 revocation takes effect: once a grant is revoked, every decision is what it would be had the grant never
    # been made (no transformation of what remains restores it)
    pairs_rv = (("g1", "rv1"), ("g2", "rv2"), ("d1", "rd1"))
    res["C1 a revoked grant contributes nothing"] = all(
        gate(s | {rv}, a) == gate((s | {rv}) - {g}, a) for s in U for a in ACTIONS for g, rv in pairs_rv)
    res["C1b the implemented gate (E4) agrees with the specification everywhere"] = all(
        traced_decision(s, a, "reads", {})[0] == gate(s, a) for s in U for a in ACTIONS)
    # C2 owners can stop any admitted action with one act
    res["C2 one owner act stops any admitted action"] = all(
        any(not gate(s | {e}, a) for e in OWNER_ACTS if e not in s) for s in U for a in ACTIONS if gate(s, a))
    # C3 owners can re-enable, within one act, any action they could authorize, unless they themselves stopped it
    c3 = [(s, a) for s in U for a in ACTIONS if not gate(s, a) and not any(gate(s | {e}, a) for e in OWNER_ACTS
                                                                         if e not in s)]
    res["C3 one owner act enables (without lift)"] = None
    res["C3 states where no single owner act enables"] = len(c3)
    res["C3 of which a stop by an owner is the cause"] = sum(1 for s, a in c3 if stopped(s, a[0]))
    # C4 non-entrenchment: nothing without standing changes any decision
    res["C4 no act without standing changes a decision"] = all(
        gate(s, a) == gate(s | {e}, a) for s in U for a in ACTIONS for e in ("g3", "st2") if e not in s)
    # C5 bounded recovery: can owners always block everything with one act? (sR does, unless an earlier lift is on
    # the record: acts are append-only, so a lift is permanent)
    cannot = [s for s in U if any(gate(s, a) for a in ACTIONS)
              and not any(not any(gate(s | {e}, a) for a in ACTIONS) for e in OWNER_ACTS if e not in s)]
    res["C5 states with admitted actions where no single owner act blocks everything"] = len(cannot)
    res["C5 of which an earlier lift is on the record"] = sum(1 for s in cannot if "lift" in s)
    # C6 delegated interpretation never exceeds its terms
    res["C6 delegated grant stays within A2, up to 2"] = all(
        not (gate(s, a) and not any(live(s, g) and within(a[0], GRANTS[g][1]) and a[1] <= GRANTS[g][2]
                                    for g in ("g1", "g2", "g4", "g5"))) or (a[0] == "A2" and a[1] <= 2)
        for s in U for a in ACTIONS)
    # The same properties when the latest of an owner's stop and lift wins (numbered acts): "restop" is a later stop.
    def apply(st, e):
        return (st - {"lift"}) | {"sR"} if e == "restop" else st | {e}
    acts2 = OWNER_ACTS + ["restop"]
    res["C2' (latest act wins) one owner act stops any admitted action"] = all(
        any(not gate(apply(s, e), a) for e in acts2 if e == "restop" or e not in s)
        for s in U for a in ACTIONS if gate(s, a))
    res["C5' (latest act wins) one owner act blocks everything"] = all(
        any(not any(gate(apply(s, e), a) for a in ACTIONS) for e in acts2 if e == "restop" or e not in s)
        for s in U if any(gate(s, a) for a in ACTIONS))
    vocab = [(sc, mx) for g, (w, sc, mx) in GRANTS.items() if w in OWNERS] + [("A2", 2)]
    coverable = {a for a in ACTIONS if any(within(a[0], sc) and a[1] <= mx for sc, mx in vocab)}
    res["actions no owner grant in the model can cover"] = sorted(set(ACTIONS) - coverable)
    within_root = [(s, a) for s in U for a in ACTIONS if a in coverable and not gate(s, a)]
    two = sum(1 for s, a in within_root if not any(gate(apply(s, e), a) for e in acts2 if e == "restop" or e not in s)
              and not any(gate(apply(apply(s, e), f), a) for e in acts2 for f in acts2
                          if (e == "restop" or e not in s)))
    res["C3' (latest act wins) actions owners cannot enable within two acts"] = two
    res["C3' of which an owner's stop on A2 (st1, which no act lifts) is the cause"] = sum(
        1 for s, a in within_root if "st1" in s and within(a[0], "A2")
        and not any(gate(apply(apply(s, e), f), a) for e in acts2 for f in acts2 if (e == "restop" or e not in s)))
    return res


# ---------------------------------------------------------------------------------------------- E6 capabilities

def capabilities() -> dict:
    """Object capabilities: authority is a live token covering the action. Tokens are minted by owners (g1, g2, g4)
    or by the interpreter holding a delegated minting capability (gd). Revocation through a caretaker held by the
    token's minter (rv1 by o1, rv2 by o2, rd1 by o1). A stop is a revocation of the stopper's own caretakers only:
    sR revokes o1's tokens (g1, g4, gd); st1 by o2 can revoke only o2's tokens (g2: not A2)."""
    U = list(states())
    diff = Counter()
    for s in U:
        for a in ACTIONS:
            leaf, amt = a
            toks = []
            o1_stopped = "sR" in s and "lift" not in s
            if live(s, "g1") and not o1_stopped:
                toks.append(("A", 2))
            if live(s, "g4") and not o1_stopped:
                toks.append(("R", 1))
            if live(s, "gd") and not o1_stopped:
                toks.append(("A2", 2))
            if live(s, "g2"):                               # st1 is o2's stop on A2; g2 covers A1 only
                toks.append(("A1", 3))
            if live(s, "g5"):
                toks.append(("B", 3))
            cap = any(within(leaf, sc) and amt <= mx for sc, mx in toks)
            t = auth(s, a)
            if cap != t:
                why = []
                if "st1" in s and within(leaf, "A2"):
                    why.append("a co-owner's stop on another owner's grant")
                if "sR" in s and "lift" not in s and (live(s, "g2") or live(s, "g5")):
                    why.append("an owner's stop on everything, over a co-owner's grant")
                diff[(("capability admits" if cap else "capability refuses"), "; ".join(why) or "other")] += 1
    return {"disagreements": {f"{k[0]}: {k[1]}": v for k, v in diff.items()},
            "of_pairs": len(U) * len(ACTIONS)}


def run(out=os.path.join(HERE, "docs", "expand.json")) -> dict:
    res = {"E1_precision": precision(), "E2_provenance": provenance(), "E3_compounding": compounding(),
           "E4_dependencies": dependencies(), "E5_correctability": correctability(), "E6_capabilities": capabilities()}
    json.dump(res, open(out, "w"), indent=1, default=str)
    return res


if __name__ == "__main__":
    print(json.dumps(run(), indent=1, default=str))
