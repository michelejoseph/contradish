"""
Responsibility, conserved (contradish.responsibility/1, docs/RESPONSIBILITY.md).

Intelligence is becoming abundant; responsibility is not. When an agent acts, someone has to answer for it, and
today nobody can prove who: responsibility disappears into "the agent decided", or lands on whoever is nearest.
This keeps a signed record of who is responsible for what, and for every decision an agent or a person took, names
the people accountable for it, with the chain that makes them so. Anyone can re-derive it from the signatures.

One rule: responsibility is conserved. It can be transferred, but never created, split away or dropped.

  no orphans        every decision names people. An agent is never the last name on the record: it cannot be
                    held responsible, so it cannot hold responsibility
  acceptance        delegating authority moves no responsibility. Responsibility moves only when the person
                    receiving it signs that they accept it; an offer nobody accepted changes nothing
  no laundering     passing a decision through agents (or agents of agents) never sheds responsibility: it stays
                    with whoever holds the scope, however long the chain of delegation
  deployment        whoever deploys an agent co-signs its entry, and answers for whatever it does outside the
                    authority it was delegated

Records, each signed (Ed25519) by the party it binds:
  member     {name, key, kind: person|agent, operator}       the organization's root key; an agent's entry also
                                                              its operator's (who deploys it and answers for it)
  assign     {scope, holders, at}                             the root: these people hold this scope
  transfer   {scope, from, to, at}                            from, a holder: an offer
  accept     {transfer, at}                                   to, a person: only now does responsibility move
  delegate   {scope, from, to, at}                            from, a holder or delegate: authority to act only
  decision   {id, scope, actor, action, at, basis}            the actor; basis may name a contradish certificate

Scopes are paths: "claims" covers "claims/auto" and "claims/auto/eu".

For each decision:
  ACCOUNTABLE   the actor held the scope or was delegated it by a chain from a holder: the holders answer
  OUTSIDE       the actor acted without authority over the scope: an agent's operator answers (a person acting
                outside their scope answers themselves); the scope's holders are named too
  ORPHANED      no person can be named: the actor is not a known member, or is an agent with no valid operator.
                This is the failure the record exists to catch
  MISRECORDED   the decision's signature does not check, or its fields are malformed
"""
from __future__ import annotations

import hashlib
import json
from typing import Optional

from contradish import ed25519

SCHEMA = "contradish.responsibility/1"
CERT = "contradish.responsibility_cert/1"
PREFIX = b"contradish.responsibility/1\n"
TYPES = ("member", "assign", "transfer", "accept", "delegate", "decision")


def canon(x) -> bytes:
    return json.dumps(x, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")


def body(r: dict) -> dict:
    return {k: v for k, v in r.items() if k != "sigs"}


def ref(r: dict) -> str:
    return hashlib.sha256(canon(body(r))).hexdigest()


def pub(seed: bytes) -> str:
    return ed25519.public_key(seed).hex()


def load_key(path: str) -> bytes:
    """The private signing key written by `contradish responsibility keygen NAME --out PATH`."""
    with open(path, encoding="utf-8") as f:
        return bytes.fromhex(json.load(f)["seed"])


def seed_for(name: str, salt: str = "demo") -> bytes:
    """A deterministic key for demos and tests. Real parties generate their own (ed25519.generate_seed)."""
    return hashlib.sha256(f"contradish.responsibility {salt} {name}".encode()).digest()


def sign(r: dict, *seeds: bytes) -> dict:
    sigs = dict(r.get("sigs") or {})
    msg = PREFIX + canon(body(r))
    for s in seeds:
        sigs[pub(s)] = ed25519.sign(s, msg).hex()
    return dict(body(r), sigs=sigs)


_VERIFIED: dict = {}


def signed_by(r: dict, key: str) -> bool:
    sig = (r.get("sigs") or {}).get(key)
    if not isinstance(key, str) or not isinstance(sig, str):
        return False
    msg = PREFIX + canon(body(r))
    k = (key, sig, hashlib.sha256(msg).digest())        # a signature check is slow in pure Python: each is done once
    if k not in _VERIFIED:
        try:
            _VERIFIED[k] = ed25519.verify(bytes.fromhex(key), msg, bytes.fromhex(sig))
        except ValueError:
            _VERIFIED[k] = False
        if len(_VERIFIED) > 200000:
            _VERIFIED.clear()
    return _VERIFIED[k]


def covers(scope: str, inner: str) -> bool:
    return inner == scope or inner.startswith(scope + "/")


# ─────────────────────────────────────────────────────────────────────────────
# Building records
# ─────────────────────────────────────────────────────────────────────────────

def member(name: str, key: str, kind: str, root_seed: bytes, operator: Optional[str] = None,
           operator_seed: Optional[bytes] = None, at: str = "2026-01-01") -> dict:
    r = {"schema": SCHEMA, "type": "member", "name": name, "key": key, "kind": kind, "at": at}
    if kind == "agent":
        r["operator"] = operator
        return sign(r, root_seed, operator_seed)
    return sign(r, root_seed)


def assign(scope: str, holders: list, at: str, root_seed: bytes) -> dict:
    return sign({"schema": SCHEMA, "type": "assign", "scope": scope, "holders": sorted(holders), "at": at}, root_seed)


def transfer(scope: str, frm: str, to: str, at: str, seed: bytes) -> dict:
    return sign({"schema": SCHEMA, "type": "transfer", "scope": scope, "from": frm, "to": to, "at": at}, seed)


def accept(tr: dict, at: str, seed: bytes) -> dict:
    return sign({"schema": SCHEMA, "type": "accept", "transfer": ref(tr), "at": at}, seed)


def delegate(scope: str, frm: str, to: str, at: str, seed: bytes) -> dict:
    return sign({"schema": SCHEMA, "type": "delegate", "scope": scope, "from": frm, "to": to, "at": at}, seed)


def decision(id: str, scope: str, actor: str, action: str, at: str, seed: bytes, basis: Optional[str] = None) -> dict:
    r = {"schema": SCHEMA, "type": "decision", "id": id, "scope": scope, "actor": actor, "action": action, "at": at}
    if basis:
        r["basis"] = basis
    return sign(r, seed)


# ─────────────────────────────────────────────────────────────────────────────
# Deriving who is responsible
# ─────────────────────────────────────────────────────────────────────────────

def _str(*xs) -> bool:
    return all(isinstance(x, str) and x for x in xs)


def directory(root: str, records: list) -> tuple:
    """{name: {"key", "kind", "operator"}} from member records, and the records set aside with the reason."""
    out, dropped, seen = {}, [], {}
    mem = sorted((r for r in records if r.get("type") == "member"), key=lambda r: (str(r.get("at")), ref(r)))
    persons = {}
    for r in mem:
        if not (_str(r.get("name"), r.get("key"), r.get("at")) and r.get("kind") in ("person", "agent")):
            dropped.append((r, "malformed member"))
        elif not signed_by(r, root):
            dropped.append((r, "not signed by the organization's root key"))
        elif r["kind"] == "person":
            seen.setdefault(r["name"], set()).add(r["key"])
            persons[r["name"]] = r["key"]
    for name, keys in seen.items():
        if len(keys) == 1:
            out[name] = {"key": next(iter(keys)), "kind": "person", "operator": None}
    for r in mem:
        if r.get("kind") != "agent" or not _str(r.get("name"), r.get("key")) or not signed_by(r, root):
            continue
        op = r.get("operator")
        if not (op in out and out[op]["kind"] == "person" and signed_by(r, out[op]["key"])):
            dropped.append((r, f"agent {r['name']}: not co-signed by a person who deploys it"))
            continue
        if r["name"] in out and (out[r["name"]]["key"] != r["key"] or out[r["name"]]["kind"] != "agent"):
            dropped.append((r, f"{r['name']}: two different member entries"))
            out.pop(r["name"], None)
            continue
        out[r["name"]] = {"key": r["key"], "kind": "agent", "operator": op}
    for name, keys in seen.items():
        if len(keys) > 1:
            for r in mem:
                if r.get("name") == name:
                    dropped.append((r, f"{name}: two different keys"))
    return out, dropped


def _timeline(root: str, records: list, dirc: dict) -> tuple:
    """The events that change who holds or may act on what, in time order, and what was set aside."""
    by_ref = {ref(r): r for r in records if isinstance(r, dict)}
    accepts = {}
    events, dropped, pending = [], [], []
    for r in records:
        if r.get("type") == "accept":
            tr = by_ref.get(r.get("transfer"))
            if not (tr and tr.get("type") == "transfer" and _str(r.get("at"))):
                dropped.append((r, "accepts no known transfer"))
                continue
            to = dirc.get(tr.get("to"))
            if not to or not signed_by(r, to["key"]):
                dropped.append((r, "not signed by the person the transfer names"))
            elif to["kind"] != "person":
                dropped.append((r, f"{tr.get('to')} is an agent: an agent cannot accept responsibility"))
            elif str(r["at"]) < str(tr.get("at")):
                dropped.append((r, "accepted before it was offered"))
            else:
                accepts.setdefault(ref(tr), []).append(r)
    for r in records:
        t = r.get("type")
        if t == "assign":
            if not (_str(r.get("scope"), r.get("at")) and isinstance(r.get("holders"), list) and r["holders"]):
                dropped.append((r, "malformed assignment"))
            elif not signed_by(r, root):
                dropped.append((r, "not signed by the organization's root key"))
            elif any(dirc.get(h, {}).get("kind") != "person" for h in r["holders"]):
                dropped.append((r, "names a holder who is not a known person"))
            else:
                events.append((str(r["at"]), 0, ref(r), "assign", r))
        elif t in ("transfer", "delegate"):
            frm = dirc.get(r.get("from"))
            if not (_str(r.get("scope"), r.get("from"), r.get("to"), r.get("at"))):
                dropped.append((r, f"malformed {t}"))
            elif not frm or not signed_by(r, frm["key"]):
                dropped.append((r, f"not signed by {r.get('from')}"))
            elif r["to"] not in dirc:
                dropped.append((r, f"{r['to']} is not a known member"))
            elif t == "delegate":
                events.append((str(r["at"]), 2, ref(r), "delegate", r))
            else:
                acc = sorted(accepts.get(ref(r), []), key=lambda a: (str(a["at"]), ref(a)))
                if not acc:
                    pending.append(r)
                else:
                    events.append((str(acc[0]["at"]), 1, ref(r), "transfer", r))
    events.sort(key=lambda e: e[:3])
    return events, dropped, pending


def _holders(table: dict, scope: str) -> set:
    best = None
    for s in table:
        if covers(s, scope) and (best is None or len(s) > len(best)):
            best = s
    return set(table[best]) if best is not None else set()


def _state_at(events: list, t: str, ignored: list) -> tuple:
    """(holder table, delegations) after every event at or before T."""
    table, dels = {}, []
    for at, _, rid, kind, r in events:
        if at > t:
            break
        if kind == "assign":
            table[r["scope"]] = set(r["holders"])
        elif kind == "transfer":
            cur = _holders(table, r["scope"])
            if r["from"] not in cur:
                if ignored is not None:
                    ignored.append((r, f"{r['from']} did not hold {r['scope']} when it was accepted"))
                continue
            table[r["scope"]] = (cur - {r["from"]}) | {r["to"]}
        else:
            dels.append(r)
    return table, dels


def _authorized(holders: set, dels: list, scope: str) -> dict:
    """Everyone authorized to act on SCOPE, with the delegation that authorized each (None for holders)."""
    auth = {h: None for h in holders}
    changed = True
    while changed:
        changed = False
        for d in dels:
            if d["from"] in auth and d["to"] not in auth and covers(d["scope"], scope):
                auth[d["to"]] = d
                changed = True
    return auth


def _chain(auth: dict, actor: str) -> list:
    out, x = [], actor
    while auth.get(x) is not None:
        d = auth[x]
        out.append({"from": d["from"], "to": d["to"], "scope": d["scope"], "at": d["at"]})
        x = d["from"]
    return list(reversed(out))


def trace(root: str, records: list) -> dict:
    """Who answers for every decision in RECORDS, and why."""
    dirc, dropped = directory(root, records)
    events, dropped2, pending = _timeline(root, records, dirc)
    dropped += dropped2
    ignored = []
    _state_at(events, "￿", ignored)
    results = []
    decs = sorted((r for r in records if r.get("type") == "decision"), key=lambda r: (str(r.get("at")), ref(r)))
    for r in decs:
        res = {"decision": r.get("id"), "scope": r.get("scope"), "actor": r.get("actor"), "action": r.get("action"),
               "at": r.get("at")}
        if not _str(r.get("id"), r.get("scope"), r.get("actor"), r.get("at")):
            res.update(verdict="MISRECORDED", why="the decision record is malformed", accountable=[])
            results.append(res)
            continue
        actor = dirc.get(r["actor"])
        if actor is None:
            res.update(verdict="ORPHANED", accountable=[],
                       why=f"{r['actor']} is not a known member: nobody deployed it or answers for it")
            results.append(res)
            continue
        if not signed_by(r, actor["key"]):
            res.update(verdict="MISRECORDED", accountable=[], why=f"not signed by {r['actor']}")
            results.append(res)
            continue
        table, dels = _state_at(events, str(r["at"]), None)
        holders = _holders(table, r["scope"])
        auth = _authorized(holders, dels, r["scope"])
        res["holders"] = sorted(holders)
        if r["actor"] in auth and holders:
            res.update(verdict="ACCOUNTABLE", accountable=sorted(holders), chain=_chain(auth, r["actor"]),
                       why=(f"{' and '.join(sorted(holders))} hold{'s' if len(holders) == 1 else ''} {r['scope']}"
                            + (f"; {r['actor']} acted by delegation" if auth[r["actor"]] is not None else "")))
        else:
            who = actor["operator"] if actor["kind"] == "agent" else r["actor"]
            res.update(verdict="OUTSIDE", accountable=[who],
                       why=(f"{r['actor']} had no authority over {r['scope']}"
                            + (f"; {who} deployed it and answers for it" if actor["kind"] == "agent" else "")
                            + (f" ({' and '.join(sorted(holders))} hold{'s' if len(holders) == 1 else ''} the scope)"
                               if holders else "; nobody has been given this scope")))
        if r.get("basis"):
            res["basis"] = r["basis"]
        results.append(res)
    counts = {v: sum(1 for x in results if x["verdict"] == v) for v in ("ACCOUNTABLE", "OUTSIDE", "ORPHANED",
                                                                         "MISRECORDED")}
    return {"schema": SCHEMA, "results": results, "counts": counts,
            "pending": [{"scope": p["scope"], "from": p["from"], "to": p["to"], "at": p["at"]} for p in
                        sorted(pending, key=lambda p: (str(p["at"]), ref(p)))],
            "set_aside": sorted([{"type": d.get("type"), "why": why} for d, why in dropped + ignored],
                                key=lambda x: (str(x["type"]), x["why"]))}


def holders_at(root: str, records: list, scope: str, at: str) -> list:
    dirc, _ = directory(root, records)
    events, _, _ = _timeline(root, records, dirc)
    table, _ = _state_at(events, at, None)
    return sorted(_holders(table, scope))


def certify(root: str, records: list) -> dict:
    out = {"schema": CERT, "root": root, "records": records, "result": trace(root, records)}
    out["digest"] = hashlib.sha256(canon({k: v for k, v in out.items() if k != "digest"})).hexdigest()
    return out


def render(res: dict) -> str:
    c = res["counts"]
    L = [f"{sum(c.values())} decisions: " + ", ".join(f"{n} {k.lower()}" for k, n in c.items() if n)]
    for r in res["results"]:
        who = " and ".join(r["accountable"]) if r["accountable"] else "nobody"
        L.append(f"  {r['verdict']:<11} {r['decision']} ({r['actor']}, {r['scope']}): {who}. {r['why']}")
        for step in r.get("chain") or []:
            L.append(f"               {step['from']} delegated {step['scope']} to {step['to']} on {step['at']}")
    for p in res["pending"]:
        L.append(f"  pending: {p['from']} offered {p['scope']} to {p['to']} on {p['at']}; not accepted, so it "
                 f"has not moved")
    for s in res["set_aside"]:
        L.append(f"  set aside ({s['type']}): {s['why']}")
    return "\n".join(L)


# ─────────────────────────────────────────────────────────────────────────────
# The demo
# ─────────────────────────────────────────────────────────────────────────────

def demo_world() -> dict:
    S = {n: seed_for(n) for n in ("northwind", "dana", "lee", "sam", "agent-claims", "agent-triage", "agent-x")}
    K_ = {n: pub(s) for n, s in S.items()}
    root = K_["northwind"]
    R = [member("dana", K_["dana"], "person", S["northwind"]),
         member("lee", K_["lee"], "person", S["northwind"]),
         member("sam", K_["sam"], "person", S["northwind"]),
         member("agent-claims", K_["agent-claims"], "agent", S["northwind"], "lee", S["lee"]),
         member("agent-triage", K_["agent-triage"], "agent", S["northwind"], "lee", S["lee"]),
         assign("claims", ["dana"], "2026-11-01", S["northwind"])]
    t_auto = transfer("claims/auto", "dana", "lee", "2026-11-02", S["dana"])
    t_home = transfer("claims/home", "dana", "sam", "2026-11-02", S["dana"])
    t_agent = transfer("claims/auto/glass", "lee", "agent-claims", "2026-11-05", S["lee"])
    R += [t_auto, accept(t_auto, "2026-11-03", S["lee"]), t_home,
          t_agent, accept(t_agent, "2026-11-05", S["agent-claims"]),
          delegate("claims/auto", "lee", "agent-claims", "2026-11-04", S["lee"]),
          delegate("claims/auto", "agent-claims", "agent-triage", "2026-11-06", S["agent-claims"]),
          decision("c-101", "claims/auto", "agent-claims", "pay 1,800", "2026-11-10", S["agent-claims"]),
          decision("c-102", "claims/home", "agent-claims", "pay 4,200", "2026-11-11", S["agent-claims"]),
          decision("c-103", "claims/auto/glass", "agent-triage", "pay 300", "2026-11-12", S["agent-triage"]),
          decision("c-104", "claims/travel", "agent-x", "deny", "2026-11-12", S["agent-x"])]
    return {"root": root, "records": R}


def demo() -> str:
    w = demo_world()
    res = trace(w["root"], w["records"])
    return "\n".join([
        "contradish responsibility: who answers for what an agent did",
        "",
        "  Northwind gives Dana responsibility for claims. Dana hands auto claims to Lee, who accepts, and offers",
        "  home claims to Sam, who never accepts. Lee deploys two agents, delegates auto claims to one, which",
        "  delegates on to the other, and tries to hand glass claims to the agent itself. A fourth agent nobody",
        "  deployed decides a travel claim.",
        "",
        render(res),
        "",
        "  c-101 and c-103 are Lee's, however many agents the decision passed through. c-102 is Lee's too, as the",
        "  person who deployed an agent that acted outside what it was given. Home claims are still Dana's: an offer",
        "  nobody accepted moves nothing, and an agent cannot accept responsibility. c-104 has nobody, and says so.",
    ])


# ─────────────────────────────────────────────────────────────────────────────
# Properties on random worlds
# ─────────────────────────────────────────────────────────────────────────────

def _sig(res: dict) -> str:
    return canon([(r["decision"], r["verdict"], r["accountable"]) for r in res["results"]]).decode()


def random_world(rng) -> dict:
    people = [f"p{i}" for i in range(1, 5)]
    agents = [f"g{i}" for i in range(1, 4)]
    S = {n: seed_for(n, "theory") for n in ["root"] + people + agents + ["stranger"]}
    K_ = {n: pub(s) for n, s in S.items()}
    scopes = ["a", "a/x", "a/y", "a/x/1", "b", "b/z"]
    days = [f"2026-11-{d:02d}" for d in range(1, 21)]
    ops = {}
    R = [member(p, K_[p], "person", S["root"]) for p in people]
    for g in agents:
        if rng.random() < 0.85:
            ops[g] = rng.choice(people)
            R.append(member(g, K_[g], "agent", S["root"], ops[g], S[ops[g]]))
    for _ in range(rng.randint(1, 2)):
        R.append(assign(rng.choice(["a", "b"]), rng.sample(people, rng.randint(1, 2)), rng.choice(days[:5]),
                        S["root"]))
    named = people + list(ops)
    for _ in range(rng.randint(0, 4)):
        f, to = rng.choice(people), rng.choice(people + agents)
        tr = transfer(rng.choice(scopes), f, to, rng.choice(days), S[f])
        R.append(tr)
        if rng.random() < 0.6:
            R.append(accept(tr, max(tr["at"], rng.choice(days)), S[to]))
    for _ in range(rng.randint(0, 5)):
        f = rng.choice(named)
        R.append(delegate(rng.choice(scopes), f, rng.choice(named), rng.choice(days), S[f]))
    for i in range(rng.randint(2, 6)):
        actor = rng.choice(named + ["stranger"])
        R.append(decision(f"d{i}", rng.choice(scopes), actor, "act", rng.choice(days), S[actor]))
    return {"root": K_["root"], "records": R, "seeds": S, "keys": K_, "ops": ops}


def theory(n: int = 300, seed: int = 0) -> dict:
    """On N random worlds:
      P1 arrival order: shuffling the records changes nothing
      P2 no orphans: every decision except ORPHANED or MISRECORDED names at least one person, and never an agent
      P3 acceptance: with every accept removed, who holds what is exactly what the assignments alone give
      P4 conservation: a scope point has holders exactly when an assignment covers it; transfers never empty a
         scope or fill one nobody was given
      P5 no laundering: handing an authorized decision on through one more agent changes nobody's accountability
      P6 forgery: changing any field of a signed record without re-signing has the same effect as deleting it
         (a forged decision is still listed, as MISRECORDED)"""
    import random
    rng = random.Random(seed)
    fails, checks, seen = [], {f"P{i}": 0 for i in range(1, 7)}, {}
    for k in range(n):
        w = random_world(rng)
        root, R, S, K_ = w["root"], w["records"], w["seeds"], w["keys"]
        res = trace(root, R)
        for r in res["results"]:
            seen[r["verdict"]] = seen.get(r["verdict"], 0) + 1
        checks["P1"] += 1
        sh = list(R)
        rng.shuffle(sh)
        if _sig(trace(root, sh)) != _sig(res):
            fails.append(("P1", k))
        dirc, _ = directory(root, R)
        for r in res["results"]:
            if r["verdict"] in ("ORPHANED", "MISRECORDED"):
                continue
            checks["P2"] += 1
            if not r["accountable"] or any(dirc.get(a, {}).get("kind") != "person" for a in r["accountable"]):
                fails.append(("P2", k, r["decision"]))
        no_acc = [r for r in R if r.get("type") != "accept"]
        assigns = [r for r in R if r.get("type") == "assign"]
        base_only = [r for r in R if r.get("type") in ("member", "assign")]
        for sc in ("a", "a/x", "a/x/1", "b/z"):
            for t in ("2026-11-05", "2026-11-12", "2026-11-25"):
                checks["P3"] += 1
                if holders_at(root, no_acc, sc, t) != holders_at(root, base_only, sc, t):
                    fails.append(("P3", k, sc, t))
                checks["P4"] += 1
                covered = any(covers(a["scope"], sc) and a["at"] <= t for a in assigns
                              if all(dirc.get(h, {}).get("kind") == "person" for h in a["holders"]))
                if bool(holders_at(root, R, sc, t)) != covered:
                    fails.append(("P4", k, sc, t))
        for r in res["results"]:
            if r["verdict"] != "ACCOUNTABLE":
                continue
            checks["P5"] += 1
            op = rng.choice([p for p in K_ if p.startswith("p")])
            hop = seed_for(f"hop{k}{r['decision']}", "theory")
            extra = [member(f"hop-{r['decision']}", pub(hop), "agent", S["root"], op, S[op]),
                     delegate(r["scope"], r["actor"], f"hop-{r['decision']}", r["at"], S[r["actor"]]),
                     decision(r["decision"] + "-via", r["scope"], f"hop-{r['decision']}", "act", r["at"], hop)]
            via = trace(root, R + extra)
            v = next(x for x in via["results"] if x["decision"] == r["decision"] + "-via")
            if v["verdict"] != "ACCOUNTABLE" or v["accountable"] != r["accountable"]:
                fails.append(("P5", k, r["decision"]))
        i = rng.randrange(len(R))
        target = R[i]
        fld = rng.choice([f for f in body(target) if f not in ("schema", "type")])
        forged = dict(target)
        forged[fld] = (forged[fld] + "x") if isinstance(forged[fld], str) else ["zz"]
        checks["P6"] += 1
        a = trace(root, R[:i] + [forged] + R[i + 1:])
        b = trace(root, R[:i] + R[i + 1:])
        gone = {target.get("id"), forged.get("id")} if target.get("type") == "decision" else set()
        same = lambda x: [(r["decision"], r["verdict"], r["accountable"]) for r in x["results"]
                          if r["decision"] not in gone]
        if target.get("type") == "decision" and not any(
                r["verdict"] in ("MISRECORDED", "ORPHANED") for r in a["results"] if r["decision"] in gone):
            fails.append(("P6", k, "a forged decision was not reported"))
        if same(a) != same(b):
            fails.append(("P6", k, target.get("type"), fld))
    return {"verdict": "HOLDS" if not fails else "FAILS", "checks": checks, "verdicts": seen, "failures": fails[:10]}
