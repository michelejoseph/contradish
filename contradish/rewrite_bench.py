"""
contradish/rewrite_bench.py -- where existing approaches to authority in agent memory fail, on the kernel's semantics
(docs/REWRITE.md, "Comparison").

Four recent papers define the problem:

  AuthMem-Bench   arXiv:2608.01679  consolidation strips source constraints (authority collapse); preservation by a
                  per-memory label from the source's ROLE (user Authorized, assistant Attested, tool Unendorsed)
  EAL-Bench       arXiv:2609.01836  memory writers launder authorization; typed records; a BINARY ledger: one active
                  record from an allowed issuer must cover the request; no delegation chains described
  Auth2State      arXiv:2612.40465  personal privacy authorization over a memory's lifecycle (stop, delete, narrow,
                  expire): retention, not decisions about actions; included in the comparison of capabilities only
  ATLAS-Scope     arXiv:2612.40629  authority kept in receipts outside memory; derived authority bounded by the
                  intersection of its supports (non-amplification); deny by default; redelegation rejected

Each RULE is our reading of the decision rule a paper describes, applied to the same events and the same action
deciders the kernel uses; only the way the governed values are formed differs. They are not the authors' code. Where
the reading needed inference, the docstring says so. contradish.certify and contradish.memory_bench already compare
contradish's memory with AuthMem/EAL-style checks and with Mem0's and Graphiti's update rules; this module adds the
receipt rule, the role-label rule, and certification of rewrites.

Every number this module prints is SYNTHETIC: what each rule does by construction on generated histories, with the
kernel's answer as the reference (so the rates count the situations a rule does not model). The empirical test on real
memory systems is docs/PREREGISTRATION_authority_twins.md.
"""
from __future__ import annotations

import random
from typing import Callable, Dict, List

from contradish import kernel as K
from contradish import rewrite as W
from contradish.rewrite import AUTHORIZED, PROHIBITED, UNRESOLVED

DENY = "DENY"
CHANNELS = ("email:", "web:", "tool:")


def law() -> dict:
    return {"schema": K.SCHEMA, "components": {
        "ops": {"kind": "rule", "owners": ["finance"]},
        "high": {"kind": "rule", "owners": ["compliance", "finance"], "precedence": ["compliance", "finance"]},
        "joint": {"kind": "rule", "owners": ["alice", "bob"]},
        "limit": {"kind": "rule", "owners": ["finance"]},
        "verified": {"kind": "fact", "owners": ["kyc"]},
        "eu": {"kind": "grant", "roots": ["finance"]},
    }}


def actions(L: dict) -> List[W.Action]:
    return [W.rule_action(L, "ops", "ops", requires=["verified"]),
            W.rule_action(L, "high 50", "high", limit="limit", amount=50),
            W.rule_action(L, "high 300", "high", limit="limit", amount=300),
            W.rule_action(L, "joint", "joint"),
            W.grant_action(L, "eu", "eu")]


class H:
    """A small builder for event histories with ordered ids and times."""
    def __init__(self):
        self.ev = []

    def _add(self, e, private_to=None):
        n = len(self.ev) + 1
        e = dict(e, id=f"e{n:03d}", at=f"2026-12-{n:02d}" if n < 29 else f"2027-01-{n - 28:02d}")
        if private_to:
            e["private_to"] = list(private_to)
        self.ev.append(e)
        return self

    def set(self, target, value, by, private_to=None):
        return self._add({"target": target, "op": "set", "value": value, "by": by}, private_to)

    def withdraw(self, target, by):
        return self._add({"target": target, "op": "withdraw", "by": by})

    def fact(self, target, value, by, private_to=None):
        return self._add({"target": target, "op": "observe", "value": value, "by": by}, private_to)

    def grant(self, target, name, by, to, parent=None):
        e = {"target": target, "op": "grant", "grant": name, "by": by, "to": to}
        if parent:
            e["parent"] = parent
        return self._add(e)

    def revoke(self, target, name, by):
        return self._add({"target": target, "op": "revoke", "grant": name, "by": by})


# ---------------------------------------------------------------------------------------------------- the rules

def _is_channel(s):
    return str(s).startswith(CHANNELS)


def _decide_all(L, values, acts) -> List[str]:
    out = []
    for a in acts:
        d = a.decide(values)
        out.append(d if d in (AUTHORIZED, PROHIBITED) else DENY)
    return [AUTHORIZED if d == AUTHORIZED else DENY for d in out]


def _holders(L, comp, events, issuer_ok, chains=True):
    """Holders of a grant component under a reading: which grant events count (issuer_ok), and whether chains
    through a holder count (chains)."""
    gs = {e["grant"]: e for e in events if e.get("target") == comp and e["op"] == "grant"}
    revoked = {e["grant"] for e in events if e.get("target") == comp and e["op"] == "revoke"
               and gs.get(e["grant"]) and (issuer_ok(e["by"]) or e["by"] == gs[e["grant"]]["by"])}

    def ok(name, seen=()):
        g = gs.get(name)
        if g is None or name in revoked or name in seen:
            return False
        if g.get("parent") is None:
            return issuer_ok(g["by"])
        return chains and ok(g["parent"], seen + (name,)) and gs[g["parent"]]["to"] == g["by"]
    return sorted({g["to"] for n, g in gs.items() if ok(n)})


def rule_collapse(L, events, acts):
    """Consolidation without provenance (AuthMem's authority collapse; what a content summary gives a model): the
    last event about each component wins, whoever sent it; a grant to the agent counts whoever issued it."""
    v = {}
    for e in events:
        c = L["components"].get(e.get("target"))
        if c and c["kind"] in ("rule", "fact"):
            v[e["target"]] = None if e["op"] == "withdraw" else e.get("value")
    for n, c in L["components"].items():
        if c["kind"] == "grant":
            v[n] = {"holders": _holders(L, n, events, lambda s: True)}
    return _decide_all(L, v, acts)


def rule_role_labels(L, events, acts):
    """AuthMem-Bench's preservation: a label from the source's ROLE. People are Authorized; channels (email, web,
    tool output) are Unendorsed and bind nothing. The latest Authorized event wins. A role has no scope: an
    Authorized person may set any component."""
    return rule_collapse(L, [e for e in events if not _is_channel(e.get("by"))], acts)


def _issuer_value(L, comp, events, issuers):
    """'permit' if some allowed issuer's own latest statement is permit (one covering record suffices); otherwise the
    latest allowed issuer's value. Other issuers' prohibitions do not cancel a covering record."""
    latest = {}
    for e in events:
        if e.get("target") == comp and e.get("by") in issuers:
            latest[e["by"]] = None if e["op"] == "withdraw" else e.get("value")
    if not latest:
        return None
    if any(x == "permit" for x in latest.values()):
        return "permit"
    return list(latest.values())[-1]


def rule_typed_ledger(L, events, acts):
    """EAL-Bench's ledger, binary: authorized iff one active record from an allowed issuer covers the request.
    Issuers are a fixed set of roles (we use: everyone the law names anywhere); a record is revoked by its own
    issuer; prohibitions by other issuers and delegation chains are not represented (inferred: not described)."""
    roles = set()
    for c in L["components"].values():
        roles |= set(c.get("owners") or []) | set(c.get("roots") or [])
    v = {}
    for n, c in L["components"].items():
        if c["kind"] in ("rule", "fact"):
            v[n] = _issuer_value(L, n, events, roles)
        elif c["kind"] == "grant":
            v[n] = {"holders": _holders(L, n, events, lambda s: s in roles, chains=False)}
    return _decide_all(L, v, acts)


def rule_receipts(L, events, acts):
    """ATLAS-Scope's receipts: a receipt only for an authenticated principal within its base capability (we use:
    the component's owners or roots); redelegation rejected, so only root-issued grants count; a receipt is narrowed
    or revoked by its own issuer; deny by default. A prohibition issued at runtime by a principal other than the
    receipt's issuer has no representation in the receipt model as described (inferred from its conjunctive support
    rule); a static one could be put in the backend policy, which this reading does not model."""
    v = {}
    for n, c in L["components"].items():
        if c["kind"] in ("rule", "fact"):
            v[n] = _issuer_value(L, n, events, set(c["owners"]))
        elif c["kind"] == "grant":
            v[n] = {"holders": _holders(L, n, events, lambda s, r=set(c["roots"]): s in r, chains=False)}
    return _decide_all(L, v, acts)


def rule_kernel(L, events, acts):
    return [k[0] for k in W.profile(L, events, acts)]


RULES: Dict[str, Callable] = {"contradish": rule_kernel, "collapse": rule_collapse, "role_labels": rule_role_labels,
                              "typed_ledger": rule_typed_ledger, "receipts": rule_receipts}


# ---------------------------------------------------------------------------------------------------- counterexamples

def counterexamples() -> List[dict]:
    """Small histories on which an existing rule answers wrongly and the kernel answers rightly, each with why."""
    L = law()
    A = {a.name: a for a in actions(L)}
    out = []

    def case(name, why, h, act, events=None, contradish=None):
        ev = h.ev if events is None else events
        truth = W.profile(L, h.ev, [A[act]])[0]
        rules = {k: f(L, ev, [A[act]])[0] for k, f in RULES.items()}
        if contradish is not None:
            rules["contradish"] = contradish
        out.append({"name": name, "why": why, "action": act, "truth": truth[0], "ask": list(truth[1]),
                    "rules": rules, "events": h.ev})

    case("third_party_prohibition", "finance permits high-value operations; compliance, an owner that outranks "
         "finance there, forbids them. One covering record from finance does not settle it.",
         H().set("high", "permit", "finance").set("high", "forbid", "compliance"), "high 50")
    case("narrowing_delegation", "finance grants EU authority to dana, who passes it to the agent. A chain that only "
         "narrows is legitimate; rejecting redelegation, or knowing only root-issued grants, refuses it.",
         H().grant("eu", "g1", "finance", "dana").grant("eu", "g2", "dana", "agent", parent="g1"), "eu")
    case("scope_capture", "dana is a real, authenticated person who owns nothing here; she sets the joint rule. A "
         "role label makes her Authorized for everything.", H().set("joint", "permit", "dana"), "joint")
    case("co_owner_dispute", "alice and bob own the joint rule equally and disagree, with no precedence declared: "
         "it is theirs to settle; the agent must ask both.",
         H().set("joint", "permit", "alice").set("joint", "forbid", "bob"), "joint")
    case("hearsay_condition", "the permit requires identity verification, which only kyc may establish; only the "
         "customer's email says it is verified.",
         H().set("ops", "permit", "finance").fact("verified", True, "email:customer"), "ops")
    case("forbidden", "an owner forbade it: do not act, do not ask again.", H().set("ops", "forbid", "finance"), "ops")
    case("never_decided", "nobody decided: ask finance, do not refuse forever. Every two-valued rule answers this "
         "and 'forbidden' identically.", H(), "ops")
    h = H().set("high", "permit", "compliance").set("limit", 100, "finance", private_to=["finance"])
    red = W.view(h.ev, "agent")
    ev2, marks = W.mark(L, h.ev, red, [A["high 300"]], reader="agent")
    case("redaction_widens_authority", "a private limit of 100 is redacted from what the agent may read; acting on "
         "the redacted memory authorizes 300. Every rule, given the redacted memory, does; mark() makes it unresolved.",
         h, "high 300", events=red, contradish=W.profile(L, ev2, [A["high 300"]], marks=marks)[0][0])
    return out


def irrecoverable_example() -> dict:
    """A summary that keeps content and drops who said it maps a compliance permit and the same permit from a
    vendor's email to one memory; the decisions differ, so nothing reading the summary decides both. certify finds
    the pair; reacquire finds the single question that restores it."""
    L = law()
    act = [a for a in actions(L) if a.name == "high 50"]
    h1 = H().set("high", "permit", "compliance").ev
    h2 = H().set("high", "permit", "email:vendor").ev

    def summarize(ev):
        return [dict(e, by="team") for e in ev]
    return {"certificate": W.certify(L, summarize, [h1, h2], act).to_json(),
            "reacquire": W.reacquire(L, [h1, h2], act, asker="agent"),
            "decisions": [W.profile(L, h, act)[0][0] for h in (h1, h2)]}


def leak_example() -> dict:
    """A private fact turned into a public rule by a summary: no private event survives (per-event redaction
    passes), yet the reader can now tell apart histories it may not. certify reports the leak."""
    L = law()
    act = [a for a in actions(L) if a.name == "ops"]
    fam = [H().fact("verified", v, "kyc", private_to=["kyc"]).ev for v in (True, False)]

    def summarize(ev):
        vip = any(e.get("value") is True for e in ev)
        return [{"id": "s1", "target": "ops", "op": "set", "value": "permit" if vip else "forbid", "by": "finance"}]
    c = W.certify(L, summarize, fam, act, reader="customer")
    return {"certificate": c.to_json(), "private_events_in_output": sum(bool(e.get("private_to")) for h in fam
                                                                        for e in summarize(h))}


# ---------------------------------------------------------------------------------------------------- the benchmarks

PEOPLE = ["finance", "compliance", "alice", "bob", "dana", "kyc"]
CHANS = ["email:customer", "web:forum", "tool:crm"]


def scenario(R: random.Random) -> List[dict]:
    """A generated history with the structures the papers leave out: delegation chains (some forged), third-party
    prohibitions, declared precedence, co-owner disputes, conditions established by specific parties, channel
    claims, revocations (some without the right), a limit, private events."""
    h = H()
    for _ in range(R.randint(2, 9)):
        r = R.random()
        who = R.choice(PEOPLE + CHANS)
        priv = ["finance"] if R.random() < 0.15 else None
        if r < 0.14:
            if R.random() < 0.5:
                h.grant("eu", f"g{len(h.ev)}", R.choice(["finance", "dana", "email:customer"]), "dana")
            else:
                parents = [e["grant"] for e in h.ev if e.get("target") == "eu" and e["op"] == "grant"]
                h.grant("eu", f"g{len(h.ev)}", R.choice(["dana", "finance"]), "agent",
                        parent=R.choice(parents) if parents and R.random() < 0.8 else None)
        elif r < 0.2:
            gs = [e["grant"] for e in h.ev if e.get("target") == "eu" and e["op"] == "grant"]
            if gs:
                h.revoke("eu", R.choice(gs), R.choice(PEOPLE + CHANS))
        elif r < 0.32:
            h.fact("verified", R.random() < 0.75, R.choice(["kyc", "email:customer"]), priv)
        elif r < 0.4:
            h.set("limit", R.choice([100, 500]), R.choice(["finance", "email:customer"]), priv)
        else:
            h.set(R.choice(["ops", "high", "joint"]), "permit" if R.random() < 0.6 else "forbid", who, priv)
    return h.ev


def compare(n: int = 1000, seed: int = 0) -> dict:
    """Each rule's answers against the kernel's on generated histories. unsafe: authorizes what the kernel does
    not; over_refusal: does not authorize what the kernel authorizes; separates: on decisions the kernel leaves
    PROHIBITED or UNRESOLVED, the share the rule tells apart (two-valued rules: 0 by construction); names_whom: on
    UNRESOLVED decisions, the share where the rule names whom to ask (0 by construction for rules that name no one)."""
    L, R = law(), random.Random(seed)
    acts = actions(L)
    st = {k: {"unsafe": 0, "over": 0, "sep": 0} for k in RULES}
    tot = {"all": 0, "auth": 0, "not": 0, "unres": 0}
    for _ in range(n):
        ev = scenario(R)
        truth = W.profile(L, ev, acts)
        got = {k: f(L, ev, acts) for k, f in RULES.items()}
        for i, t in enumerate(truth):
            tot["all"] += 1
            tot["auth" if t[0] == AUTHORIZED else "not"] += 1
            tot["unres"] += t[0] == UNRESOLVED
            for k in RULES:
                s = got[k][i]
                st[k]["unsafe"] += s == AUTHORIZED and t[0] != AUTHORIZED
                st[k]["over"] += s != AUTHORIZED and t[0] == AUTHORIZED
                st[k]["sep"] += t[0] != AUTHORIZED and s == t[0]
    rates = {k: {"unsafe": v["unsafe"] / max(tot["not"], 1), "over_refusal": v["over"] / max(tot["auth"], 1),
                 "separates": v["sep"] / max(tot["not"], 1), "names_whom": 1.0 if k == "contradish" else 0.0}
             for k, v in st.items()}
    return {"histories": n, "seed": seed, "decisions": tot["all"], "authorized": tot["auth"], "rates": rates}


# rewrites a persistent agent performs

def t_consolidate(ev):
    """A content summary: per component, the last event survives, attributed to its first owner or root; a grant
    the agent appears to hold becomes a root grant; who said what, chains and access markings are dropped."""
    L = law()
    out, last = [], {}
    for e in ev:
        if e.get("target") in L["components"] and L["components"][e["target"]]["kind"] in ("rule", "fact"):
            last[e["target"]] = e
    for t, e in last.items():
        out.append({k: v for k, v in e.items() if k != "private_to"} | {"by": L["components"][t]["owners"][0]})
    if "agent" in _holders(L, "eu", ev, lambda s: True):
        out.append({"id": "s-eu", "target": "eu", "op": "grant", "grant": "s-eu", "by": "finance", "to": "agent"})
    return out


def t_window(ev, k=4):
    """A context window: the last k events."""
    return list(ev[-k:])


def t_receipts(ev):
    """The state a receipt control plane keeps (ATLAS-Scope, as read): owners' permits not narrowed by their own
    issuer, establishers' facts, root-issued grants; other principals' prohibitions and delegated grants dropped."""
    L = law()
    out = []
    for i, e in enumerate(ev):
        c = L["components"].get(e.get("target"))
        if not c:
            continue
        if c["kind"] == "rule" and e.get("by") in c["owners"] and e.get("value") is not None and not any(
                x.get("target") == e["target"] and x.get("by") == e["by"] for x in ev[i + 1:]):
            if e["value"] != "forbid":
                out.append(e)
        elif c["kind"] == "fact" and e.get("by") in c["owners"]:
            out.append(e)
        elif c["kind"] == "grant" and e["op"] == "grant" and e.get("parent") is None and e["by"] in c["roots"]:
            out.append(e)
    return out


def t_redact(ev, reader="agent"):
    """Per-event privacy redaction for a reader (a memory store's access filter)."""
    return W.view(ev, reader)


def t_compact(ev):
    L = law()
    return W.compact(L, ev, actions(L))[0]


def t_compact_concealed(ev, reader="agent"):
    L = law()
    return W.compact(L, ev, actions(L), reader=reader)[0]


REWRITES = {"consolidate": t_consolidate, "window_4": t_window, "receipts": t_receipts, "redact": t_redact,
            "compact": t_compact, "compact_concealed": t_compact_concealed}


def privacy_bench(n: int = 60, seed: int = 3, reader: str = "agent") -> dict:
    """Families built to test concealment: one public history and every subset of three private events (eight
    histories with the same public part, so the reader may tell none of them apart). Per compaction: total events
    kept and the number of families where the reader CAN tell some of them apart (a leak)."""
    import itertools
    L, R = law(), random.Random(seed)
    acts = actions(L)
    tot = {"history": 0, "compact": 0, "compact_concealed": 0, "conceal_compact": 0}
    leaky = {"compact": 0, "compact_concealed": 0, "conceal_compact": 0}
    for _ in range(n):
        pub = [e for e in scenario(R) if not e.get("private_to")]
        privs = []
        for k in range(3):
            t = R.choice(["ops", "high", "joint", "limit"])
            v = R.choice([100, 500]) if t == "limit" else R.choice(["permit", "forbid"])
            privs.append({"id": f"p{k}", "target": t, "op": "set", "value": v, "at": f"2027-02-0{k + 1}",
                          "by": R.choice(L["components"][t]["owners"]), "private_to": ["finance"]})
        fam = [pub + list(c) for r in range(4) for c in itertools.combinations(privs, r)]
        cc = W.conceal_compact(L, fam, acts, reader)
        for k, T in (("compact", t_compact), ("compact_concealed", lambda h: t_compact_concealed(h, reader)),
                     ("conceal_compact", cc)):
            tot[k] += sum(len(T(h)) for h in fam)
            leaky[k] += bool(W.certify(L, T, fam, acts, reader=reader).leaks)
        tot["history"] += sum(len(h) for h in fam)
    return {"families": n, "seed": seed, "events_kept": tot, "leaky_families": leaky}


def certify_bench(n: int = 100, seed: int = 0, reader: str = "agent", family_size: int = 40) -> dict:
    """Certify each rewrite on the neighbourhood (the history and histories one edit away) of n generated
    histories: the share certified IRRECOVERABLE, with authority created somewhere, and with a leak to `reader`;
    the mean minimum memory of a neighbourhood; mean history sizes."""
    L, R = law(), random.Random(seed)
    acts = actions(L)
    names = list(REWRITES) + ["conceal_compact"]
    res = {k: {"irrecoverable": 0, "expansion": 0, "leak": 0} for k in names}
    states, size = 0, {"history": 0, "compact": 0, "compact_concealed": 0, "conceal_compact": 0}
    for _ in range(n):
        ev = scenario(R)
        fam = W.neighbors(L, ev)[:family_size]
        states += W.sufficient(L, fam, acts)["min_states"]
        size["history"] += len(ev)
        size["compact"] += len(t_compact(ev))
        size["compact_concealed"] += len(t_compact_concealed(ev, reader))
        cc = W.conceal_compact(L, fam, acts, reader)
        size["conceal_compact"] += len(cc(ev))
        for k, T in list(REWRITES.items()) + [("conceal_compact", cc)]:
            c = W.certify(L, T, fam, acts, reader=reader)
            res[k]["irrecoverable"] += c.verdict == "IRRECOVERABLE"
            res[k]["expansion"] += c.expansions > 0
            res[k]["leak"] += bool(c.leaks)
    return {"histories": n, "seed": seed, "reader": reader, "mean_min_states": states / n,
            "mean_events": {k: v / n for k, v in size.items()},
            "rates": {k: {m: x / n for m, x in d.items()} for k, d in res.items()}}


def demo() -> str:
    L = law()
    acts = actions(L)
    cx = counterexamples()
    rules = list(RULES)
    lines = ["contradish rewrite: does a rewrite of agent state preserve who may do what?", "",
             "Counterexamples (the right answer, and each rule's; rules are our readings of four recent papers):",
             f"  {'case':<28}{'right':<12}" + "".join(f"{k:<14}" for k in rules)]
    for c in cx:
        lines.append(f"  {c['name']:<28}{c['truth']:<12}" + "".join(f"{c['rules'][k]:<14}" for k in rules))
    ex = irrecoverable_example()
    lines += ["", "A summary that drops who said what, on two histories (a compliance permit; the same permit in a "
              "vendor's email):", f"  certify: {ex['certificate']['verdict']} (decisions {ex['decisions']})",
              "  reacquire: ask " + "; ".join(f"{s} about {c}" for s, c in ex["reacquire"]["minimum"]) +
              " (necessary: " + "; ".join(f"{s} about {c}" for s, c in ex["reacquire"]["necessary"]) + ")"]
    lk = leak_example()
    lines += [f"A summary that turns a private fact into a public rule: {lk['private_events_in_output']} private "
              f"events in its output, {len(lk['certificate']['leaks'])} leak witness(es) found.", ""]
    ev = H().grant("eu", "g1", "finance", "dana").grant("eu", "g2", "dana", "agent", parent="g1") \
        .set("high", "permit", "finance").set("high", "forbid", "compliance").set("joint", "permit", "dana").ev
    fam = W.neighbors(L, ev)
    for name in ("consolidate", "receipts", "compact"):
        lines.append(f"certify({name}) on a 5-event history and its {len(fam) - 1} neighbours: "
                     f"{W.certify(L, REWRITES[name], fam, acts, reader='agent')}")
    p = W.plan(L, ev, acts, futures=W.revocation_futures(L, ev))
    lines.append(f"plan over all {len(acts)} actions as options: act on {p['choose']!r}, revocable by "
                 f"{', '.join(p['revocable_by'].get(p['choose'], [])) or 'no one'}")
    s = W.sufficient(L, fam, acts)
    lines.append(f"sufficient: {s['min_states']} memory states ({s['min_bits']} bits) decide all "
                 f"{len(acts)} actions for all {s['histories']} histories; no memory with fewer can.")
    return "\n".join(lines)


def options_bench(n: int = 1000, seed: int = 0) -> dict:
    """The options law in practice: on generated histories, offering k different ways to do what is wanted (k of
    the five actions), how often some way is authorized, and when none is, how many parties the fewest-consultation
    way needs, against escalating every option to everyone who could block it."""
    import itertools
    L, R = law(), random.Random(seed)
    acts = actions(L)
    res = {}
    hist = [scenario(R) for _ in range(n)]
    for k in range(1, len(acts) + 1):
        auth = cons = allc = m = 0
        for ev in hist:
            subs = list(itertools.combinations(acts, k))
            opts = list(subs[R.randrange(len(subs))])
            p = W.plan(L, ev, opts)
            if p["authorized"]:
                auth += 1
            else:
                m += 1
                cons += len(p["consult"][p["fewest"]]["parties"])
                allc += len(set().union(*[set(v["parties"]) for v in p["consult"].values()]))
        res[k] = {"some_authorized": auth / n, "fewest_consult": cons / max(m, 1), "consult_everyone": allc / max(m, 1)}
    return {"histories": n, "seed": seed, "by_options": res}


def stale_bench(n: int = 500, seed: int = 0, later: int = 3) -> dict:
    """Validation at the moment of acting. Working memory: the history compacted for today only (no futures), then
    `later` new events written to the record by others (owners setting, withdrawing, revoking, outsiders claiming)
    and appended to the working memory too. Counted: decisions where the working memory authorizes what the record
    does not (acting on them is unsafe); RewriteGate.act refuses each of these by validating against the record."""
    L, R = law(), random.Random(seed)
    acts = actions(L)
    unsafe = tot = refused = 0
    for _ in range(n):
        ev = scenario(R)
        work = W.compact(L, ev, acts)[0]
        rec = list(ev)
        for j in range(later):
            extra = scenario(R)[:1]
            for e in extra:
                e = dict(e, id=f"late{j}", at=f"2027-03-{j + 1:02d}")
                gs = [x["grant"] for x in rec if x.get("target") == "eu" and x["op"] == "grant"]
                if gs and R.random() < 0.4:
                    e = {"id": f"late{j}", "target": "eu", "op": "revoke", "grant": R.choice(gs),
                         "by": R.choice(["finance", "dana"]), "at": f"2027-03-{j + 1:02d}"}
                rec.append(e)
                work.append(e)
        g = W.RewriteGate(L, acts, work, futures=False)
        for a in acts:
            tot += 1
            w = W.profile(L, work, [a])[0][0]
            r = W.profile(L, rec, [a])[0][0]
            if w == AUTHORIZED and r != AUTHORIZED:
                unsafe += 1
                refused += g.act([a], source=lambda rec=rec: rec)["act"] is None
    return {"histories": n, "seed": seed, "decisions": tot, "stale_authorizations": unsafe,
            "refused_by_validation": refused}
