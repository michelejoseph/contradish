"""
Standing intentions (contradish.intent/1, docs/INTENT.md): what you want keeps working while you are away, and
comes back to you for what only you can do.

A person doesn't have to be present for most of the work an intention needs: finding options, getting quotes,
running small trials. They do have to be present for three things: settling what is genuinely undecided, revising
what they want, and answering for what was done. A standing intention is a signed record that lets agents work on
everything else, continuously, and brings those three back.

An intention, signed by its owner:
  want         what they want, in their words
  scope        the area it covers ("procurement/suppliers"); actions outside it are not covered
  pursued_by   the agents that may work on it
  authorizes   what those agents may do without asking: [{"kind": "trial_order", "max_amount": 500}, ...];
               a kind may carry "irreversible": true only if the owner explicitly allows irreversible steps of it
  reserve      kinds that always come back to the owner, whatever else it says ("sign_contract")
  basis        the facts it rests on ({"current_supplier": "acme"}): if one changes, the intention is rechecked
  reaffirm_days  how long it stays fresh without the owner saying it still holds
  expires      a hard end
Later records, each signed by the owner: reaffirm (it still holds), revoke, and a new intent that replaces an old one.

For each action an agent proposes ({id, intent, agent, kind, scope, amount, irreversible, at}), given the facts known
at the time:
  GO     the intention is valid and fresh, the agent pursues it, and the action is authorized within its limits. The
         owner is named as responsible for it
  BRING  it is within the intention's scope, but needs the owner: not authorized, over a limit, irreversible without
         explicit permission, or a reserved kind. It comes back with what the agent prepared
  STALE  the intention has gone without reaffirmation too long, or a fact it rests on has changed: nothing proceeds
         until the owner reaffirms or revises it. The changed facts are named
  NO     no valid intention covers it: unknown, wrongly signed, revoked, replaced, expired, outside its scope, or the
         agent is not one that pursues it

Intentions prepare; they do not decide what is undecided. The leverage is that when the owner comes back, the options
are found, priced and lined up.
"""
from __future__ import annotations

import datetime
import hashlib
import json
from typing import Optional

from contradish import ed25519

SCHEMA = "contradish.intent/1"
CERT = "contradish.intent_cert/1"
PREFIX = b"contradish.intent/1\n"
_VERIFIED: dict = {}


def canon(x) -> bytes:
    return json.dumps(x, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")


def body(r: dict) -> dict:
    return {k: v for k, v in r.items() if k != "sig"}


def ref(r: dict) -> str:
    return hashlib.sha256(canon(body(r))).hexdigest()


def pub(seed: bytes) -> str:
    return ed25519.public_key(seed).hex()


def seed_for(name: str, salt: str = "demo") -> bytes:
    """A deterministic key for demos and tests. Real owners make their own (contradish responsibility keygen)."""
    return hashlib.sha256(f"contradish.intent {salt} {name}".encode()).digest()


def sign(r: dict, seed: bytes) -> dict:
    return dict(body(r), sig=ed25519.sign(seed, PREFIX + canon(body(r))).hex())


def signed_by(r: dict, key) -> bool:
    sig = r.get("sig")
    if not isinstance(key, str) or not isinstance(sig, str):
        return False
    msg = PREFIX + canon(body(r))
    k = (key, sig, hashlib.sha256(msg).digest())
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


def day(t: str) -> datetime.date:
    return datetime.date.fromisoformat(str(t)[:10])


# ─────────────────────────────────────────────────────────────────────────────
# Records
# ─────────────────────────────────────────────────────────────────────────────

def intent(id: str, owner: str, seed: bytes, want: str, scope: str, pursued_by: list, authorizes: list,
           reserve: Optional[list] = None, basis: Optional[dict] = None, reaffirm_days: int = 30,
           expires: Optional[str] = None, at: str = "2026-01-01", replaces: Optional[str] = None) -> dict:
    r = {"schema": SCHEMA, "type": "intent", "id": id, "owner": owner, "key": pub(seed), "want": want,
         "scope": scope, "pursued_by": sorted(pursued_by), "authorizes": authorizes, "reserve": sorted(reserve or []),
         "basis": basis or {}, "reaffirm_days": reaffirm_days, "at": at}
    if expires:
        r["expires"] = expires
    if replaces:
        r["replaces"] = replaces
    return sign(r, seed)


def reaffirm(it: dict, at: str, seed: bytes) -> dict:
    return sign({"schema": SCHEMA, "type": "reaffirm", "intent": it["id"], "of": ref(it), "at": at}, seed)


def revoke(it: dict, at: str, seed: bytes) -> dict:
    return sign({"schema": SCHEMA, "type": "revoke", "intent": it["id"], "of": ref(it), "at": at}, seed)


# ─────────────────────────────────────────────────────────────────────────────
# Evaluating proposed actions
# ─────────────────────────────────────────────────────────────────────────────

def _valid_intents(records: list) -> tuple:
    """{intent id: record} for intents signed by the key they name, and those set aside."""
    out, dropped = {}, []
    for r in sorted((r for r in records if r.get("type") == "intent"), key=lambda r: (str(r.get("at")), ref(r))):
        ok = all(isinstance(r.get(f), str) and r.get(f) for f in ("id", "owner", "key", "scope", "at")) and \
            isinstance(r.get("authorizes"), list) and isinstance(r.get("pursued_by"), list) and \
            isinstance(r.get("reaffirm_days"), int) and r["reaffirm_days"] > 0
        if not ok:
            dropped.append({"intent": r.get("id"), "why": "malformed intention"})
        elif not signed_by(r, r["key"]):
            dropped.append({"intent": r.get("id"), "why": "not signed by the key it names"})
        elif r["id"] in out and out[r["id"]]["key"] != r["key"]:
            dropped.append({"intent": r["id"], "why": "two intentions with this id from different keys"})
            out[r["id"]] = None
        elif out.get(r["id"], 0) is None:
            continue
        else:
            out.setdefault(r["id"], r)
            if ref(out[r["id"]]) != ref(r):
                dropped.append({"intent": r["id"], "why": "a second intention reuses this id; the first stands"})
    return {k: v for k, v in out.items() if v is not None}, dropped


def status_at(records: list, intent_id: str, at: str) -> dict:
    """The intention's standing at time AT: valid, revoked, replaced, expired, lapsed, or unknown."""
    its, _ = _valid_intents(records)
    it = its.get(intent_id)
    if it is None:
        return {"state": "unknown"}
    rid = ref(it)
    t = day(at)
    for r in records:
        if r.get("type") == "revoke" and r.get("of") == rid and signed_by(r, it["key"]) and day(r["at"]) <= t:
            return {"state": "revoked", "intent": it, "when": r["at"]}
    for other in its.values():
        if other.get("replaces") == intent_id and other["key"] == it["key"] and day(other["at"]) <= t:
            return {"state": "replaced", "intent": it, "by": other["id"], "when": other["at"]}
    if t < day(it["at"]):
        return {"state": "not yet", "intent": it}
    if it.get("expires") and t > day(it["expires"]):
        return {"state": "expired", "intent": it, "when": it["expires"]}
    last = day(it["at"])
    for r in records:
        if r.get("type") == "reaffirm" and r.get("of") == rid and signed_by(r, it["key"]) and day(r["at"]) <= t:
            last = max(last, day(r["at"]))
    fresh_until = last + datetime.timedelta(days=it["reaffirm_days"])
    if t > fresh_until:
        return {"state": "lapsed", "intent": it, "last": last.isoformat(), "fresh_until": fresh_until.isoformat()}
    return {"state": "valid", "intent": it, "last": last.isoformat(), "fresh_until": fresh_until.isoformat()}


def evaluate(records: list, actions: list, facts: Optional[dict] = None) -> dict:
    """Every proposed action: GO, BRING, STALE or NO, with why and who is responsible."""
    facts = facts or {}
    ids = [a.get("id") for a in actions]
    if None in ids or len(set(map(str, ids))) != len(ids):
        raise ValueError("every proposed action needs a unique id")
    _, dropped = _valid_intents(records)
    results = []
    for a in sorted(actions, key=lambda a: (str(a.get("at")), str(a.get("id")))):
        r = {"action": a.get("id"), "agent": a.get("agent"), "intent": a.get("intent"), "kind": a.get("kind")}
        try:
            stt = status_at(records, a.get("intent"), a.get("at"))
        except (TypeError, ValueError):
            stt = {"state": "unknown"}
        it = stt.get("intent")
        if stt["state"] in ("unknown", "revoked", "replaced", "expired", "not yet"):
            why = {"unknown": "no validly signed intention has this id",
                   "revoked": f"its owner revoked it on {stt.get('when')}",
                   "replaced": f"its owner replaced it with {stt.get('by')} on {stt.get('when')}",
                   "expired": f"it expired on {stt.get('when')}",
                   "not yet": "it was signed after this action"}[stt["state"]]
            r.update(verdict="NO", why=why)
            results.append(r)
            continue
        r["owner"] = it["owner"]
        if not covers(it["scope"], str(a.get("scope") or it["scope"])):
            r.update(verdict="NO", why=f"{a.get('scope')} is outside what it covers ({it['scope']})")
        elif a.get("agent") not in it["pursued_by"]:
            r.update(verdict="NO", why=f"{a.get('agent')} is not one of the agents pursuing it")
        else:
            changed = sorted(k for k, v in it["basis"].items() if k in facts and canon(facts[k]) != canon(v))
            if stt["state"] == "lapsed" or changed:
                why = []
                if stt["state"] == "lapsed":
                    why.append(f"{it['owner']} last said it still holds on {stt['last']}, and it was fresh until "
                               f"{stt['fresh_until']}")
                if changed:
                    why.append("it rested on " + ", ".join(f"{k} = {json.dumps(it['basis'][k])}" for k in changed)
                               + ", which " + ("has" if len(changed) == 1 else "have") + " changed to "
                               + ", ".join(json.dumps(facts[k]) for k in changed))
                r.update(verdict="STALE", why="; ".join(why), changed=changed, ask=it["owner"])
            else:
                grant = next((g for g in it["authorizes"] if g.get("kind") == a.get("kind")), None)
                reasons = []
                if a.get("kind") in it["reserve"]:
                    reasons.append(f"{a.get('kind')} is reserved for {it['owner']}")
                elif grant is None:
                    reasons.append(f"{a.get('kind')} is not something it authorizes")
                else:
                    if "max_amount" in grant and float(a.get("amount") or 0) > float(grant["max_amount"]):
                        reasons.append(f"{a.get('amount')} is over the {grant['max_amount']} it allows")
                    if a.get("irreversible") and not grant.get("irreversible"):
                        reasons.append("it cannot be undone, and irreversible steps of this kind were not authorized")
                if reasons:
                    r.update(verdict="BRING", why="; ".join(reasons), ask=it["owner"],
                             prepared=a.get("prepared") or a.get("summary"))
                else:
                    r.update(verdict="GO", why=f"authorized by {it['owner']} ({a.get('kind')}"
                                               + (f", up to {grant['max_amount']}" if "max_amount" in grant else "")
                                               + f"); fresh until {stt['fresh_until']}",
                             responsible=it["owner"])
        results.append(r)
    counts = {v: sum(1 for x in results if x["verdict"] == v) for v in ("GO", "BRING", "STALE", "NO")}
    return {"schema": SCHEMA, "results": results, "counts": counts, "set_aside": dropped}


def certify(records: list, actions: list, facts: Optional[dict] = None) -> dict:
    out = {"schema": CERT, "records": records, "actions": actions, "facts": facts or {},
           "result": evaluate(records, actions, facts)}
    out["digest"] = hashlib.sha256(canon({k: v for k, v in out.items() if k != "digest"})).hexdigest()
    return out


def render(res: dict) -> str:
    c = res["counts"]
    L = [f"{sum(c.values())} proposed actions: " + ", ".join(f"{n} {k.lower()}" for k, n in c.items() if n)]
    for r in res["results"]:
        tail = f" Responsible: {r['responsible']}." if r.get("responsible") else ""
        prep = f" Prepared: {r['prepared']}." if r.get("prepared") else ""
        L.append(f"  {r['verdict']:<6} {r['action']} ({r['agent']}, {r['kind']}): {r['why']}.{prep}{tail}")
    for d in res["set_aside"]:
        L.append(f"  set aside: intention {d['intent']}: {d['why']}")
    return "\n".join(L)


# ─────────────────────────────────────────────────────────────────────────────
# The demo
# ─────────────────────────────────────────────────────────────────────────────

def demo_world() -> dict:
    maya = seed_for("maya")
    sup = intent("cheaper-supplier", "maya", maya, "A supplier for the K-series parts under $10 a unit, delivering "
                 "within two weeks", "procurement/suppliers", ["agent-procure"],
                 [{"kind": "get_quote"}, {"kind": "trial_order", "max_amount": 500}],
                 reserve=["sign_contract"], basis={"current_supplier": "acme"}, reaffirm_days=30,
                 expires="2027-06-30", at="2026-11-01")
    office = intent("office-space", "maya", maya, "Office space for the team, near the train", "facilities/office",
                    ["agent-ops"], [{"kind": "book_viewing"}, {"kind": "get_quote"}],
                    reserve=["sign_lease"], basis={"team_size": 12}, reaffirm_days=60, at="2026-11-01")
    events = intent("conference", "maya", maya, "A booth at the March conference", "marketing/events",
                    ["agent-events"], [{"kind": "get_quote"}], at="2026-11-01")
    records = [sup, office, events, reaffirm(sup, "2026-11-20", maya), revoke(events, "2026-11-15", maya)]
    actions = [
        {"id": "quote-brightline", "intent": "cheaper-supplier", "agent": "agent-procure", "kind": "get_quote",
         "scope": "procurement/suppliers", "at": "2026-11-21"},
        {"id": "trial-300", "intent": "cheaper-supplier", "agent": "agent-procure", "kind": "trial_order",
         "amount": 300, "scope": "procurement/suppliers", "at": "2026-11-22"},
        {"id": "trial-800", "intent": "cheaper-supplier", "agent": "agent-procure", "kind": "trial_order",
         "amount": 800, "scope": "procurement/suppliers", "at": "2026-11-22",
         "prepared": "Brightline, $8.90 a unit, 10-day delivery, 1,000-unit minimum"},
        {"id": "sign-brightline", "intent": "cheaper-supplier", "agent": "agent-procure", "kind": "sign_contract",
         "irreversible": True, "scope": "procurement/suppliers", "at": "2026-11-23",
         "prepared": "Brightline two-year contract at $8.90"},
        {"id": "marketing-quote", "intent": "cheaper-supplier", "agent": "agent-marketing", "kind": "get_quote",
         "scope": "procurement/suppliers", "at": "2026-11-23"},
        {"id": "quote-in-january", "intent": "cheaper-supplier", "agent": "agent-procure", "kind": "get_quote",
         "scope": "procurement/suppliers", "at": "2027-01-05"},
        {"id": "view-loft", "intent": "office-space", "agent": "agent-ops", "kind": "book_viewing",
         "scope": "facilities/office", "at": "2026-11-25"},
        {"id": "booth-quote", "intent": "conference", "agent": "agent-events", "kind": "get_quote",
         "scope": "marketing/events", "at": "2026-11-25"},
    ]
    return {"records": records, "actions": actions, "facts": {"team_size": 20, "current_supplier": "acme"}}


def demo() -> str:
    w = demo_world()
    res = evaluate(w["records"], w["actions"], w["facts"])
    return "\n".join([
        "contradish intent: what you want keeps working while you are away",
        "",
        "  Maya signs three intentions: a cheaper supplier (quotes and trial orders up to $500 without her; contracts",
        "  always come back), office space (her team was 12 when she signed it), and a conference booth, which she",
        "  revokes. She reaffirms the supplier intention on Nov 20. Agents work on them while she is away.",
        "",
        render(res),
        "",
        "  The quote and the $300 trial happen without her, in her name. The $800 trial and the contract come back",
        "  to her with the option already found. By January the supplier intention has gone a month without her",
        "  saying it still holds, and the office search rested on a team of 12 that is now 20: both stop and ask.",
    ])


# ─────────────────────────────────────────────────────────────────────────────
# Properties on random worlds
# ─────────────────────────────────────────────────────────────────────────────

def random_world(rng) -> dict:
    owners = ["o1", "o2"]
    S = {o: seed_for(o, "theory") for o in owners + ["mallory"]}
    agents = ["g1", "g2", "g3"]
    kinds = ["quote", "trial", "buy", "sign"]
    days = [f"2026-{m:02d}-{d:02d}" for m in (10, 11, 12) for d in (1, 8, 15, 22)]
    recs, its = [], []
    for i in range(rng.randint(1, 3)):
        o = rng.choice(owners)
        auth = [{"kind": k, **({"max_amount": rng.choice([100, 500])} if rng.random() < 0.5 else {}),
                 **({"irreversible": True} if rng.random() < 0.2 else {})} for k in rng.sample(kinds, rng.randint(1, 3))]
        it = intent(f"i{i}", o, S[o], "want", rng.choice(["a", "a/x", "b"]), rng.sample(agents, rng.randint(1, 2)),
                    auth, reserve=[k for k in kinds if rng.random() < 0.2], basis={"f": rng.choice([1, 2])}
                    if rng.random() < 0.5 else {}, reaffirm_days=rng.choice([20, 40]),
                    expires=rng.choice([None, "2026-12-10"]), at=rng.choice(days[:4]))
        its.append((it, o))
        recs.append(it)
    for it, o in its:
        if rng.random() < 0.5:
            recs.append(reaffirm(it, rng.choice(days), S[o]))
        if rng.random() < 0.15:
            recs.append(revoke(it, rng.choice(days), S[o]))
        if rng.random() < 0.15:
            recs.append(reaffirm(it, rng.choice(days), S["mallory"]))
    actions = []
    for j in range(rng.randint(2, 7)):
        it = rng.choice(its)[0] if rng.random() < 0.9 else {"id": "nope", "pursued_by": agents, "scope": "a",
                                                             "authorizes": [{"kind": "quote"}], "at": days[0]}
        g = rng.choice(it["authorizes"]) if rng.random() < 0.7 else {"kind": rng.choice(kinds)}
        actions.append({"id": f"a{j}", "intent": it["id"],
                        "agent": rng.choice(it["pursued_by"]) if rng.random() < 0.8 else rng.choice(agents),
                        "kind": g["kind"], "scope": it["scope"] if rng.random() < 0.8 else rng.choice(["a/x/1", "b"]),
                        "amount": rng.choice([50, 300, 900]), "irreversible": rng.random() < 0.25,
                        "at": rng.choice([d for d in days if d >= it["at"]][:4] or days)})
    return {"records": recs, "actions": actions, "facts": {"f": rng.choice([1, 2])}, "seeds": S, "its": its}


def theory(n: int = 600, seed: int = 0) -> dict:
    """On N random worlds:
      P1 arrival order: shuffling the records and the actions changes no verdict
      P2 the person keeps what is theirs: every GO is an authorized kind within its limits, not reserved, and not
         irreversible unless irreversible steps of that kind were explicitly authorized
      P3 freshness: every GO falls within the intention's validity: signed, not revoked, replaced or expired,
         reaffirmed within its window, its basis unchanged, by an agent that pursues it, inside its scope
      P4 reaffirmation: the owner's reaffirmation on the action's date turns a STALE that was only a lapse into
         something else; a reaffirmation signed by anyone else changes nothing
      P5 forgery: changing any field of a signed record without re-signing has the same effect as deleting it
      P6 responsibility: every GO names the intention's owner as responsible"""
    import random
    rng = random.Random(seed)
    fails, checks, seen = [], {f"P{i}": 0 for i in range(1, 7)}, {}
    sig = lambda res: canon([(r["action"], r["verdict"]) for r in res["results"]]).decode()
    for k in range(n):
        w = random_world(rng)
        R, A, Fa = w["records"], w["actions"], w["facts"]
        res = evaluate(R, A, Fa)
        for r in res["results"]:
            seen[r["verdict"]] = seen.get(r["verdict"], 0) + 1
        checks["P1"] += 1
        r2, a2 = list(R), list(A)
        rng.shuffle(r2)
        rng.shuffle(a2)
        if sig(evaluate(r2, a2, Fa)) != sig(res):
            fails.append(("P1", k))
        by = {a["id"]: a for a in A}
        for r in res["results"]:
            if r["verdict"] != "GO":
                continue
            a = by[r["action"]]
            stt = status_at(R, a["intent"], a["at"])
            it = stt.get("intent")
            checks["P2"] += 1
            g = next((x for x in it["authorizes"] if x["kind"] == a["kind"]), None) if it else None
            if not g or a["kind"] in it["reserve"] or ("max_amount" in g and a["amount"] > g["max_amount"]) or \
                    (a["irreversible"] and not g.get("irreversible")):
                fails.append(("P2", k, a["id"]))
            checks["P3"] += 1
            if stt["state"] != "valid" or a["agent"] not in it["pursued_by"] or not covers(it["scope"], a["scope"]) or \
                    any(kk in Fa and Fa[kk] != v for kk, v in it["basis"].items()):
                fails.append(("P3", k, a["id"]))
            checks["P6"] += 1
            if r.get("responsible") != it["owner"]:
                fails.append(("P6", k, a["id"]))
        for r in res["results"]:
            if r["verdict"] != "STALE" or r.get("changed"):
                continue
            a = by[r["action"]]
            it, o = next((x, oo) for x, oo in w["its"] if x["id"] == a["intent"])
            checks["P4"] += 1
            good = evaluate(R + [reaffirm(it, a["at"], w["seeds"][o])], [a], Fa)["results"][0]["verdict"]
            bad = evaluate(R + [reaffirm(it, a["at"], w["seeds"]["mallory"])], [a], Fa)["results"][0]["verdict"]
            if good == "STALE" or bad != "STALE":
                fails.append(("P4", k, a["id"]))
        i = rng.randrange(len(R))
        t = R[i]
        fld = rng.choice([f for f in body(t) if f not in ("schema", "type", "key")])
        forged = dict(t)
        forged[fld] = (forged[fld] + "x") if isinstance(forged[fld], str) else (
            forged[fld] + 1 if isinstance(forged[fld], int) else ["zz"])
        checks["P5"] += 1
        if sig(evaluate(R[:i] + [forged] + R[i + 1:], A, Fa)) != sig(evaluate(R[:i] + R[i + 1:], A, Fa)):
            fails.append(("P5", k, t.get("type"), fld))
    return {"verdict": "HOLDS" if not fails else "FAILS", "checks": checks, "verdicts": seen, "failures": fails[:10]}
