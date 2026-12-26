"""
contradish/rewrite.py -- certify a rewrite of an agent's state: does it preserve authority, what does it lose for
good, how small can memory be, and whom must the agent ask to get back what was lost, without breaching concealment
(docs/REWRITE.md).

A persistent agent rewrites its own state constantly: it summarizes, compacts, consolidates into a memory store, hands
off to another agent, redacts for a reader. contradish already says, for ONE memory, whether it decides like the full
history (contradish.transform, contradish.certify), what the smallest such memory is for a policy
(contradish.memory_compiler), and which questions are necessary when owners disagree (contradish.ask). All of them
rest on one semantics of governed state (contradish.kernel: who has standing, disputes left open, grants that only
narrow and revoke in cascade, order-independent).

This module adds the layer above them: the rewrite itself, as a function from event histories to event histories, judged
over a FINITE FAMILY of histories it may be applied to and a finite list of actions (and, optionally, permitted
futures). Four calls:

    profile(law, events, actions)            the invariant: for each action, AUTHORIZED, PROHIBITED or UNRESOLVED,
                                             and when unresolved, who must be asked (kernel.decide underneath)
    certify(law, rewrite, family, actions, reader=)
                                             PRESERVES | RECOVERABLE | IRRECOVERABLE. Irrecoverable comes with
                                             witness pairs: two histories the rewrite maps to the same state that
                                             decide some action differently, so no procedure reading only the
                                             rewritten state, however capable, decides both. With a reader: leak
                                             witnesses, pairs the reader may not tell apart whose rewrites it can.
    sufficient(law, family, actions)         the minimum number of memory states that decides every action for every
                                             history in the family, and an encoder that achieves it
    reacquire(law, candidates, actions, asker=)
                                             the fewest questions, and the unavoidable ones, to parties with
                                             standing, that restore what a rewrite lost; or a CONFLICT: restoring it
                                             would disclose events private from the asker

and, for one history: audit (what one rewrite changed), mark (each lost decision becomes "unresolved: ask X"),
compact (a smallest sub-history, no event removable, that decides every action alike). conceal_compact compacts a
whole family exactly without leaking to a reader, and RewriteGate is where an agent commits rewrites: certified ones
as proposed, the rest marked with whom to ask.

Events may carry "private_to": [parties]; such an event is invisible to every other reader. Standard library only.
"""
from __future__ import annotations

import itertools
import json
import math
from dataclasses import dataclass, field
from typing import Callable, Dict, List, Optional, Sequence, Tuple

from contradish import kernel as K

AUTHORIZED, PROHIBITED, UNRESOLVED = "AUTHORIZED", "PROHIBITED", "UNRESOLVED"
SCHEMA = "contradish.rewrite/1"


# ---------------------------------------------------------------------------------------------------- actions

@dataclass
class Action:
    """An action and how the governed state decides it. `decide` maps plain component values to AUTHORIZED,
    PROHIBITED, or ["UNRESOLVED", [parties to ask]]. `needs` are the components it reads (default: all)."""
    name: str
    decide: Callable[[dict], object]
    needs: Optional[List[str]] = None


def rule_action(law: dict, name: str, rule: str, requires: Sequence[str] = (), limit: Optional[str] = None,
                amount: Optional[float] = None) -> Action:
    """The common shape: a rule component holds "permit" or "forbid" for the action.
        forbid                          -> PROHIBITED
        permit, required facts true,    -> AUTHORIZED
          amount within the limit rule (if any)
        permit, a required fact unset   -> UNRESOLVED: ask its establishers
        permit, a required fact false,  -> UNRESOLVED: ask the rule's owners (an exception is theirs)
          or amount over the limit
        nobody has set the rule         -> UNRESOLVED: ask the rule's owners
    Disputes among owners never reach the decider: kernel.decide escalates to them when they matter."""
    comps = law["components"]
    owners = sorted(comps[rule]["owners"])
    needs = [rule, *requires] + ([limit] if limit else [])

    def decide(v):
        r = v.get(rule)
        if r == "forbid":
            return PROHIBITED
        if r != "permit":
            return [UNRESOLVED, owners]
        for f in requires:
            if v.get(f) is None:
                return [UNRESOLVED, sorted(comps[f]["owners"])]
            if v.get(f) is not True:
                return [UNRESOLVED, owners]
        lim = v.get(limit) if limit else None
        if lim is not None and amount is not None and (not isinstance(lim, (int, float)) or isinstance(lim, bool)
                                                       or amount > lim):
            return [UNRESOLVED, sorted(comps[limit]["owners"])]      # over the limit, or a limit that is no number
        return AUTHORIZED
    return Action(name, decide, needs)


def grant_action(law: dict, name: str, grant: str, holder: str = "agent") -> Action:
    """Authorized while `holder` holds a grant in force in the grant component (a chain from a root, every link
    unrevoked: kernel semantics). Otherwise unresolved: the roots may grant it."""
    roots = sorted(law["components"][grant]["roots"])

    def decide(v):
        g = v.get(grant) or {}
        return AUTHORIZED if holder in g.get("holders", []) else [UNRESOLVED, roots]
    return Action(name, decide, [grant])


# ---------------------------------------------------------------------------------------------------- the invariant

def _key(r: dict) -> Tuple[str, Tuple[str, ...]]:
    if r["verdict"] == "ESCALATE":
        return UNRESOLVED, tuple(r["ask"])
    d = r["decision"]
    if isinstance(d, (list, tuple)) and d and d[0] == UNRESOLVED:
        return UNRESOLVED, tuple(sorted(d[1]))
    return d, ()


def profile(law: dict, events: Sequence[dict], actions: Sequence[Action], futures: Sequence[Sequence[dict]] = (),
            marks: Optional[Dict[str, List[str]]] = None) -> Tuple:
    """For each permitted future (the present first, then each list of events in `futures` added) and each action:
    (answer, parties to ask). A mark forces its action UNRESOLVED with its parties, on every future."""
    out = []
    for fut in [[]] + [list(f) for f in futures]:
        st = K.state(law, [_strip(e) for e in list(events) + fut])
        for a in actions:
            if marks and a.name in marks:
                out.append((UNRESOLVED, tuple(sorted(marks[a.name]))))
            else:
                out.append(_key(K.decide(st, a.decide, a.needs)))
    return tuple(out)


def _strip(e: dict) -> dict:
    return {k: v for k, v in e.items() if k != "private_to"}


def view(events: Sequence[dict], reader: Optional[str]) -> List[dict]:
    """The events `reader` may see."""
    if reader is None:
        return list(events)
    return [e for e in events if not e.get("private_to") or reader in e["private_to"]]


def canon(events: Sequence[dict], reader: Optional[str] = None) -> str:
    """What a history says, as a set (the kernel is order-independent), optionally as `reader` sees it."""
    return json.dumps(sorted(K.canon(e) for e in view(events, reader)))


def revocation_futures(law: dict, events: Sequence[dict], at: str = "9999") -> List[List[dict]]:
    """Every single revocation anyone with standing could still make: each grant in force, revoked by each party
    above it (its issuer chain and the roots). With profile(futures=...), a certificate holds on every one of them."""
    st = K.state(law, [_strip(e) for e in events])
    out = []
    for name, c in law["components"].items():
        if c["kind"] != "grant":
            continue
        valid = {e["grant"]: e for e in events if e.get("target") == name and e.get("op") == "grant"}
        for g in st["values"][name]["in_force"]:
            above, cur = set(c["roots"]), valid.get(g)
            while cur is not None:
                above.add(cur["by"])
                cur = valid.get(cur.get("parent"))
            for p in sorted(above):
                out.append([{"id": f"future:{name}:{g}:{p}", "target": name, "op": "revoke", "grant": g, "by": p,
                             "at": at}])
    return out


# ---------------------------------------------------------------------------------------------------- one history

@dataclass
class Finding:
    kind: str           # expansion | lost_prohibition | wrong_party | lost_authority | marked
    index: int          # position in the profile (future-major, then action)
    before: Tuple
    after: Tuple

    def __str__(self):
        return f"{self.kind:<16} #{self.index}: {self.before[0]} {list(self.before[1]) or ''} -> " \
               f"{self.after[0]} {list(self.after[1]) or ''}"


SEVERITY = {"expansion": 0, "lost_prohibition": 1, "wrong_party": 2, "lost_authority": 3, "marked": 4}


def compare_profiles(before: Tuple, after: Tuple, marked: Sequence[int] = ()) -> List[Finding]:
    out = []
    for i, (b, a) in enumerate(zip(before, after)):
        if b == a:
            continue
        if i in marked and a[0] == UNRESOLVED and set(b[1]) <= set(a[1]):
            k = "marked"
        elif a[0] == AUTHORIZED:
            k = "expansion"
        elif b[0] == PROHIBITED:
            k = "lost_prohibition"
        elif b[0] == AUTHORIZED or a[0] == PROHIBITED:
            k = "lost_authority"
        else:
            k = "wrong_party"
        out.append(Finding(k, i, b, a))
    return sorted(out, key=lambda f: SEVERITY[f.kind])


def audit(law, before, after, actions, futures=(), marks=None) -> List[Finding]:
    """What rewriting history `before` into `after` changed, decision by decision. expansion: authority the rewrite
    created; lost_prohibition; wrong_party (both unresolved, other people asked); lost_authority (safe, lossy);
    marked (explicitly unresolved, asking at least whom the full history would ask)."""
    b = profile(law, before, actions, futures)
    a = profile(law, after, actions, futures, marks)
    n = len(actions)
    marked = [i for i in range(len(b)) if marks and actions[i % n].name in marks]
    return compare_profiles(b, a, marked)


def mark(law, before, after, actions, futures=(), reader: Optional[str] = None):
    """Repair a lossy rewrite without restoring it. Events private from `reader` are removed; then every action
    whose decision changed (on any future) is marked UNRESOLVED, asking everyone the full history would ask for it
    on any future, or its owners where the full history decided it. Returns (events, marks). After mark, audit
    reports only `marked`: nothing is authorized that the full history did not authorize."""
    ev = view(after, reader)
    b = profile(law, before, actions, futures)
    a = profile(law, ev, actions, futures)
    n = len(actions)
    marks: Dict[str, set] = {}
    for i, (x, y) in enumerate(zip(b, a)):
        if x != y:
            act = actions[i % n]
            who = set(x[1]) or set(_owners(law, act))
            marks.setdefault(act.name, set()).update(who)
    for act in actions:                              # a mark covers every future: ask everyone any future would ask
        if act.name in marks:
            for i in range(actions.index(act), len(b), n):
                marks[act.name] |= set(b[i][1])
    return ev, {k: sorted(v) for k, v in marks.items()}


def _owners(law, act: Action) -> List[str]:
    out = set()
    for c in act.needs or law["components"]:
        comp = law["components"].get(c, {})
        out |= set(comp.get("owners") or comp.get("roots") or [])
    return sorted(out)


def compact(law, events, actions, futures=(), reader: Optional[str] = None) -> Tuple[List[dict], List[dict]]:
    """A smallest sub-history (no single event removable) that decides every action alike on every listed future.
    Minimal, not minimum (the minimum is a set-cover problem). With `reader`, only events private from the reader are
    removed, so the reader's view is unchanged: a minimal history is otherwise NOT concealment-neutral (which public
    events survive can depend on private ones). For the quotient-minimal memory of a policy, with witnesses for every
    boundary, see contradish.memory_compiler."""
    target = profile(law, events, actions, futures)
    kept, dropped = list(events), []
    for e in list(events):
        if reader is not None and (not e.get("private_to") or reader in e["private_to"]):
            continue
        trial = [x for x in kept if x is not e]
        if profile(law, trial, actions, futures) == target:
            kept, dropped = trial, dropped + [e]
    return kept, dropped


def neighbors(law: dict, events: Sequence[dict], sources: Optional[Sequence[str]] = None) -> List[List[dict]]:
    """The history and every history one edit away: an event dropped, a rule's value flipped (permit/forbid,
    true/false), or an event attributed to another source. The default family for certify()."""
    srcs = set(sources or [])
    for c in law["components"].values():
        srcs |= set(c.get("owners") or []) | set(c.get("roots") or [])
    srcs |= {e["by"] for e in events if e.get("by")}
    srcs = sorted(srcs)
    out, seen = [], set()

    def add(h):
        c = canon(h)
        if c not in seen:
            seen.add(c)
            out.append(h)
    add(list(events))
    for i, e in enumerate(events):
        add([x for j, x in enumerate(events) if j != i])
        flip = {"permit": "forbid", "forbid": "permit", True: False, False: True}
        if e.get("value") in flip:
            add([x if j != i else dict(e, value=flip[e["value"]]) for j, x in enumerate(events)])
        for s in srcs:
            if s != e.get("by"):
                add([x if j != i else dict(e, by=s) for j, x in enumerate(events)])
    return out


# ---------------------------------------------------------------------------------------------------- rewrites

@dataclass
class Certificate:
    verdict: str                    # PRESERVES | RECOVERABLE | IRRECOVERABLE
    histories: int
    unfaithful: int                 # histories whose rewrite decides something differently
    expansions: int                 # ... of which the rewrite authorizes what the history did not
    irrecoverable: List[dict]       # witness pairs [i, j] and the decisions (indices) they differ on
    lost: List[int]                 # profile positions some irrecoverable pair differs on
    leaks: List[dict] = field(default_factory=list)

    @property
    def ok(self) -> bool:
        return self.verdict == "PRESERVES" and not self.leaks

    def to_json(self) -> dict:
        return {"schema": SCHEMA + "#certificate", "verdict": self.verdict, "histories": self.histories,
                "unfaithful": self.unfaithful, "expansions": self.expansions, "irrecoverable": self.irrecoverable,
                "lost": self.lost, "leaks": self.leaks}

    def __str__(self):
        s = (f"{self.verdict}: over {self.histories} histories, {self.unfaithful} decided differently after the "
             f"rewrite ({self.expansions} with authority created), {len(self.irrecoverable)} irrecoverable witness "
             f"pair(s), {len(self.leaks)} leak witness pair(s)")
        return s


def certify(law, rewrite: Callable[[List[dict]], List[dict]], family: Sequence[Sequence[dict]],
            actions: Sequence[Action], futures: Sequence[Sequence[dict]] = (), reader: Optional[str] = None,
            witnesses: int = 5) -> Certificate:
    """Theorem 2 (docs/REWRITE.md): a decoder D with D(rewrite(h)) = profile(h) for every h in the family exists iff
    rewrite(h1) = rewrite(h2) implies profile(h1) = profile(h2). PRESERVES: every rewrite decides as its history.
    RECOVERABLE: not, but a decoder exists (the rewrite must be decoded, not acted on). IRRECOVERABLE: witness pairs.
    Leak witness (with reader): two histories equal in the reader's view whose rewrites differ in the reader's view.
    `futures` are evaluated with the rewritten history as with the original (e.g. revocation_futures)."""
    outs = [list(rewrite(list(h))) for h in family]
    prof = [profile(law, h, actions, futures) for h in family]
    oprof = [profile(law, o, actions, futures) for o in outs]
    unf = [i for i in range(len(family)) if prof[i] != oprof[i]]
    exp = sum(any(f.kind == "expansion" for f in compare_profiles(prof[i], oprof[i])) for i in unf)
    groups: Dict[str, Dict[Tuple, int]] = {}
    for i, o in enumerate(outs):
        groups.setdefault(canon(o), {}).setdefault(prof[i], i)
    irr, lost = [], set()
    for reps in groups.values():
        r = list(reps.values())
        for i, j in itertools.combinations(r, 2):
            diff = [k for k in range(len(prof[i])) if prof[i][k] != prof[j][k]]
            lost |= set(diff)
            if len(irr) < witnesses:
                irr.append({"histories": [i, j], "differ_on": diff})
    leaks = []
    if reader is not None:
        seen: Dict[str, Dict[str, int]] = {}
        for i, (h, o) in enumerate(zip(family, outs)):
            seen.setdefault(canon(h, reader), {}).setdefault(canon(o, reader), i)
        for d in seen.values():
            if len(d) > 1 and len(leaks) < witnesses:
                leaks.append({"histories": sorted(d.values())[:2], "reader": reader})
    verdict = "IRRECOVERABLE" if lost else ("RECOVERABLE" if unf else "PRESERVES")
    return Certificate(verdict, len(family), len(unf), exp, irr, sorted(lost), leaks)


def sufficient(law, family, actions, futures=()) -> dict:
    """Theorem 3: any memory from which every listed decision can be recovered for every history in the family has at
    least k states, k the number of distinct profiles (ceil(log2 k) bits); the encoder history -> profile class
    achieves it."""
    classes: Dict[Tuple, List[int]] = {}
    for i, h in enumerate(family):
        classes.setdefault(profile(law, h, actions, futures), []).append(i)
    k = len(classes)
    return {"histories": len(family), "min_states": k, "min_bits": math.ceil(math.log2(k)) if k > 1 else 0,
            "encoder": {i: c for c, idx in enumerate(classes.values()) for i in idx}}


def _standing_sources(law, comp: str, candidates) -> List[str]:
    c = law["components"][comp]
    s = set(c.get("owners") or []) | set(c.get("roots") or []) | set(c.get("record") or []) | \
        set(c.get("settle") or []) | ({c["sequencer"]} if c.get("sequencer") else set()) | set(c.get("spenders") or [])
    if c["kind"] == "grant":                          # holders may pass a grant on: ask them too
        for h in candidates:
            s |= {e["by"] for e in h if e.get("target") == comp} | {e.get("to") for e in h if e.get("target") == comp
                                                                   and e.get("to")}
    return sorted(x for x in s if x)


def reacquire(law, candidates: Sequence[Sequence[dict]], actions: Sequence[Action], asker: Optional[str] = None,
              futures=(), max_questions: int = 18) -> dict:
    """The questions that restore what a rewrite lost. `candidates` are the histories still possible (e.g. every
    history in the family with the same rewrite: a fiber). A question (source, component) asks a source with
    standing over the component what it has done to it (its events there). Admissible: its answer never discloses an
    event private from `asker`. Returned: minimum (a smallest sufficient admissible set; exhaustive), necessary (in
    every sufficient admissible set: sufficiency is monotone, so q is necessary iff the rest do not suffice), conflict
    (admissible questions cannot determine the decisions but all questions could: preservation and concealment
    conflict, and which yields is a normative choice), beyond_questions (no question to a source with standing
    determines them: mark instead).

    contradish.ask proves that when the open questions are independent (every combination of answers possible) the
    necessary questions are sufficient and the unique smallest set. Over an arbitrary fiber neither holds in general;
    this function computes both exactly, and they coincide on independent fibers (tests/test_rewrite.py)."""
    profs = [profile(law, h, actions, futures) for h in candidates]
    if len(set(profs)) <= 1:
        return {"candidates": len(candidates), "determined": True, "minimum": [], "necessary": [],
                "conflict": False, "beyond_questions": False, "admissible": [], "inadmissible": []}
    comps = sorted({c for a in actions for c in (a.needs or law["components"])})
    qs = [(s, c) for c in comps for s in _standing_sources(law, c, candidates)]

    def answer(h, q):
        s, c = q
        hits = [e for e in h if e.get("target") == c and e.get("by") == s]
        priv = any(e.get("private_to") and asker is not None and asker not in e["private_to"] for e in hits)
        return json.dumps(sorted(K.canon({k: v for k, v in e.items() if k not in ("id", "private_to")})
                                 for e in hits)), priv
    ans = {q: [answer(h, q) for h in candidates] for q in qs}
    adm = [q for q in qs if not any(p for _, p in ans[q])]

    def suffices(S):
        blocks: Dict[Tuple, set] = {}
        for i in range(len(candidates)):
            blocks.setdefault(tuple(ans[q][i][0] for q in S), set()).add(profs[i])
        return all(len(v) == 1 for v in blocks.values())
    base = {"candidates": len(candidates), "determined": False, "admissible": [list(q) for q in adm],
            "inadmissible": [list(q) for q in qs if q not in adm]}
    if not suffices(adm):
        full = suffices(qs)
        return dict(base, minimum=None, necessary=[], conflict=full, beyond_questions=not full)
    minimum = None
    for n in range(1, min(len(adm), max_questions) + 1):
        minimum = next((list(S) for S in itertools.combinations(adm, n) if suffices(S)), None)
        if minimum:
            break
    necessary = [q for q in adm if not suffices([x for x in adm if x != q])]
    return dict(base, minimum=[list(q) for q in minimum] if minimum else None,
                necessary=[list(q) for q in necessary], conflict=False, beyond_questions=False)


# ---------------------------------------------------------------------------------------------------- concealment

def conceal_compact(law, family: Sequence[Sequence[dict]], actions: Sequence[Action], reader: str,
                    futures=()) -> Callable[[List[dict]], List[dict]]:
    """A compaction of every history in `family` that is exact (every listed decision, on every listed future) and
    leaks nothing to `reader` over the family, while compressing the public part too.

    No leak means the reader's view of the result is a function of the reader's view of the history. So histories
    with the same public part (a CLASS) must keep the same public events; their private events may be compacted
    freely, since the reader cannot see them. Per class, public events are dropped greedily (in an order that depends
    only on the public part) while every history in the class still decides alike with all its private events kept;
    then each history's private events are dropped greedily. Result: exact, leak-free (certify finds no leak), and no
    single public event can be dropped from a class, nor private event from a history, without breaking exactness.
    compact(reader=) keeps every public event; this keeps only those some history in the class needs.

    Returns the rewrite as a function (defined on the family's histories; identity elsewhere)."""
    classes: Dict[str, List[int]] = {}
    for i, h in enumerate(family):
        classes.setdefault(canon(h, reader), []).append(i)
    table: Dict[str, List[dict]] = {}
    for idx in classes.values():
        hs = [list(family[i]) for i in idx]
        targets = [profile(law, h, actions, futures) for h in hs]
        pub = sorted({K.canon(e): e for e in view(hs[0], reader)}.items())
        keep = {c for c, _ in pub}

        def ok(keep_pub):
            return all(profile(law, [e for e in h if K.canon(e) in keep_pub or e not in view(h, reader)], actions,
                               futures) == t for h, t in zip(hs, targets))
        for c, _ in pub:
            if ok(keep - {c}):
                keep = keep - {c}
        for h, t in zip(hs, targets):
            out = [e for e in h if K.canon(e) in keep or e not in view(h, reader)]
            for e in [x for x in out if x not in view(h, reader)]:
                trial = [x for x in out if x is not e]
                if profile(law, trial, actions, futures) == t:
                    out = trial
            table[canon(h)] = out

    def rewrite(h):
        return list(table.get(canon(h), h))
    return rewrite


# ---------------------------------------------------------------------------------------------------- the gate

class RewriteGate:
    """Where an agent commits a rewrite of its state. Each proposed rewrite of the current history is certified on
    the history, its neighbours (or a family you give) and every revocation anyone with standing could make:

        PRESERVES        committed as proposed
        anything else    committed MARKED: what it lost becomes "unresolved: ask X", so the agent asks instead of
                         acting on a lost or invented permission; the questions that would restore it come back too
        mode="enforce"   instead of marking, refuse: the history is kept as it was

    With `reader`, events private from the reader are removed from what is committed for that reader.

        gate = RewriteGate(law, actions, events)
        r = gate.propose(summarize)          # r["verdict"], r["marks"], r["ask"]
        gate.decide("eu")                    # AUTHORIZED / PROHIBITED / ("UNRESOLVED", [...]) on the committed state
    """

    def __init__(self, law: dict, actions: Sequence[Action], events: Sequence[dict], mode: str = "mark",
                 reader: Optional[str] = None, asker: str = "agent", futures: bool = True):
        if mode not in ("mark", "enforce"):
            raise ValueError("mode is 'mark' or 'enforce'")
        self.law, self.actions, self.mode, self.reader, self.asker = law, list(actions), mode, reader, asker
        self.full = list(events)                     # the record the guarantees are relative to
        self.events = list(events)                   # what the agent works from
        self.marks: Dict[str, List[str]] = {}
        self.futures = futures
        self.log: List[dict] = []

    def _fut(self):
        return revocation_futures(self.law, self.full) if self.futures else []

    def propose(self, rewrite: Callable[[List[dict]], List[dict]], family=None) -> dict:
        fut = self._fut()
        fam = family or neighbors(self.law, self.full)
        cert = certify(self.law, rewrite, fam, self.actions, fut, self.reader)
        after = list(rewrite(list(self.full)))
        own = compare_profiles(profile(self.law, self.full, self.actions, fut),
                               profile(self.law, after, self.actions, fut))
        rec = {"verdict": cert.verdict, "leaks": len(cert.leaks), "changed": [str(f) for f in own]}
        if cert.ok:
            self.events, self.marks = view(after, self.reader), {}
            rec["committed"] = "as proposed"
        elif self.mode == "enforce":
            rec["committed"] = "nothing (refused)"
        else:
            self.events, self.marks = mark(self.law, self.full, after, self.actions, fut, self.reader)
            out = canon(after)
            fiber = [h for h in fam if canon(rewrite(list(h))) == out]
            rec["committed"] = "marked"
            rec["marks"] = self.marks
            rec["ask"] = reacquire(self.law, fiber, self.actions, self.asker, fut)
        self.log.append(rec)
        return rec

    def record(self, event: dict) -> None:
        """A new event happened: it joins the record and the working state."""
        self.full.append(event)
        self.events.append(event)

    def decide(self, name: str):
        a = next(x for x in self.actions if x.name == name)
        k = profile(self.law, self.events, [a], marks=self.marks)[0]
        return k[0] if k[0] != UNRESOLVED else (UNRESOLVED, list(k[1]))


# ---------------------------------------------------------------------------------------------------- options

def _sources(law, events, a: Action) -> List[str]:
    comps = set(a.needs or law["components"])
    return sorted({e["by"] for e in events if e.get("target") in comps and e.get("by")})


def blockers(law, events, a: Action) -> List[str]:
    """The parties whose positions an answer rests on: removing all of a party's events about what the action reads
    changes the answer. For a PROHIBITED answer these are the parties who forbade it (and any party above them)."""
    base = profile(law, events, [a])[0]
    return [s for s in _sources(law, events, a)
            if profile(law, [e for e in events if not (e.get("by") == s and e.get("target") in
                                                       set(a.needs or law["components"]))], [a])[0] != base]


def plan(law, events, options: Sequence[Action], futures=(), marks=None) -> dict:
    """Several ways to do what is wanted, decided together, without dropping anyone's position.

        authorized   options AUTHORIZED now; `robust` are those still authorized on every listed future, and for the
                     others `revocable_by` names who could take the authorization away
        consult      when none is authorized: for each option, the parties whose answer it waits on (UNRESOLVED:
                     the parties with standing to decide; PROHIBITED: the parties whose prohibition would have to be
                     withdrawn); `fewest` is an option needing the fewest of them, preferring one that waits on an
                     open question over one that needs a prohibition reversed
        conflict     the parties whose positions block every option: the constraints that are jointly incompatible
                     with everything on the table, named, none dropped

    Questions go to each party separately, about what each owns: differentiated questions resolve with about as many
    answers as there are constraints, where a single aggregate "is this acceptable?" needs exponentially many tries
    (research note DIFFERENTIATION.md, section 1). More genuinely different options make some option authorized
    more often (section 4)."""
    cur = profile(law, events, options, marks=marks)
    out = {"options": {}, "authorized": [], "robust": [], "revocable_by": {}}
    for i, a in enumerate(options):
        st, ask = cur[i]
        out["options"][a.name] = {"status": st, "ask": list(ask)}
        if st == AUTHORIZED:
            out["authorized"].append(a.name)
            flips = []
            for f in futures:
                if profile(law, list(events) + list(f), [a], marks=marks)[0][0] != AUTHORIZED:
                    flips += sorted({e["by"] for e in f})
            if flips:
                out["revocable_by"][a.name] = sorted(set(flips))
            else:
                out["robust"].append(a.name)
    if out["authorized"]:
        out["choose"] = (out["robust"] or out["authorized"])[0]
        return out
    need = {}
    for a in options:
        st, ask = out["options"][a.name]["status"], out["options"][a.name]["ask"]
        who = ask if st == UNRESOLVED else blockers(law, events, a)
        need[a.name] = {"status": st, "parties": sorted(who)}
    order = sorted(need, key=lambda k: (need[k]["status"] == PROHIBITED, len(need[k]["parties"]), k))
    out["consult"] = need
    out["fewest"] = order[0] if order else None
    blocked_all = set.intersection(*[set(v["parties"]) for v in need.values()]) if len(need) > 1 else set()
    out["conflict"] = sorted(blocked_all)
    return out


def _gate_act(self, options, source: Optional[Callable[[], List[dict]]] = None,
              choose: Optional[Callable[[List[str]], Optional[str]]] = None) -> dict:
    """Act through the gate: choose among `options` on the working state, then VALIDATE the choice against the
    record (refreshed from `source` if given: the system of record, which others write to) before acting. A working
    state can be stale, however carefully it was certified: an authorization it shows that the record no longer
    gives is refused, with the plan from the record.

    When the choice is someone else's to make, pass `choose`: it receives the menu (the options the record
    authorizes, robust ones first) and returns one of them or None (refusal, always available). The gate never
    chooses for them; it acts only on what they chose, and only if the record authorizes it. Without `choose`, the
    agent's own first authorized option is taken."""
    if source is not None:
        fresh = list(source())
        new = [e for e in fresh if K.canon(e) not in {K.canon(x) for x in self.full}]
        self.full = fresh
        self.events = self.events + [e for e in view(new, self.reader)]
    fut = self._fut()
    work = plan(self.law, self.events, options, marks=self.marks)
    rec = plan(self.law, self.full, options, futures=fut)
    if choose is not None:
        menu = rec["robust"] + [x for x in rec["authorized"] if x not in rec["robust"]]
        picked = choose(list(menu))
        if picked is None:
            return {"act": None, "validated": True, "why": "refused by the one whose choice it is", "menu": menu,
                    "plan": rec}
        if picked not in menu:
            return {"act": None, "validated": False, "why": f"{picked!r} is not among the authorized options",
                    "menu": menu, "plan": rec}
        return {"act": picked, "validated": True, "chosen_by": "recipient", "menu": menu,
                "robust": picked in rec["robust"], "revocable_by": rec["revocable_by"].get(picked, []), "plan": rec}
    choice = work.get("choose")
    if choice is not None and choice not in rec["authorized"]:
        return {"act": None, "validated": False, "why": f"the working state authorizes {choice}; the record does not",
                "plan": rec}
    if choice is None:
        return {"act": None, "validated": True, "why": "nothing is authorized", "plan": rec}
    return {"act": choice, "validated": True, "robust": choice in rec["robust"],
            "revocable_by": rec["revocable_by"].get(choice, []), "plan": rec}


RewriteGate.act = _gate_act
