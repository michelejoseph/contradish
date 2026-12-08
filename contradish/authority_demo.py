"""
contradish/authority_demo.py -- authority objects, composed and checked (contradish authority demo / fuzz).
"""

from __future__ import annotations

import random

from contradish import authority as A
from contradish.cert_log import sha


def _seed(label: str) -> bytes:
    return sha({"authority-demo": label}).encode()[:32]


K = {n: _seed(n) for n in ("acme", "abebe", "chen", "okafor", "agent", "subagent", "attacker")}
P = {n: A.pub(s) for n, s in K.items()}
AT = "2026-12-07T15:00:00+00:00"


def scenarios() -> list:
    usd = lambda m, until=None: {"max": m, "currency": "USD", **({"until": until} if until else {})}  # noqa: E731
    purchase = A.root("purchase", [P["abebe"]], usd(100_000, "2027-12-31"), anchor=K["acme"])
    g1 = A.grant(purchase, P["agent"], "purchase/sensors", usd(50_000, "2027-06-30"), K["abebe"])
    g2 = A.grant(g1, P["subagent"], "purchase/sensors", usd(10_000, "2027-03-31"), K["agent"])
    amp = A.grant(g1, P["subagent"], "purchase/sensors", usd(80_000), K["agent"])
    wide = A.grant(g1, P["subagent"], "purchase", usd(5_000), K["agent"])
    forged = A.grant(purchase, P["agent"], "purchase", usd(100_000), K["attacker"])
    pricing = A.root("pricing", sorted([P["abebe"], P["chen"]]), usd(1_000_000), quorum=1, anchor=K["acme"])
    d_a = A.directive(pricing, "q1-price", "A", K["abebe"])
    d_b = A.directive(pricing, "q1-price", "B", K["chen"])
    d_x = A.directive(pricing, "q1-price", "B", K["attacker"])
    ranked = A.root("pricing", sorted([P["abebe"], P["chen"]]), usd(1_000_000), precedence=[P["abebe"]],
                    anchor=K["acme"])
    r_a = A.directive(ranked, "q1-price", "A", K["abebe"])
    r_b = A.directive(ranked, "q1-price", "B", K["chen"])
    joint = A.root("treasury", sorted([P["abebe"], P["okafor"]]), usd(5_000_000), quorum=2, anchor=K["acme"])
    j_one = A.grant(joint, P["agent"], "treasury/transfer", usd(1_000_000), K["abebe"])
    j_two = A.grant(joint, P["agent"], "treasury/transfer", usd(1_000_000), K["abebe"], K["okafor"])
    rev = A.revoke(g1, K["abebe"])
    jprec = A.root("treasury", sorted([P["abebe"], P["okafor"]]), usd(5_000_000), quorum=2, precedence=[P["abebe"]],
                   anchor=K["acme"])
    j_two_p = A.grant(jprec, P["agent"], "treasury/transfer", usd(1_000_000), K["abebe"], K["okafor"])
    act = lambda who, scope, amt, **kw: {"actor": P[who], "scope": scope, "amount": amt, "currency": "USD",  # noqa: E731
                                         "at": AT, **kw}
    return [
        ("delegation narrows", "the Director grants the agent sensors up to $50k; it passes $10k on to a subagent, "
         "who spends $8k", [purchase, g1, g2], act("subagent", "purchase/sensors", 8_000), "AUTHORIZED"),
        ("no amplification", "the agent tries to pass on $80k, more than its own $50k",
         [purchase, g1, amp], act("subagent", "purchase/sensors", 60_000), "NOT_AUTHORIZED"),
        ("no widening", "the agent tries to pass on all purchasing, wider than its sensors scope",
         [purchase, g1, wide], act("subagent", "purchase/office", 1_000), "NOT_AUTHORIZED"),
        ("a forged grant", "a grant 'from the Director' signed by someone else's key",
         [purchase, forged], act("agent", "purchase", 90_000), "NOT_AUTHORIZED"),
        ("revocation cuts the chain", "the Director revokes the agent's grant; the subagent's grant under it falls too",
         [purchase, g1, g2, rev], act("subagent", "purchase/sensors", 8_000), "NOT_AUTHORIZED"),
        ("equal owners disagree", "the Director and the CFO both own pricing, with no precedence declared, and sign "
         "different choices. The later or more senior voice does not win: nobody does",
         [pricing, d_a, d_b], act("chen", "pricing", 0, decision="q1-price", choice="B"), "CONFLICT"),
        ("an outsider's directive", "someone with no ownership signs 'choose B'; it is ignored",
         [pricing, d_a, d_x], act("abebe", "pricing", 0, decision="q1-price", choice="A"), "AUTHORIZED"),
        ("declared precedence", "the same disagreement, where the root says the Director prevails",
         [ranked, r_a, r_b], act("chen", "pricing", 0, decision="q1-price", choice="A"), "AUTHORIZED"),
        ("joint authority, one signature", "treasury needs both owners; only one signs the agent's grant",
         [joint, j_one], act("agent", "treasury/transfer", 500_000), "NOT_AUTHORIZED"),
        ("joint authority, both signatures", "both owners sign",
         [joint, j_two], act("agent", "treasury/transfer", 500_000), "AUTHORIZED"),
        ("an owner changes their mind", "the Director chose A, took it back, and chose B; the CFO agrees with B",
         [pricing, d_a, A.revoke(d_a, K["abebe"]), A.directive(pricing, "q1-price", "B", K["abebe"]), d_b],
         act("chen", "pricing", 0, decision="q1-price", choice="B"), "AUTHORIZED"),
        ("no taking back for someone else", "an attacker 'revokes' the Director's choice; it still stands, and the "
         "owners are still in conflict",
         [pricing, d_a, d_b, A.revoke(d_a, K["attacker"])], act("chen", "pricing", 0, decision="q1-price",
                                                                    choice="B"), "CONFLICT"),
        ("a dissent decides nothing", "joint treasury decisions need both owners; the Director takes precedence. "
         "She chooses A and the CFO dissents: one vote for A is not a quorum",
         [jprec, A.directive(jprec, "fx", "A", K["abebe"]), A.directive(jprec, "fx", "B", K["okafor"]), j_two_p],
         act("agent", "treasury/transfer", 0, decision="fx", choice="A"), "NOT_AUTHORIZED"),
        ("no time, no authority", "an act that does not say when it happens cannot be checked against any end date",
         [purchase, g1], {k: v for k, v in act("agent", "purchase/sensors", 1_000).items() if k != "at"},
         "NOT_AUTHORIZED"),
    ]


def run() -> list:
    from contradish import authority_check as C
    out = []
    for name, story, sts, act, expect in scenarios():
        a = A.evaluate(sts, act, [P["acme"]])
        b = C.check(sts, act, [P["acme"]])
        out.append({"name": name, "story": story, "expect": expect, "verdict": a["verdict"],
                    "independent": b["verdict"], "reasons": a.get("reasons", [])})
    return out


def render(rows: list) -> str:
    lines = ["contradish authority: authority as an object, valid by its signatures and rules alone", "",
             "Acme's root key anchors every chain. Each verdict comes from contradish.authority and, independently, "
             "authority_check.py (standard library only).", ""]
    for r in rows:
        agree = r["verdict"] == r["independent"] == r["expect"]
        lines.append(f"{r['verdict']:15s}{'' if agree else ' (MISMATCH: ' + r['independent'] + ')'} {r['name']}")
        lines.append(f"               {r['story']}")
        if r["verdict"] != "AUTHORIZED" and r["reasons"]:
            lines.append(f"               {r['reasons'][0]}")
        lines.append("")
    lines.append("No chain grants more than its root; a title or the last word decides nothing; owners in conflict "
                 "get the decision back.\nWhat cannot be typed (does this act fall in this scope?) is a point to "
                 "escalate, not to judge. docs/AUTHORITY.md")
    return "\n".join(lines)


# ----------------------------------------------------------------------------------------------- random worlds

def random_world(rng: random.Random) -> tuple:
    """A small random world, mostly well formed and sometimes not (wrong signer, wider limit, other currency, expiry,
    revocation, outsiders' directives), with an act that often uses one of its chains."""
    people = ["abebe", "chen", "okafor", "agent", "subagent", "attacker"]
    owners_pool = ("abebe", "chen", "okafor")

    def narrower(pl, ps):
        m = pl["max"] if rng.random() < 0.15 else rng.choice([m for m in (1_000, 10_000, 50_000, 100_000, 200_000)
                                                             if m <= pl["max"]] or [pl["max"]])
        if rng.random() < 0.1:
            m = pl["max"] * 2                                   # an attempt to amplify
        d = {"max": m, "currency": pl["currency"] if rng.random() < 0.92 else "EUR"}
        u = pl.get("until")
        if u or rng.random() < 0.3:
            d["until"] = rng.choice([x for x in ("2026-12-01", "2027-06-30", "2027-12-31") if not u or x <= u]
                                    or [u]) if rng.random() < 0.9 else "2028-12-31"
        sc = ps if rng.random() < 0.5 else (ps + "/sensors" if rng.random() < 0.85 else "pricing")
        return d, sc
    sts, roots, grants = [], [], []
    for _ in range(rng.randint(1, 2)):
        owners = sorted(rng.sample([P[p] for p in owners_pool], rng.randint(1, 3)))
        prec = rng.sample(owners, rng.randint(1, len(owners))) if rng.random() < 0.5 else []
        lim = {"max": rng.choice([50_000, 100_000, 200_000]), "currency": "USD"}
        if rng.random() < 0.4:                                  # ends near the act's time, in several offsets
            lim["until"] = rng.choice(["2026-12-01", "2027-12-31", "2026-12-07T14:00:00-07:00",
                                       "2026-12-07T10:00:00+00:00", "2026-12-08T01:00:00+09:00"])
        r = A.root(rng.choice(["purchase", "pricing"]), owners, lim,
                   quorum=1 if rng.random() < 0.5 else rng.randint(1, len(owners)), precedence=prec,
                   anchor=K["acme"] if rng.random() < 0.93 else K["attacker"])
        roots.append(r)
        sts.append(r)
    names = {P[n]: n for n in K}
    for _ in range(rng.randint(0, 4)):
        parent = rng.choice(roots + grants)
        if parent["type"] == "root":
            right = [K[names[o]] for o in parent["owners"]]
            signers = rng.sample(right, min(len(right), parent["quorum"] + rng.randint(0, 1)))
        else:
            signers = [K[names[parent["to"]]]]
        if rng.random() < 0.12:
            signers = [K[rng.choice(people)]]                   # possibly the wrong key
        lim, sc = narrower(parent["limits"], parent["scope"])
        g = A.grant(parent, P[rng.choice(["agent", "subagent", "chen", "attacker"])], sc, lim, *signers)
        grants.append(g)
        sts.append(g)
    for _ in range(rng.randint(0, 4)):
        r = rng.choice(roots)
        who = [K[names[o]] for o in r["owners"]] + [K["attacker"]]
        sts.append(A.directive(r, "d1", rng.choice(["A", "B"]), *rng.sample(who, rng.randint(1, min(2, len(who))))))
    if rng.random() < 0.25:
        t = rng.choice(roots + grants)
        sts.append(A.revoke(t, *[K[p] for p in rng.sample(list(K), 2)]))
    dirs = [s for s in sts if s["type"] == "directive"]
    if dirs and rng.random() < 0.3:                             # an owner (or someone else) takes a directive back
        d = rng.choice(dirs)
        sts.append(A.revoke(d, K[rng.choice(list(K))]))
    if dirs and rng.random() < 0.3:                             # ... and an owner changes their mind
        r = rng.choice(roots)
        o = rng.choice(r["owners"])
        sts.append(A.directive(r, "d1", rng.choice(["A", "B"]), K[names[o]]))
    base = rng.choice(roots + grants)
    actor = base["to"] if base["type"] == "grant" else rng.choice(base["owners"])
    if rng.random() < 0.15:
        actor = P[rng.choice(people)]
    act = {"actor": actor, "scope": base["scope"] if rng.random() < 0.8 else base["scope"] + "/sensors",
           "amount": rng.choice([500, 5_000, 40_000, 90_000, 150_000]),
           "currency": "USD" if rng.random() < 0.95 else "EUR",
           "at": rng.choice(["2026-11-15T00:00:00+00:00", AT, AT, "2027-09-01T00:00:00+00:00",
                             "2026-11-30T20:00:00-07:00", "2027-12-31T01:00:00+09:00", "2026-12-01"])}
    if rng.random() < 0.6:                                     # often the agent acts on what some owner said
        said = [d["choice"] for d in sts if d["type"] == "directive"]
        act.update(decision="d1", choice=rng.choice(said) if said and rng.random() < 0.7 else rng.choice(["A", "B"]))
    return sts, act, [P["acme"]]


def fuzz(n: int = 500, seed: int = 0) -> dict:
    """Generate n random worlds; check that the two implementations agree, and the properties of docs/AUTHORITY.md."""
    from contradish import authority_check as C
    rng = random.Random(seed)
    tally = {"worlds": 0, "AUTHORIZED": 0, "NOT_AUTHORIZED": 0, "CONFLICT": 0}
    problems = []
    for i in range(n):
        sts, act, anchors = random_world(rng)
        a = A.evaluate(sts, act, anchors)
        b = C.check(sts, act, anchors)
        tally["worlds"] += 1
        tally[a["verdict"]] += 1
        if a["verdict"] != b["verdict"]:
            problems.append((i, "implementations disagree", a["verdict"], b["verdict"]))
            continue
        if a["verdict"] == "AUTHORIZED":                         # no amplification: within the root's own limits
            by = {A.ref(s): s for s in sts}
            rt = by[a["chain"][0]]
            if not (A._within_scope(act["scope"], rt["scope"]) and act["amount"] <= rt["limits"]["max"]
                    and act["currency"] == rt["limits"]["currency"]):
                problems.append((i, "authorized beyond its root", act, rt["limits"]))
        shuffled = list(sts)
        rng.shuffle(shuffled)
        if A.evaluate(shuffled, act, anchors)["verdict"] != a["verdict"]:
            problems.append((i, "order changed the verdict"))
        if a["verdict"] != "AUTHORIZED":                          # revoking more never authorizes
            more = sts + [A.revoke(s, *K.values()) for s in sts if s.get("type") in ("root", "grant")][:1]
            if A.evaluate(more, act, anchors)["verdict"] == "AUTHORIZED":
                problems.append((i, "a revocation authorized something"))
        if a["verdict"] != "AUTHORIZED" and act.get("decision"):  # a dissent never authorizes
            names = {P[n]: n for n in K}
            rt = rng.choice([s for s in sts if s.get("type") == "root"])
            backers = {k for s in sts if s.get("type") == "directive" and s.get("under") == A.ref(rt)
                       and s.get("choice") == act.get("choice") for k in A._valid_signers(s)}
            o = rng.choice([x for x in rt["owners"] if x not in backers] or rt["owners"])
            dissent = A.directive(rt, act["decision"], "B" if act.get("choice") == "A" else "A", K[names[o]])
            for impl in (A.evaluate, C.check):
                if impl(sts + [dissent], act, anchors)["verdict"] == "AUTHORIZED":
                    problems.append((i, "a dissent authorized something"))
        if a["verdict"] == "AUTHORIZED":                          # missing or unreadable time fails closed
            bad_at = rng.choice([None, "2026-12-07T15:00:00", "not a time"])
            b2 = {k: v for k, v in act.items() if k != "at"}
            if bad_at is not None:
                b2["at"] = bad_at
            for impl in (A.evaluate, C.check):
                if impl(sts, b2, anchors)["verdict"] == "AUTHORIZED":
                    problems.append((i, "an act without a valid time was authorized", bad_at))
        if len(act["at"]) > 10:                                    # the same instant, written in another offset
            from datetime import timedelta, timezone as tz
            moved = dict(act, at=A.instant(act["at"]).astimezone(tz(timedelta(hours=-7))).isoformat())
            if A.evaluate(sts, moved, anchors)["verdict"] != a["verdict"] or \
                    C.check(sts, moved, anchors)["verdict"] != a["verdict"]:
                problems.append((i, "the time zone an instant is written in changed the verdict"))
    return {"tally": tally, "problems": problems}


def decision_sweep() -> dict:
    """Every decision state over three owners, exhaustively: quorum 1-3, three precedence declarations, each owner
    choosing A, B or nothing (243 worlds). Checks that the two implementations agree, and that adding a dissent (an
    owner who has not chosen now choosing B) never turns a refusal of choice A into an authorization."""
    import itertools
    from contradish import authority_check as C
    owners = ["abebe", "chen", "okafor"]
    keys = sorted(P[o] for o in owners)
    lim = {"max": 1_000, "currency": "USD"}
    act = {"actor": P["agent"], "scope": "fx", "amount": 1, "currency": "USD", "at": AT, "decision": "d",
           "choice": "A"}
    out = {"worlds": 0, "problems": [], "tally": {"AUTHORIZED": 0, "NOT_AUTHORIZED": 0, "CONFLICT": 0}}
    for q in (1, 2, 3):
        for prec in ([], [P["abebe"]], [P["chen"], P["abebe"]]):
            rt = A.root("fx", keys, lim, quorum=q, precedence=prec, anchor=K["acme"])
            g = A.grant(rt, P["agent"], "fx", lim, *[K[o] for o in owners])
            said = {(o, c): A.directive(rt, "d", c, K[o]) for o in owners for c in ("A", "B")}
            for picks in itertools.product((None, "A", "B"), repeat=3):
                sts = [rt, g] + [said[(o, c)] for o, c in zip(owners, picks) if c]
                a = A.evaluate(sts, act, [P["acme"]])["verdict"]
                b = C.check(sts, act, [P["acme"]])["verdict"]
                out["worlds"] += 1
                out["tally"][a] += 1
                if a != b:
                    out["problems"].append(("implementations disagree", q, prec, picks, a, b))
                if a == "AUTHORIZED":
                    continue
                for o, c in zip(owners, picks):
                    if c is None:
                        more = sts + [said[(o, "B")]]
                        for impl in (lambda s: A.evaluate(s, act, [P["acme"]]), lambda s: C.check(s, act, [P["acme"]])):
                            if impl(more)["verdict"] == "AUTHORIZED":
                                out["problems"].append(("a dissent authorized something", q, len(prec), picks, o))
    return out
