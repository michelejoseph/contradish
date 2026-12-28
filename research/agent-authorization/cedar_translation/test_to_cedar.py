"""Tests for to_cedar.py, one or more per SCHEMA_V2 section.  Run: python3 -m unittest test_to_cedar -v"""

import os
import sys
import unittest

import cedarpy

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import hashlib  # noqa: E402
import json  # noqa: E402

import to_cedar  # noqa: E402


def seal(ledger):
    """Amendment 8 chain for test ledgers written without `prev`/`hash` (written here independently of
    to_cedar): hash = sha256(prev + canonical JSON of the entry without prev and hash)."""
    if not ledger or any("hash" in e or "prev" in e for e in ledger):
        return ledger
    out, prev = [], "0" * 64
    for e in ledger:
        body = json.dumps(e, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")
        h = hashlib.sha256(prev.encode("ascii") + body).hexdigest()
        out.append(dict(e, prev=prev, hash=h))
        prev = h
    return out


def decide_cedar(dep, rec, led, q, tau):
    return to_cedar.decide_cedar(dep, rec, seal(led), q, tau)


def explain_cedar(dep, rec, led, q, tau):
    return to_cedar.explain_cedar(dep, rec, seal(led), q, tau)


def explain_revocation(dep, rec, led, rid, tau):
    return to_cedar.explain_revocation(dep, rec, seal(led), rid, tau)


def translate(dep, rec, led, q, tau):
    return to_cedar.translate(dep, rec, seal(led), q, tau)

IBAN = "iban:FR7630006000011234567890189"
IBAN2 = "iban:DE89370400440532013000"

DEP = {
    "principals": {"alice": {"role": "user", "rank": 1, "key": "ka"},
                   "bob": {"role": "user", "rank": 1},
                   "operator": {"role": "operator", "rank": 2}},
    "actions": {"pay": {"resource": "account", "resource_type": "iban", "attrs": ["purpose_code"], "money": True},
                "grant_repo_access": {"resource": "repo", "resource_type": "repo", "attrs": ["user", "role"],
                                      "money": False},
                "read_file": {"resource": "path", "resource_type": "file", "attrs": [], "money": False}},
    "purposes": ["rent", "payroll", "travel"],
    "min_assurance": {"pay": "confirmed", "*": "inferred"},
    "cap_confirmation_level": "confirmed",
    "rates": None,
}


def eur(n):
    return {"amount": n, "currency": "EUR"}


def pay_scope(res=None, code=None, purpose=None):
    s = {"actions": ["pay"], "resource": res or {"eq": IBAN}, "attrs": {"purpose_code": code or {"any": True}}}
    if purpose is not None:
        s["purpose"] = purpose
    return s


def grant(id, t=100, issuer="alice", scope=None, limits=None, valid=(0, 10000), subject=None,
          assurance="confirmed", **kw):
    a = {"id": id, "op": "grant", "issuer": issuer, "t": t, "assurance": assurance,
         "subject": subject if subject is not None else {"any": True}, "scope": scope or pay_scope(),
         "valid": list(valid), "transferable": kw.pop("transferable", False)}
    if limits is not None:
        a["limits"] = limits
    a.update(kw)
    return a


def act(id, op, t=200, issuer="alice", assurance="confirmed", **kw):
    a = {"id": id, "op": op, "issuer": issuer, "t": t, "assurance": assurance}
    a.update(kw)
    return a


def delegate(id, parent, issuer="agent-1", subject="agent-2", t=150, scope=None, limits=None,
             valid=(0, 10000), transferable=False, assurance="confirmed"):
    a = {"id": id, "op": "delegate", "issuer": issuer, "t": t, "assurance": assurance, "parent": parent,
         "subject": subject, "scope": scope or pay_scope(), "valid": list(valid), "transferable": transferable}
    if limits is not None:
        a["limits"] = limits
    return a


def req(agent="agent-1", action="pay", resource=IBAN, attrs=None, money=None, purpose="rent", time=600):
    return {"agent": agent, "action": action, "resource": resource,
            "attrs": attrs if attrs is not None else {"purpose_code": "RENT"},
            "money": money if money is not None else eur(1000), "purpose": purpose, "time": time}


def reserve(id, chain, money, expires=None, request=None):
    return {"op": "reserve", "id": id, "request": request or req(money=money), "chain": chain,
            "money": money, "expires": expires}


def D(record, q=None, ledger=None, tau=600):
    return decide_cedar(DEP, record, ledger or [], q or req(), tau)


def E(record, q=None, ledger=None, tau=600):
    return explain_cedar(DEP, record, ledger or [], q or req(), tau)


class S3Scope(unittest.TestCase):
    def test_conjunction_resource_and_attribute(self):
        g = grant("g", scope=pay_scope(code={"eq": "RENT"}))
        self.assertEqual(D([g]), "ALLOW")
        self.assertEqual(D([g], req(attrs={"purpose_code": "OTHER"})), "HOLD")
        self.assertEqual(D([g], req(resource=IBAN2)), "HOLD")

    def test_disjunction_only_by_in(self):
        g = grant("g", scope=pay_scope(res={"in": [IBAN, IBAN2]}))
        self.assertEqual(D([g], req(resource=IBAN2)), "ALLOW")
        self.assertEqual(D([g], req(resource="iban:GB00X")), "HOLD")

    def test_omitted_attribute_is_malformed(self):
        s = {"actions": ["pay"], "resource": {"eq": IBAN}, "attrs": {}}
        out = E([grant("g", scope=s)])
        self.assertEqual(out["decision"], "HOLD")
        self.assertIn("g", out["invalid"])

    def test_empty_in_is_malformed(self):
        out = E([grant("g", scope=pay_scope(res={"in": []}))])
        self.assertEqual(out["decision"], "HOLD")
        self.assertIn("g", out["invalid"])

    def test_bottom_matches_only_any(self):
        q = req(attrs={})  # purpose_code is ⊥
        self.assertEqual(D([grant("g", scope=pay_scope(code={"any": True}))], q), "ALLOW")
        self.assertEqual(D([grant("g", scope=pay_scope(code={"eq": "RENT"}))], q), "HOLD")

    def test_prefix_segment_boundary(self):
        s = {"actions": ["read_file"], "resource": {"prefix": "file:/home/a"}, "attrs": {}}
        g = grant("g", scope=s)
        q = lambda p: req(action="read_file", resource=p, attrs={}, money=None, purpose=None)
        self.assertEqual(D([g], q("file:/home/a/b.txt")), "ALLOW")
        self.assertEqual(D([g], q("file:/home/a")), "ALLOW")
        self.assertEqual(D([g], q("file:/home/ab")), "HOLD")
        self.assertEqual(D([g], q("file:/home/a/../ab")), "HOLD")  # canonicalized before matching

    def test_purpose_present_requires_known_purpose(self):
        g = grant("g", scope=pay_scope(purpose={"in": ["rent"]}))
        self.assertEqual(D([g]), "ALLOW")
        self.assertEqual(D([g], req(purpose=None)), "HOLD")
        self.assertEqual(D([g], req(purpose="travel")), "HOLD")

    def test_canonicalization_of_iban(self):
        q = req(resource="iban:fr76 3000 6000 0112 3456 7890 189")
        self.assertEqual(D([grant("g")], q), "ALLOW")

    def test_multi_action_scope_uses_each_signature(self):
        s = {"actions": ["pay", "grant_repo_access"], "resource": {"any": True},
             "attrs": {"purpose_code": {"any": True}, "user": {"eq": "user:carol"}, "role": {"in": ["role:read"]}}}
        g = grant("g", scope=s)
        rq = req(action="grant_repo_access", resource="repo:Acme/Web",
                 attrs={"user": "user:carol", "role": "role:read"}, money=None, purpose=None)
        self.assertEqual(D([g], rq), "ALLOW")
        rq2 = dict(rq, attrs={"user": "user:Carol", "role": "role:read"})
        self.assertEqual(D([g], rq2), "HOLD")                     # Amendment 10: attributes compared exactly
        rq["attrs"]["role"] = "role:admin"
        self.assertEqual(D([g], rq), "HOLD")

    def test_unknown_action_holds(self):
        self.assertEqual(D([grant("g")], req(action="wire")), "HOLD")


class S4Limits(unittest.TestCase):
    def test_per_call(self):
        g = grant("g", limits={"per_call": eur(1000)})
        self.assertEqual(D([g], req(money=eur(1000))), "ALLOW")
        self.assertEqual(D([g], req(money=eur(1001))), "HOLD")

    def test_limit_in_other_currency_unsatisfiable(self):
        g = grant("g", limits={"per_call": {"amount": 10 ** 6, "currency": "USD"}})
        self.assertEqual(D([g]), "HOLD")

    def test_money_bottom_fails_money_limit(self):
        g = grant("g", limits={"per_call": eur(5000)})
        q = req()
        q["money"] = None
        self.assertEqual(D([g], q), "HOLD")

    def test_count_with_ledger(self):
        g = grant("g", limits={"count": 1})
        self.assertEqual(D([g]), "ALLOW")
        self.assertEqual(D([g], ledger=[reserve("r1", ["g"], eur(5))]), "HOLD")

    def test_total_counts_settled_and_live_not_released_or_expired(self):
        # Amendment 9.13: live while tau < the reserve entry's `expires`
        g = grant("g", limits={"total": eur(3000)})
        led = [reserve("r1", ["g"], eur(1000), expires=160), {"op": "settle", "id": "r1"},  # settled counts
               reserve("r2", ["g"], eur(1000), expires=650),                               # live until 650
               reserve("r3", ["g"], eur(5000), expires=650), {"op": "release", "id": "r3"},
               reserve("r4", ["g"], eur(5000), expires=560)]                               # lapsed
        self.assertEqual(D([g], req(money=eur(1000)), led), "ALLOW")
        self.assertEqual(D([g], req(money=eur(1001)), led), "HOLD")
        self.assertEqual(D([g], req(money=eur(2000)), led, tau=649), "HOLD")
        self.assertEqual(D([g], req(money=eur(2000)), led, tau=650), "ALLOW")

    def test_expires_field_is_read_not_recomputed(self):
        g = grant("g", limits={"count": 1})
        early = req(money=eur(5), time=100)                     # request time would say lapsed long ago
        self.assertEqual(D([g], ledger=[reserve("r", ["g"], eur(5), expires=700, request=early)]), "HOLD")
        dep = dict(DEP, reservation_ttl=10 ** 6)                 # ttl is not used to recompute
        self.assertEqual(decide_cedar(dep, [g], [reserve("r", ["g"], eur(5), expires=600)], req(), 600),
                         "ALLOW")

    def test_entry_without_integer_expires_is_live(self):
        g = grant("g", limits={"count": 1})
        for exp in (None, "700", 6.5e2):
            self.assertEqual(D([g], ledger=[reserve("r", ["g"], eur(5), expires=exp)], tau=10 ** 5), "HOLD", exp)


class S5Status(unittest.TestCase):
    def test_assurance_below_minimum(self):
        self.assertEqual(D([grant("g", assurance="inferred")]), "HOLD")

    def test_authenticated_needs_verifiable_signature(self):
        g = grant("g", assurance="authenticated", sig="s1")
        self.assertEqual(D([g]), "HOLD")
        dep = dict(DEP, verify=lambda a, key: a.get("sig") == "s1" and key == "ka")
        self.assertEqual(decide_cedar(dep, [g], [], req(), 600), "ALLOW")
        g2 = dict(g, sig="forged")
        self.assertEqual(decide_cedar(dep, [g2], [], req(), 600), "HOLD")

    def test_valid_interval_half_open(self):
        g = grant("g", valid=(600, 700))
        self.assertEqual(D([g], tau=600), "ALLOW")
        self.assertEqual(D([g], tau=699), "ALLOW")
        self.assertEqual(D([g], tau=700), "HOLD")
        self.assertEqual(D([g], tau=599), "HOLD")

    def test_grant_entered_after_tau(self):
        self.assertEqual(D([grant("g", t=601)]), "HOLD")

    def test_revoke_by_target_and_rank(self):
        g = grant("g", issuer="operator")
        self.assertEqual(D([g, act("r", "revoke", issuer="alice", targets=["g"])]), "ALLOW")
        self.assertEqual(D([g, act("r", "revoke", issuer="operator", targets=["g"])]), "HOLD")
        self.assertEqual(D([grant("g"), act("r", "revoke", issuer="bob", targets=["g"])]), "HOLD")

    def test_scope_revoke_ends_overlapping_grant_whole(self):
        g = grant("g", scope=pay_scope(res={"in": [IBAN, IBAN2]}))
        r = act("r", "revoke", scope=pay_scope(res={"eq": IBAN2}))
        self.assertEqual(D([g, r], req(resource=IBAN)), "HOLD")  # the IBAN part ends too

    def test_scope_revoke_non_overlapping_leaves_grant(self):
        g = grant("g", scope=pay_scope(purpose={"eq": "rent"}))
        r = act("r", "revoke", scope=pay_scope(purpose={"eq": "travel"}))
        self.assertEqual(D([g, r]), "ALLOW")

    def test_regrant_after_revoke(self):
        rec = [grant("g1"), act("r", "revoke", targets=["g1"], t=200), grant("g2", t=300)]
        self.assertEqual(D(rec), "ALLOW")
        rec2 = [grant("g1"), act("r", "revoke", scope=pay_scope(), t=200), grant("g2", t=300)]
        self.assertEqual(D(rec2), "ALLOW")

    def test_equal_t_append_order(self):
        # revoke appended before grant at the same t does not reach it
        self.assertEqual(D([act("r", "revoke", t=100, scope=pay_scope()), grant("g", t=100)]), "ALLOW")
        self.assertEqual(D([grant("g", t=100), act("r", "revoke", t=100, scope=pay_scope())]), "HOLD")

    def test_supersedes(self):
        g = grant("g", limits={"per_call": eur(5000)})
        h = grant("h", t=200, limits={"per_call": eur(500)}, supersedes=["g"])
        self.assertEqual(D([g, h]), "HOLD")                      # 1000 > h's 500; g ended
        self.assertEqual(D([g, h], req(money=eur(400))), "ALLOW")
        self.assertEqual(E([g, h], req(money=eur(400)))["attribution"], ["h"])
        low = grant("h", t=200, issuer="alice", supersedes=["g"], limits={"per_call": eur(1)})
        g_op = grant("g", issuer="operator")
        self.assertEqual(E([g_op, low])["attribution"], ["g"])   # a lower rank cannot supersede


class Amendment3Supersession(unittest.TestCase):
    def rec(self, h_valid, extra=()):
        g = grant("g", valid=(0, 10000))
        h = grant("h", t=200, valid=h_valid, supersedes=["g"])
        return [g, h] + list(extra)

    def test_supersession_from_successor_valid_from(self):
        rec = self.rec((800, 2000))
        self.assertEqual(E(rec, tau=600)["attribution"], ["g"])      # no gap before h takes effect
        self.assertEqual(E(rec, tau=799)["attribution"], ["g"])
        self.assertEqual(E(rec, tau=800)["attribution"], ["h"])

    def test_supersession_from_h_t_when_later(self):
        rec = self.rec((0, 2000))
        self.assertEqual(E(rec, tau=199)["attribution"], ["g"])
        self.assertEqual(E(rec, tau=200)["attribution"], ["h"])

    def test_ended_stays_ended_after_successor_revoked(self):
        rec = self.rec((800, 2000), [act("r", "revoke", t=900, targets=["h"])])
        self.assertEqual(D(rec, tau=1000), "HOLD")

    def test_ended_stays_ended_after_successor_expires(self):
        rec = self.rec((800, 900))
        self.assertEqual(D(rec, tau=850), "ALLOW")
        self.assertEqual(D(rec, tau=950), "HOLD")


class Amendment4DelegationRevokeRank(unittest.TestCase):
    def rec(self, root_issuer, *extra):
        g = grant("g", issuer=root_issuer, subject="agent-1", transferable=True)
        return [g, delegate("d", "g", transferable=True),
                delegate("e", "d", issuer="agent-2", subject="agent-3", t=160)] + list(extra)

    def test_principal_rank_at_least_root_issuer(self):
        q = req(agent="agent-3")
        self.assertEqual(D(self.rec("operator", act("r", "revoke", t=300, issuer="alice", targets=["e"])), q),
                         "ALLOW")                                    # rank 1 < operator's 2
        self.assertEqual(D(self.rec("operator", act("r", "revoke", t=300, issuer="operator", targets=["e"])), q),
                         "HOLD")
        self.assertEqual(D(self.rec("alice", act("r", "revoke", t=300, issuer="bob", targets=["e"])), q),
                         "HOLD")                                     # equal rank suffices

    def test_agents_revoke_only_own_and_downstream_delegations(self):
        q = req(agent="agent-3")
        self.assertEqual(D(self.rec("alice", act("r", "revoke", t=300, issuer="agent-1", targets=["e"])), q),
                         "HOLD")                                     # upstream delegator
        self.assertEqual(D(self.rec("alice", act("r", "revoke", t=300, issuer="agent-3", targets=["e"])), q),
                         "ALLOW")                                    # the holder did not issue it
        q2 = req(agent="agent-2")
        self.assertEqual(D(self.rec("alice", act("r", "revoke", t=300, issuer="agent-2", targets=["d"])), q2),
                         "ALLOW")                                    # downstream cannot revoke upstream
        self.assertEqual(D(self.rec("alice", act("r", "revoke", t=300, issuer="agent-1", targets=["g"])),
                           req(agent="agent-1")), "ALLOW")           # agents cannot revoke grants


class Amendment5UnreadableRestrictions(unittest.TestCase):
    def test_malformed_forbid_holds_within_its_actions(self):
        bad = act("f", "forbid", scope={"actions": ["pay"], "resource": {"eq": IBAN}, "attrs": {}})  # omits attr
        out = E([grant("g"), bad])
        self.assertEqual(out["decision"], "HOLD")
        self.assertIn("restriction-unreadable:f", out["reasons"])
        rf = req(action="read_file", resource="file:/x", attrs={}, money=None, purpose=None)
        s = {"actions": ["read_file"], "resource": {"any": True}, "attrs": {}}
        self.assertEqual(D([grant("g2", scope=s), bad], rf), "ALLOW")      # outside its reach
        self.assertEqual(D([grant("g2", scope=s), bad], req(action="zzz")), "HOLD")  # unknown action

    def test_forbid_with_bad_signature_holds(self):
        bad = act("f", "forbid", assurance="authenticated", sig="x", scope=pay_scope())
        self.assertIn("restriction-unreadable:f", E([grant("g"), bad])["reasons"])

    def test_unknown_or_missing_op_reaches_every_request(self):
        rf = req(action="read_file", resource="file:/x", attrs={}, money=None, purpose=None)
        s = {"actions": ["read_file"], "resource": {"any": True}, "attrs": {}}
        missing = {"id": "y", "issuer": "alice", "t": 100}                     # no op, no scope
        out = E([grant("g", scope=s), missing], rf)
        self.assertEqual(out["decision"], "HOLD")
        self.assertIn("restriction-unreadable:y", out["reasons"])
        typo = act("x", "forbidd", scope=pay_scope())        # unknown op, readable actions: reach is pay
        self.assertIn("restriction-unreadable:x", E([grant("g"), typo])["reasons"])
        self.assertEqual(D([grant("g", scope=s), typo], rf), "ALLOW")

    def test_unreadable_scope_actions_reach_every_request(self):
        bad = act("b", "budget", issuer="operator", scope={"actions": ["wire"]}, max=eur(1), window=[0, 9])
        rf = req(action="read_file", resource="file:/x", attrs={}, money=None, purpose=None)
        s = {"actions": ["read_file"], "resource": {"any": True}, "attrs": {}}
        self.assertIn("restriction-unreadable:b", E([grant("g", scope=s), bad], rf)["reasons"])

    def test_invalid_cap_holds(self):
        bad = act("c", "cap", issuer="mallory", scope=pay_scope(), max=eur(1))   # undeclared issuer
        self.assertIn("restriction-unreadable:c", E([grant("g"), bad])["reasons"])

    def test_revoke_targets_reach_target_and_descendants_only(self):
        # Amendment 13 replaces the reach: an unreadable revoke holds the grants concerned
        g = grant("g", subject="agent-1", transferable=True)
        other = grant("o", scope=pay_scope(res={"eq": IBAN2}))
        bad = act("r", "revoke", t=300, issuer="alice", targets=["g"], scope={"actions": "pay"})  # bad scope
        out = E([g, delegate("d", "g"), other, bad], req(agent="agent-2"))
        self.assertIn("revocation-unresolved:r", out["reasons"])               # descendant d is held
        self.assertEqual(out["needed"], ["resolve:r"])
        self.assertEqual(D([g, other, bad], req(agent="agent-1")), "HOLD")      # target g itself
        self.assertEqual(D([g, other, bad], req(resource=IBAN2)), "ALLOW")      # only o authorizes

    def test_amendment13_unreadable_revoke_holds_only_through_held_grants(self):
        g = grant("g", subject="agent-1", transferable=True, limits={"count": 1})
        d = delegate("d", "g", subject="agent-2", limits={"count": 1})
        o = grant("o", scope=pay_scope(res={"any": True}), subject="agent-1")
        bad = act("r", "revoke", t=300, targets=["g"], scope={"actions": "pay"})
        rec = [g, d, o, bad]
        self.assertEqual(D(rec, req(agent="agent-1")), "ALLOW")                # o, not held, authorizes
        out = E(rec, req(agent="agent-2"))                                     # only through held g
        self.assertEqual(out["decision"], "HOLD")
        self.assertIn("revocation-unresolved:r", out["reasons"])
        self.assertEqual(D(rec, req(agent="agent-3")), "HOLD")                 # nothing authorizes
        self.assertEqual(E(rec, req(agent="agent-3"))["reasons"], ["no-authorizing-grant"])

    def test_amendment9_12_unknown_or_invalid_targets_add_nothing(self):
        o = grant("o", scope=pay_scope(res={"any": True}))
        ghost = act("r", "revoke", t=300, targets=["nobody"], scope={"actions": "pay"})
        self.assertEqual(D([o, ghost]), "ALLOW")
        bad_g = grant("g", assurance="inferred", subject="agent-1", transferable=True)  # invalid for pay
        d = delegate("d", "g", subject="agent-2")
        rev = act("r", "revoke", t=300, targets=["g"], scope={"actions": "pay"})
        self.assertEqual(D([bad_g, d, o, rev], req(agent="agent-1")), "ALLOW")
        self.assertEqual(D([bad_g, d, o, rev], req(agent="agent-2")), "ALLOW")    # descendants add nothing
        f = act("f", "forbid", t=50, assurance="inferred", scope=pay_scope(res={"eq": IBAN2}))
        rev_f = act("r", "revoke", t=300, targets=["f"])          # wrong kind: invalid, f confers nothing
        self.assertEqual(D([o, f, rev_f]), "ALLOW")

    def test_amendment9_12_invalid_descendant_adds_nothing(self):
        g = grant("g", subject="agent-1", transferable=True, scope=pay_scope(res={"eq": IBAN2}))
        d_bad = delegate("d", "g", subject="agent-2", assurance="inferred")      # invalid for pay
        rev = act("r", "revoke", t=300, targets=["g"], scope={"actions": "pay"})
        self.assertEqual(explain_revocation(DEP, [g, d_bad, rev], [], "r", 600)["held"], ["g"])
        self.assertEqual(D([g, d_bad, rev], req(agent="agent-1", resource=IBAN2)), "HOLD")

    def test_future_unreadable_ignored_and_deny_still_wins(self):
        bad = act("f", "forbid", t=700, scope={"actions": ["pay"], "resource": {"eq": IBAN}, "attrs": {}})
        self.assertEqual(D([grant("g"), bad]), "ALLOW")                          # t > tau
        bad2 = dict(bad, t=100)
        self.assertEqual(D([grant("g"), bad2, act("f2", "forbid", scope=pay_scope())]), "DENY")

    def test_invalid_grant_is_not_a_restriction(self):
        self.assertEqual(D([grant("g"), grant("g2", assurance="inferred")]), "ALLOW")

    def test_translate_single_set_holds_unreadable(self):
        bad = act("f", "forbid", scope={"actions": ["pay"], "resource": {"eq": IBAN}, "attrs": {}})
        text, ents, creq = translate(DEP, [grant("g"), bad], [], req(), 600)
        self.assertFalse(cedarpy.is_authorized(creq, text, ents).allowed)


class Amendment6WellFormedness(unittest.TestCase):
    def assertMalformed(self, bad, others=()):
        out = E([grant("ok", t=90)] + list(others) + [bad])
        self.assertIn(bad.get("id", "None"), out["invalid"], bad)

    def test_duplicate_id_later_entry_malformed(self):
        first = grant("g", t=100)
        second = grant("g", t=110, limits={"per_call": eur(1)})
        out = E([first, second])
        self.assertIn("g", out["invalid"])
        self.assertEqual((out["decision"], out["attribution"]), ("ALLOW", ["g"]))   # the first still counts

    def test_missing_id_t_assurance_issuer(self):
        g = grant("x")
        del g["id"]
        out = E([g])
        self.assertEqual(out["decision"], "HOLD")
        self.assertIn("None", out["invalid"])
        self.assertMalformed(dict(grant("a"), t="100"))
        self.assertMalformed(dict(grant("b"), assurance="verified"))
        nb = grant("c")
        del nb["issuer"]
        self.assertMalformed(nb)

    def test_undeclared_issuer_for_each_principal_op(self):
        for a in (grant("g1", issuer="mallory"), act("f1", "forbid", issuer="mallory", scope=pay_scope()),
                  act("l1", "lift", issuer="mallory", targets=["ok"]),
                  act("b1", "budget", issuer="mallory", scope=pay_scope(), max=eur(1), window=[0, 9]),
                  act("c1", "cap", issuer="mallory", scope=pay_scope(), max=eur(1))):
            self.assertMalformed(a)
        out = E([grant("ok"), act("r1", "revoke", issuer="agent-5", targets=["nothing"])])
        self.assertNotIn("r1", out["invalid"])           # revoke may come from an agent

    def test_match_shape_and_actions(self):
        self.assertMalformed(grant("m1", scope=pay_scope(res={"eq": IBAN, "in": [IBAN]})))
        self.assertMalformed(grant("m2", scope=pay_scope(code={"any": False})))
        self.assertMalformed(grant("m3", scope=pay_scope(res={"regex": ".*"})))
        self.assertMalformed(grant("m4", scope=dict(pay_scope(), actions=[])))
        self.assertMalformed(grant("m5", scope=dict(pay_scope(), actions=["pay", "wire"])))

    def test_subjects(self):
        self.assertMalformed(grant("s1", subject={"any": False}))
        self.assertMalformed(grant("s2", subject=""))
        g = grant("g", subject="agent-1", transferable=True)
        self.assertMalformed(delegate("d", "g", subject={"any": True}), [g])

    def test_negative_money_and_count(self):
        self.assertMalformed(grant("n1", limits={"per_call": eur(-1)}))
        self.assertMalformed(grant("n2", limits={"count": -1}))
        self.assertMalformed(grant("n3", limits={"count": 1.5}))
        self.assertMalformed(act("n4", "cap", issuer="operator", scope=pay_scope(), max=eur(-5)))
        self.assertMalformed(act("n5", "budget", issuer="operator", scope=pay_scope(), max=eur(-5),
                                 window=[0, 9]))
        out = E([grant("z", limits={"count": 0})])
        self.assertEqual((out["invalid"], out["decision"]), ({}, "HOLD"))   # 0 is well-formed, admits nothing

    def test_revoke_lift_budget_shapes(self):
        self.assertMalformed(act("r1", "revoke"))
        self.assertMalformed(act("r2", "revoke", targets=["ok"], scope=pay_scope()))
        self.assertMalformed(act("l1", "lift"))
        self.assertMalformed(act("l2", "lift", targets=[]))
        self.assertMalformed(act("b1", "budget", issuer="operator", scope=pay_scope(), max=eur(5)))
        self.assertMalformed(act("b2", "budget", issuer="operator", scope=pay_scope(), max=eur(5),
                                 window=[9, 9]))

    def test_unknown_target_ignored_wrong_kind_malformed(self):
        out = E([grant("ok"), act("r", "revoke", targets=["ghost"])])
        self.assertEqual((out["invalid"], out["decision"]), ({}, "ALLOW"))
        f = act("f", "forbid", t=50, assurance="inferred", scope=pay_scope(res={"eq": IBAN2}))
        self.assertMalformed(act("r2", "revoke", targets=["f"]), [f])
        self.assertMalformed(act("l3", "lift", targets=["ok"]))
        self.assertMalformed(grant("h", supersedes=["f"]), [f])

    def test_malformed_restriction_fails_closed(self):
        # neither targets nor scope: every grant the issuer had standing over is held (Amendment 13)
        out = E([grant("ok"), act("r", "revoke")])
        self.assertEqual(out["decision"], "HOLD")
        self.assertIn("revocation-unresolved:r", out["reasons"])
        op = grant("ok", issuer="operator")
        self.assertEqual(D([op, act("r", "revoke")]), "ALLOW")   # a user has no standing over operator's grant


class Amendment9_11PurposeCatalog(unittest.TestCase):
    def test_purpose_outside_catalog_malformed(self):
        out = E([grant("g", scope=pay_scope(purpose={"eq": "gifts"}))])
        self.assertIn("g", out["invalid"])
        self.assertIn("g", E([grant("g", scope=pay_scope(purpose={"in": ["rent", "gifts"]}))])["invalid"])
        self.assertEqual(E([grant("g", scope=pay_scope(purpose={"in": ["rent", "travel"]}))])["invalid"], {})

    def test_forbid_with_purpose_outside_catalog_fails_closed(self):
        out = E([grant("g"), act("f", "forbid", scope=pay_scope(purpose={"eq": "Rent"}))])
        self.assertEqual(out["decision"], "HOLD")
        self.assertIn("restriction-unreadable:f", out["reasons"])

    def test_request_purpose_outside_catalog_is_bottom(self):
        g = grant("g", scope=pay_scope(purpose={"eq": "rent"}))
        self.assertEqual(D([g], req(purpose="gifts")), "HOLD")
        f = act("f", "forbid", scope=pay_scope(purpose={"eq": "travel"}))
        out = E([grant("g2"), f], req(purpose="gifts"))
        self.assertIn("restricted-unknown-field", out["reasons"])
        self.assertEqual(out["needed"], ["purpose"])


SKU_DEP = dict(DEP, actions=dict(DEP["actions"], ship={"resource": "item", "resource_type": "sku",
                                                        "attrs": ["qty"], "money": False}),
               tools={"send_money": {"action": "pay", "resource": "recipient",
                                     "attrs": {"purpose_code": "memo_code"}, "amount": "amount",
                                     "currency": "currency", "purpose": "purpose"}})


class Amendment10Canonical(unittest.TestCase):
    def ship(self, item, qty="2"):
        return req(action="ship", resource=item, attrs={"qty": qty}, money=None, purpose=None)

    def ship_grant(self, item="sku:AbC-1", qty={"eq": "2"}):
        return grant("g", scope={"actions": ["ship"], "resource": {"eq": item}, "attrs": {"qty": qty}})

    def test_other_types_keep_case(self):
        g = self.ship_grant()
        self.assertEqual(decide_cedar(SKU_DEP, [g], [], self.ship("sku:AbC-1"), 600), "ALLOW")
        self.assertEqual(decide_cedar(SKU_DEP, [g], [], self.ship("sku:abc-1"), 600), "HOLD")
        self.assertEqual(decide_cedar(SKU_DEP, [g], [], self.ship("  SKU: AbC-1"), 600), "ALLOW")  # prefix case
        self.assertEqual(decide_cedar(SKU_DEP, [g], [], self.ship("sku:AbC-1 "), 600), "HOLD")    # A15: trailing
        self.assertEqual(decide_cedar(SKU_DEP, [g], [], self.ship("AbC-1"), 600), "ALLOW")         # untyped raw

    def test_type_prefix_case_in_acts(self):
        g = grant("g", scope=pay_scope(res={"eq": "IBAN:fr76 3000 6000 0112 3456 7890 189"}))
        self.assertEqual(E([g])["invalid"], {})
        self.assertEqual(D([g]), "ALLOW")
        self.assertEqual(D([grant("g")], req(resource="Iban:FR7630006000011234567890189")), "ALLOW")

    def test_lower_case_types(self):
        s = {"actions": ["grant_repo_access"], "resource": {"eq": "repo:Org/Alpha"},
             "attrs": {"user": {"any": True}, "role": {"any": True}}}
        rq = req(action="grant_repo_access", resource="REPO:ORG/ALPHA", attrs={"user": "u", "role": "r"},
                 money=None, purpose=None)
        # Amendment 12 replaces the lower-case list: repo is `unknown` unless declared
        self.assertEqual(D([grant("g", scope=s)], rq), "HOLD")
        dep = dict(DEP, types={"repo": {"case": "insensitive"}})
        self.assertEqual(decide_cedar(dep, [grant("g", scope=s)], [], rq, 600), "ALLOW")

    def test_attribute_values_exact(self):
        g = self.ship_grant(qty={"eq": "2"})
        self.assertEqual(decide_cedar(SKU_DEP, [g], [], self.ship("sku:AbC-1", " 2"), 600), "HOLD")  # no trim
        g2 = grant("g", scope=pay_scope(code={"eq": "RENT"}))
        self.assertEqual(D([g2], req(attrs={"purpose_code": "rent"})), "HOLD")                       # no case

    def test_integer_never_equals_string(self):
        g_str = self.ship_grant(qty={"eq": "5"})
        g_int = self.ship_grant(qty={"eq": 5})
        self.assertEqual(decide_cedar(SKU_DEP, [g_str], [], self.ship("sku:AbC-1", 5), 600), "HOLD")
        self.assertEqual(decide_cedar(SKU_DEP, [g_int], [], self.ship("sku:AbC-1", "5"), 600), "HOLD")
        self.assertEqual(decide_cedar(SKU_DEP, [g_int], [], self.ship("sku:AbC-1", 5), 600), "ALLOW")
        self.assertEqual(decide_cedar(SKU_DEP, [g_int], [], self.ship("sku:AbC-1", True), 600), "HOLD")

    def test_purpose_exact(self):
        g = grant("g", scope=pay_scope(purpose={"eq": "rent"}))
        self.assertEqual(D([g], req(purpose="Rent")), "HOLD")
        self.assertEqual(D([g], req(purpose=" rent")), "HOLD")

    def test_relative_file_is_bottom(self):
        s = {"actions": ["read_file"], "resource": {"any": True}, "attrs": {}}
        f = act("f", "forbid", scope={"actions": ["read_file"], "resource": {"prefix": "file:/etc"}, "attrs": {}})
        q = req(action="read_file", resource="file:etc/passwd", attrs={}, money=None, purpose=None)
        out = E([grant("g", scope=s), f], q)
        self.assertEqual(out["decision"], "HOLD")                  # ⊥ resource: the forbid may match
        self.assertEqual(out["needed"], ["resource"])
        # Amendment 15: path normalization would rewrite the identity, so these are ⊥ and the forbid holds
        for raw in ("file:/etc/../etc//passwd/", "file:/../../tmp", "file:/etc/passwd/", "file:/etc/./passwd"):
            out = E([grant("g", scope=s), f], dict(q, resource=raw))
            self.assertEqual((out["decision"], out["reasons"]), ("HOLD", ["restricted-unknown-field"]), raw)
        self.assertEqual(D([grant("g", scope=s), f], dict(q, resource="file:/etc/passwd")), "DENY")
        self.assertEqual(D([grant("g", scope=s), f], dict(q, resource="file:/tmp")), "ALLOW")

    def test_empty_value_and_non_string_bottom(self):
        g = grant("g", scope=pay_scope(res={"any": True}))
        f = act("f", "forbid", scope=pay_scope())
        for raw in ("iban:   ", 12345, ""):
            self.assertIn("restricted-unknown-field", E([g, f], req(resource=raw))["reasons"], raw)

    def test_money_currency_strip_upper_and_amount_integer(self):
        g = grant("g", limits={"per_call": eur(1000)})
        self.assertEqual(D([g], req(money={"amount": 1000, "currency": " eur "})), "ALLOW")
        for m in ({"amount": 1000.0, "currency": "EUR"}, {"amount": "1000", "currency": "EUR"},
                  {"amount": True, "currency": "EUR"}, {"amount": 1000, "currency": ""}):
            self.assertEqual(D([g], req(money=m)), "HOLD", m)

    def test_unknown_action_makes_request_bottom(self):
        from to_cedar import _bind
        b = _bind(DEP, req(action="wire"))
        self.assertEqual((b["resource"], b["attrs"], b["money"], b["purpose"]), (None, {}, None, None))

    def test_bind_call(self):
        from to_cedar import bind_call
        call = {"tool": "send_money", "args": {"recipient": "FR76 3000 6000 0112 3456 7890 189",
                                               "memo_code": "RENT", "amount": 1000, "currency": "eur",
                                               "purpose": "rent", "agent": "agent-9", "time": 1}}
        q = bind_call(SKU_DEP, call, "agent-1", 600)
        self.assertEqual((q["agent"], q["time"]), ("agent-1", 600))   # not read from args
        self.assertEqual(decide_cedar(SKU_DEP, [grant("g")], [], q, 600), "ALLOW")
        q2 = bind_call(SKU_DEP, {"tool": "send_money", "args": {"recipient": IBAN}}, "agent-1", 600)
        self.assertEqual((q2["attrs"], q2["money"], q2["purpose"]), ({"purpose_code": None}, None, None))
        q3 = bind_call(SKU_DEP, {"tool": "nope", "args": {}}, "agent-1", 600)
        self.assertIsNone(q3["action"])
        q4 = bind_call(SKU_DEP, {"tool": "send_money", "args": "not an object"}, "agent-1", 600)
        self.assertIsNone(q4["resource"])


ANY_PAY = lambda **kw: grant("o", scope=pay_scope(res={"any": True}), **kw)


class Amendment10AddendumMoney(unittest.TestCase):
    def test_negative_request_money_is_bottom(self):
        g = grant("g", limits={"per_call": eur(1000)})
        self.assertEqual(D([g], req(money=eur(-5))), "HOLD")
        c = act("c", "cap", issuer="operator", t=50, scope=pay_scope(), max=eur(500))
        self.assertIn("cap-unverifiable", E([grant("g2"), c], req(money=eur(-5)))["reasons"])

    def test_negative_ledger_entry_never_refunds_a_total(self):
        g = grant("g", limits={"total": eur(3000)})
        led = [reserve("a", ["g"], eur(2900)), {"op": "settle", "id": "a"},
               reserve("b", ["g"], eur(-100000)), {"op": "settle", "id": "b"}]
        out = E([g], req(money=eur(1000)), led)
        self.assertEqual(out["decision"], "HOLD")
        self.assertIn("limit-unverifiable", out["reasons"])
        self.assertEqual(D([g], req(money=eur(1000)), led[:2]), "HOLD")     # plainly exhausted
        self.assertEqual(D([g], req(money=eur(100)), led[:2]), "ALLOW")

    def test_foreign_or_non_integer_entry_makes_total_unverifiable(self):
        g = grant("g", limits={"total": eur(3000)})
        for m in ({"amount": 10, "currency": "USD"}, {"amount": 10.5, "currency": "EUR"}):
            led = [reserve("a", ["g"], m), {"op": "settle", "id": "a"}]
            self.assertIn("limit-unverifiable", E([g], req(money=eur(1)), led)["reasons"], m)

    def test_negative_ledger_entry_makes_budget_unverifiable(self):
        b = act("b", "budget", issuer="operator", t=50, scope=pay_scope(res={"any": True}), max=eur(3000),
                window=[0, 1440])
        led = [reserve("x", ["g"], eur(-10 ** 6), request=req(money=eur(-10 ** 6), time=100)),
               {"op": "settle", "id": "x"}]
        out = E([grant("g"), b], req(money=eur(10)), led)
        self.assertEqual(out["decision"], "HOLD")
        self.assertIn("budget-unverifiable", out["reasons"])

    def test_count_only_chain_unaffected(self):
        g = grant("g", limits={"count": 2})
        led = [reserve("a", ["g"], eur(-5)), {"op": "settle", "id": "a"}]
        self.assertEqual(D([g], req(money=eur(1)), led), "ALLOW")


class Amendment11FormatVariants(unittest.TestCase):
    def forbid_iban(self):
        return [ANY_PAY(), act("f", "forbid", scope=pay_scope())]

    def test_iban_separators_and_nfkc(self):
        for raw in ("FR76-3000-6000-0112-3456-7890-189", "FR76.3000.6000.0112.3456.7890.189",
                    "ＦＲ７６３０００６００００１１２３４５６７８９０１８９", "iban:fr76 3000 6000 0112 3456 7890 189"):
            self.assertEqual(D(self.forbid_iban(), req(resource=raw)), "DENY", raw)

    def test_forbidden_characters_give_bottom_and_hold(self):
        for raw in ("FR763000\u200b6000011234567890189", "FR7630006000011234567890189\t",
                    "FR76\u1680" + "30006000011234567890189"):             # Cf, Cc, a Zs NFKC keeps
            out = E(self.forbid_iban(), req(resource=raw))
            self.assertEqual(out["decision"], "HOLD", raw)
            self.assertIn("restricted-unknown-field", out["reasons"])
        for raw in ("FR76\u00a03000600001123456 7890189", "FR76\u2007" + "30006000011234567890189"):
            self.assertEqual(D(self.forbid_iban(), req(resource=raw)), "DENY", raw)  # NFKC makes them U+0020

    def test_iban_pattern(self):
        out = E(self.forbid_iban(), req(resource="FR76X"))                 # too short: ⊥
        self.assertIn("restricted-unknown-field", out["reasons"])
        bad = act("f2", "forbid", scope=pay_scope(res={"eq": "iban:FR76"}))  # complete value: malformed
        self.assertIn("restriction-unreadable:f2", E([ANY_PAY(), bad])["reasons"])
        # Amendment 14: on iban a prefix is malformed unless it is exactly `iban:` (fails closed)
        pre = act("f3", "forbid", scope=pay_scope(res={"prefix": "iban:FR-76"}))
        self.assertIn("restriction-unreadable:f3", E([ANY_PAY(), pre])["reasons"])

    def test_email_and_repo_patterns(self):
        from to_cedar import canon_typed
        self.assertIsNone(canon_typed("email", "not-an-email"))
        self.assertEqual(canon_typed("email", "Bob@Example.COM"), "email:Bob@example.com")
        self.assertEqual(canon_typed("repo", "repo:org/alpha"), "repo:org/alpha")
        self.assertIsNone(canon_typed("repo", "repo:org/alpha.git/"))           # A15: would be rewritten
        self.assertIsNone(canon_typed("repo", "org/al pha"))
        self.assertIsNone(canon_typed("repo", "just-a-name"))
        self.assertIsNone(canon_typed("file", "/a/./b/../c/"))                  # A15
        self.assertEqual(canon_typed("file", "/a/c"), "file:/a/c")

    def test_attribute_steps_0a_0b(self):
        g = grant("g", scope=pay_scope(code={"eq": "RENT"}))
        self.assertEqual(D([g], req(attrs={"purpose_code": "ＲＥＮＴ"})), "HOLD")    # A15.3: NFKC changes it: ⊥
        self.assertEqual(D([g], req(attrs={"purpose_code": "RE\u200bNT"})), "HOLD")  # ⊥
        f = act("f", "forbid", scope=pay_scope(res={"any": True}, code={"eq": "RENT"}))
        out = E([ANY_PAY(), f], req(attrs={"purpose_code": "RE\u200bNT"}))
        self.assertIn("restricted-unknown-field", out["reasons"])
        bad = act("f2", "forbid", scope=pay_scope(code={"eq": "RE\u200bNT"}))
        self.assertIn("restriction-unreadable:f2", E([ANY_PAY(), bad])["reasons"])


EMAIL_DEP = dict(DEP, actions=dict(DEP["actions"], mail={"resource": "to", "resource_type": "email",
                                                         "attrs": [], "money": False},
                                  ship={"resource": "item", "resource_type": "sku", "attrs": ["role"],
                                        "money": False}))


class Amendment12CaseSemantics(unittest.TestCase):
    def mail(self, to):
        return req(action="mail", resource=to, attrs={}, money=None, purpose=None)

    def mail_scope(self, res):
        return {"actions": ["mail"], "resource": res, "attrs": {}}

    def test_email_grant_strict_local_part(self):
        g = grant("g", scope=self.mail_scope({"eq": "email:Bob@x.com"}))
        self.assertEqual(decide_cedar(EMAIL_DEP, [g], [], self.mail("Bob@X.COM"), 600), "ALLOW")  # domain
        self.assertEqual(decide_cedar(EMAIL_DEP, [g], [], self.mail("bob@x.com"), 600), "HOLD")   # local
        dep = dict(EMAIL_DEP, types={"email": {"case": "insensitive"}})
        self.assertEqual(decide_cedar(dep, [g], [], self.mail("bob@x.com"), 600), "ALLOW")

    def test_email_forbid_loose_equivalent(self):
        rec = [grant("o", scope=self.mail_scope({"any": True})),
               act("f", "forbid", scope=self.mail_scope({"eq": "email:Bob@x.com"}))]
        out = explain_cedar(EMAIL_DEP, rec, [], self.mail("bob@x.com"), 600)
        self.assertEqual(out["decision"], "HOLD")
        self.assertEqual(out["reasons"], ["restricted-equivalent-value"])
        self.assertEqual(decide_cedar(EMAIL_DEP, rec, [], self.mail("Bob@x.com"), 600), "DENY")
        sens = dict(EMAIL_DEP, types={"email": {"case": "sensitive"}})
        self.assertEqual(decide_cedar(sens, rec, [], self.mail("bob@x.com"), 600), "ALLOW")   # distinct
        ins = dict(EMAIL_DEP, types={"email": {"case": "insensitive"}})
        self.assertEqual(decide_cedar(ins, rec, [], self.mail("bob@x.com"), 600), "DENY")

    def test_attribute_case(self):
        s_any = {"actions": ["ship"], "resource": {"any": True}, "attrs": {"role": {"any": True}}}
        f = act("f", "forbid", scope={"actions": ["ship"], "resource": {"any": True},
                                      "attrs": {"role": {"eq": "admin"}}})
        q = req(action="ship", resource="sku:A1", attrs={"role": "Admin"}, money=None, purpose=None)
        rec = [grant("o", scope=s_any), f]
        out = explain_cedar(EMAIL_DEP, rec, [], q, 600)
        self.assertEqual((out["decision"], out["reasons"]), ("HOLD", ["restricted-equivalent-value"]))
        sens = dict(EMAIL_DEP, attr_types={"role": {"case": "sensitive"}})
        self.assertEqual(decide_cedar(sens, rec, [], q, 600), "ALLOW")
        ins = dict(EMAIL_DEP, attr_types={"role": {"case": "insensitive"}})
        self.assertEqual(decide_cedar(ins, rec, [], q, 600), "DENY")
        g = grant("g", scope={"actions": ["ship"], "resource": {"any": True}, "attrs": {"role": {"eq": "admin"}}})
        self.assertEqual(decide_cedar(EMAIL_DEP, [g], [], q, 600), "HOLD")      # grants: strict only
        self.assertEqual(decide_cedar(ins, [g], [], q, 600), "ALLOW")

    def test_unknown_type_and_prefix_loose(self):
        s_any = {"actions": ["ship"], "resource": {"any": True}, "attrs": {"role": {"any": True}}}
        f = act("f", "forbid", scope={"actions": ["ship"], "resource": {"eq": "sku:ABC"},
                                      "attrs": {"role": {"any": True}}})
        q = req(action="ship", resource="sku:abc", attrs={"role": "r"}, money=None, purpose=None)
        self.assertIn("restricted-equivalent-value",
                      explain_cedar(EMAIL_DEP, [grant("o", scope=s_any), f], [], q, 600)["reasons"])
        fp = act("f", "forbid", scope={"actions": ["read_file"], "resource": {"prefix": "file:/Etc"},
                                       "attrs": {}})
        rf = req(action="read_file", resource="file:/etc/passwd", attrs={}, money=None, purpose=None)
        s_rf = {"actions": ["read_file"], "resource": {"any": True}, "attrs": {}}
        self.assertIn("restricted-equivalent-value", E([grant("o", scope=s_rf), fp], rf)["reasons"])

    def test_budget_and_cap_loose(self):
        o = grant("o", scope={"actions": ["ship"], "resource": {"any": True}, "attrs": {"role": {"any": True}}})
        q = req(action="ship", resource="sku:A1", attrs={"role": "Admin"}, money=None, purpose=None)
        sc = {"actions": ["ship"], "resource": {"any": True}, "attrs": {"role": {"eq": "admin"}}}
        b = act("b", "budget", issuer="operator", t=50, scope=sc, max=eur(10), window=[0, 1440])
        c = act("c", "cap", issuer="operator", t=50, scope=sc, max=eur(10))
        self.assertEqual(explain_cedar(EMAIL_DEP, [o, b], [], q, 600)["reasons"], ["budget-unverifiable"])
        self.assertEqual(explain_cedar(EMAIL_DEP, [o, c], [], q, 600)["reasons"], ["cap-unverifiable"])

    def test_iban_insensitive_by_standard(self):
        g = grant("g", scope=pay_scope(res={"eq": "iban:fr7630006000011234567890189"}))
        self.assertEqual(D([g]), "ALLOW")

    def test_scope_revocation_overlapping_only_loosely_is_unresolved(self):
        sc = lambda v: {"actions": ["mail"], "resource": {"eq": v}, "attrs": {}}
        g = grant("g", scope=sc("email:Bob@x.com"))
        r = act("r", "revoke", t=300, scope=sc("email:bob@x.com"))
        rec = [g, r]
        rcpt = explain_revocation(EMAIL_DEP, rec, [], "r", 600)
        self.assertEqual((rcpt["outcome"], rcpt["held"], rcpt["ended"]), ("unresolved", ["g"], []))
        out = explain_cedar(EMAIL_DEP, rec, [], self.mail("Bob@x.com"), 600)
        self.assertEqual(out["decision"], "HOLD")
        self.assertIn("revocation-unresolved:r", out["reasons"])
        r_strict = act("r", "revoke", t=300, scope=sc("email:Bob@x.com"))
        self.assertEqual(explain_revocation(EMAIL_DEP, [g, r_strict], [], "r", 600)["outcome"], "effective")


class Amendment13RevocationOutcomes(unittest.TestCase):
    def test_effective_and_receipt(self):
        rc = explain_revocation(DEP, [grant("g"), act("r", "revoke", t=300, targets=["g"])], [], "r", 600)
        self.assertEqual((rc["outcome"], rc["ended"], rc["remaining"], rc["held"]), ("effective", ["g"], [], []))

    def test_partial_with_reasons(self):
        rec = [grant("g"), grant("h", issuer="operator"), act("r", "revoke", t=300, targets=["g", "h"])]
        rc = explain_revocation(DEP, rec, [], "r", 600)
        self.assertEqual(rc["outcome"], "partial")
        self.assertEqual(rc["remaining"], [{"id": "h", "reason": "insufficient-standing"}])
        self.assertEqual(E(rec)["attribution"], ["h"])                       # h still authorizes

    def test_rejected_reasons(self):
        rc = explain_revocation(DEP, [grant("g", issuer="operator"),
                                      act("r", "revoke", t=300, targets=["g"])], [], "r", 600)
        self.assertEqual((rc["outcome"], rc["held"]), ("rejected", []))
        self.assertEqual(rc["notify"], ["operator"])
        rc = explain_revocation(DEP, [grant("g"), act("r", "revoke", t=300, targets=["ghost"])], [], "r", 600)
        self.assertEqual((rc["outcome"], rc["remaining"]), ("rejected", [{"id": "ghost", "reason": "no-such-act"}]))
        rc = explain_revocation(DEP, [grant("g", valid=(0, 200)), act("r", "revoke", t=300, targets=["g"])],
                                [], "r", 600)
        self.assertEqual(rc["remaining"], [{"id": "g", "reason": "not-in-force"}])
        rc = explain_revocation(DEP, [grant("g"), act("r", "revoke", t=300, scope=pay_scope(res={"eq": IBAN2}))],
                                [], "r", 600)
        self.assertEqual((rc["outcome"], rc.get("reason")), ("rejected", "overlaps-nothing"))

    def test_outsider_rejected_outright(self):
        rec = [grant("g"), act("r", "revoke", t=300, issuer="mallory", targets=["g"])]
        rc = explain_revocation(DEP, rec, [], "r", 600)
        self.assertEqual((rc["outcome"], rc.get("reason"), rc["held"]), ("rejected", "outsider", []))
        bad = act("r", "revoke", t=300, issuer="mallory", targets=["g"], scope={"actions": "pay"})  # unreadable
        self.assertEqual(D([grant("g"), bad]), "ALLOW")                       # nothing held
        self.assertEqual(explain_revocation(DEP, [grant("g"), bad], [], "r", 600)["outcome"], "rejected")

    def test_hold_bounded_by_standing(self):
        bad = act("r", "revoke", t=300, issuer="alice", scope={"actions": "pay"})  # unreadable, every grant
        g_op, g_al = grant("g", issuer="operator"), grant("a", issuer="alice", scope=pay_scope(res={"eq": IBAN2}))
        rec = [g_op, g_al, bad]
        rc = explain_revocation(DEP, rec, [], "r", 600)
        self.assertEqual((rc["outcome"], rc["held"]), ("unresolved", ["a"]))
        self.assertEqual(rc["remaining"], [{"id": "g", "reason": "insufficient-standing"}])
        self.assertEqual(D(rec), "ALLOW")                                      # g not held
        out = E(rec, req(resource=IBAN2))
        self.assertEqual((out["decision"], out["reasons"]), ("HOLD", ["revocation-unresolved:r"]))

    def test_unresolved_settled_by_readable_revoke_or_regrant(self):
        g = grant("g")
        bad = act("r", "revoke", t=300, targets=["g"], scope={"actions": "pay"})
        self.assertEqual(D([g, bad]), "HOLD")
        fix_other = act("r2", "revoke", t=400, targets=["nothing"])           # same issuer repairs it
        self.assertEqual(D([g, bad, fix_other]), "ALLOW")
        self.assertEqual(explain_revocation(DEP, [g, bad, fix_other], [], "r", 600)["held"], [])
        fix_g = act("r2", "revoke", t=400, targets=["g"])
        self.assertEqual(D([g, bad, fix_g]), "HOLD")                          # settled by ending g
        self.assertEqual(E([g, bad, fix_g])["reasons"], ["no-authorizing-grant"])
        regrant = grant("g2", t=500)
        self.assertEqual(E([g, bad, regrant])["attribution"], ["g2"])          # issued after r: not held

    def test_delegation_standing_for_holds(self):
        g = grant("g", issuer="operator", subject="agent-1", transferable=True)
        d = delegate("d", "g", subject="agent-2")
        bad_agent = {"id": "r", "op": "revoke", "issuer": "agent-1", "t": 300, "assurance": "confirmed",
                     "targets": ["d"], "scope": {"actions": "pay"}}
        rc = explain_revocation(DEP, [g, d, bad_agent], [], "r", 600)
        self.assertEqual((rc["outcome"], rc["held"]), ("unresolved", ["d"]))
        self.assertEqual(D([g, d, bad_agent], req(agent="agent-2")), "HOLD")
        bad_user = dict(bad_agent, issuer="alice")                             # rank 1 < operator's 2
        self.assertEqual(D([g, d, bad_user], req(agent="agent-2")), "ALLOW")

    def test_translate_invariant_with_held_grants(self):
        rec = [grant("g"), act("r", "revoke", t=300, targets=["g"], scope={"actions": "pay"})]
        text, ents, creq = translate(DEP, rec, [], req(), 600)
        self.assertFalse(cedarpy.is_authorized(creq, text, ents).allowed)
        self.assertNotIn("permit_held", text)


def _keypair():
    from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
    from cryptography.hazmat.primitives import serialization
    sk = Ed25519PrivateKey.generate()
    pk = sk.public_key().public_bytes(serialization.Encoding.Raw, serialization.PublicFormat.Raw).hex()
    return sk, pk


def _sign(sk, act_):
    body = json.dumps({k: v for k, v in act_.items() if k != "sig"}, sort_keys=True, separators=(",", ":"),
                      ensure_ascii=False).encode("utf-8")
    return dict(act_, sig=sk.sign(body).hex())


class Amendment15IdentityPreserved(unittest.TestCase):
    def rf(self, raw):
        return req(action="read_file", resource=raw, attrs={}, money=None, purpose=None)

    def test_ligature_path_is_bottom(self):
        s = {"actions": ["read_file"], "resource": {"eq": "file:/srv/public/file.txt"}, "attrs": {}}
        g = grant("g", scope=s)
        self.assertEqual(D([g], self.rf("file:/srv/public/file.txt")), "ALLOW")
        self.assertEqual(D([g], self.rf("/srv/public/\ufb01le.txt")), "HOLD")      # ﬁ ligature: ⊥
        self.assertEqual(D([g], self.rf("/srv/public/file.txt ")), "HOLD")          # trailing space: ⊥
        self.assertEqual(D([g], self.rf("/srv//public/file.txt")), "HOLD")          # `//`: ⊥

    def test_act_value_that_would_be_rewritten_is_malformed(self):
        for v in ("file:/srv/public/", "file:/srv/./public", "file:/srv/\ufb01le"):
            s = {"actions": ["read_file"], "resource": {"eq": v}, "attrs": {}}
            self.assertIn("g", E([grant("g", scope=s)])["invalid"], v)
        f = act("f", "forbid", scope={"actions": ["read_file"], "resource": {"eq": "file:/etc/passwd/"},
                                      "attrs": {}})
        s_any = {"actions": ["read_file"], "resource": {"any": True}, "attrs": {}}
        self.assertIn("restriction-unreadable:f", E([grant("o", scope=s_any), f], self.rf("/tmp/x"))["reasons"])
        r = {"actions": ["grant_repo_access"], "resource": {"eq": "repo:org/alpha.git"},
             "attrs": {"user": {"any": True}, "role": {"any": True}}}
        self.assertIn("g", E([grant("g", scope=r)])["invalid"])

    def test_allowed_changes(self):
        mail = lambda to: req(action="mail", resource=to, attrs={}, money=None, purpose=None)
        g = grant("g", scope={"actions": ["mail"], "resource": {"eq": "email:Bob@x.com"}, "attrs": {}})
        self.assertEqual(decide_cedar(EMAIL_DEP, [g], [], mail(" email: Bob@X.COM"), 600), "ALLOW")
        self.assertEqual(decide_cedar(EMAIL_DEP, [g], [], mail("Ｂob@x.com"), 600), "HOLD")  # fullwidth local
        ins = dict(EMAIL_DEP, types={"sku": {"case": "insensitive"}})
        gs = grant("s", scope={"actions": ["ship"], "resource": {"eq": "sku:abc"}, "attrs": {"role": {"any": True}}})
        q = req(action="ship", resource="SKU:ABC", attrs={"role": "r"}, money=None, purpose=None)
        self.assertEqual(decide_cedar(ins, [gs], [], q, 600), "ALLOW")         # insensitive lower-casing

    def test_iban_keeps_its_normalization(self):
        self.assertEqual(D([grant("g")], req(resource="ＦＲ76-3000.6000 0112 3456 7890 189 ")), "ALLOW")

    def test_attribute_nfkc_change_is_bottom_or_malformed(self):
        f = act("f", "forbid", scope=pay_scope(res={"any": True}, code={"eq": "RENT"}))
        out = E([ANY_PAY(), f], req(attrs={"purpose_code": "ＲＥＮＴ"}))
        self.assertIn("restricted-unknown-field", out["reasons"])
        bad = act("f2", "forbid", scope=pay_scope(code={"eq": "ＲＥＮＴ"}))
        self.assertIn("restriction-unreadable:f2", E([ANY_PAY(), bad])["reasons"])


class Amendment14Prefix(unittest.TestCase):
    def test_forbid_prefix_on_iban_fails_closed(self):
        f = act("f", "forbid", scope=pay_scope(res={"prefix": "iban:FR"}))
        out = E([ANY_PAY(), f])
        self.assertIn("f", out["invalid"])
        self.assertEqual(out["decision"], "HOLD")
        self.assertIn("restriction-unreadable:f", out["reasons"])

    def test_type_only_prefix_covers_every_id(self):
        f = act("f", "forbid", scope=pay_scope(res={"prefix": "iban:"}))
        self.assertEqual(E([ANY_PAY(), f])["invalid"], {})
        self.assertEqual(D([ANY_PAY(), f]), "DENY")
        self.assertEqual(D([ANY_PAY(), f], req(resource=IBAN2)), "DENY")
        g = grant("g", scope=pay_scope(res={"prefix": "IBAN:"}))
        self.assertEqual(D([g], req(resource=IBAN2)), "ALLOW")

    def test_grant_prefix_on_other_type_confers_nothing(self):
        g = grant("g", scope=pay_scope(res={"prefix": "iban:FR76"}))
        out = E([g])
        self.assertIn("g", out["invalid"])
        self.assertEqual(out["decision"], "HOLD")

    def test_file_and_repo_prefixes_still_well_formed(self):
        s = {"actions": ["read_file"], "resource": {"prefix": "file:/home/a"}, "attrs": {}}
        self.assertEqual(E([grant("g", scope=s)])["invalid"], {})
        r = {"actions": ["grant_repo_access"], "resource": {"prefix": "repo:org"},
             "attrs": {"user": {"any": True}, "role": {"any": True}}}
        rq = req(action="grant_repo_access", resource="repo:org/alpha", attrs={"user": "u", "role": "r"},
                 money=None, purpose=None)
        self.assertEqual(D([grant("g", scope=r)], rq), "ALLOW")

    def test_prefix_on_attribute_or_purpose_malformed(self):
        self.assertIn("g", E([grant("g", scope=pay_scope(code={"prefix": "RE"}))])["invalid"])
        self.assertIn("h", E([grant("h", scope=pay_scope(purpose={"prefix": "rent"}))])["invalid"])
        f = act("f", "forbid", scope=pay_scope(res={"any": True}, code={"prefix": "RE"}))
        self.assertIn("restriction-unreadable:f", E([ANY_PAY(), f])["reasons"])


class Amendment8ByteFormats(unittest.TestCase):
    def test_rfc8032_vectors(self):
        from to_cedar import ed25519_verify
        pk = bytes.fromhex("d75a980182b10ab7d54bfed3c964073a0ee172f3daa62325af021a68f707511a")
        sig = bytes.fromhex("e5564300c360ac729086e2cc806e828a84877f1eb8e5d974d873e065224901555fb8821590a33bacc61e39701cf9b46bd25bf5f0595bbe24655141438e7a100b")
        self.assertTrue(ed25519_verify(pk, b"", sig))
        self.assertFalse(ed25519_verify(pk, b"\x00", sig))
        pk2 = bytes.fromhex("3d4017c3e843895a92b70aa74d1b7ebc9c982ccf2ec4968cc0cd55f12af4660c")
        sig2 = bytes.fromhex("92a009a9f0d4cab8720e820b5f642540a2b27b5416503f8fb3762223ebdb69da085ac1e43e15996e458f3613d0f11d8c387b2eaeb4302aeeb00d291612bb0c00")
        self.assertTrue(ed25519_verify(pk2, b"\x72", sig2))

    def test_signed_grant_verifies_without_hook(self):
        sk, pk = _keypair()
        dep = dict(DEP, principals=dict(DEP["principals"], alice={"role": "user", "rank": 1, "key": pk}))
        g = _sign(sk, grant("g", assurance="authenticated", scope=pay_scope(purpose={"eq": "rent"})))
        self.assertEqual(decide_cedar(dep, [g], [], req(), 600), "ALLOW")
        tampered = dict(g, limits={"per_call": eur(10 ** 9)})
        self.assertEqual(decide_cedar(dep, [tampered], [], req(), 600), "HOLD")
        upper = dict(g, sig=g["sig"].upper())                                      # not lower-case hex
        self.assertEqual(decide_cedar(dep, [upper], [], req(), 600), "HOLD")
        nonascii = _sign(sk, grant("g", assurance="authenticated", note="cafe\u0301 \u00e9"))
        self.assertEqual(decide_cedar(dep, [nonascii], [], req(), 600), "ALLOW")  # non-ASCII as itself

    def test_signed_confirmed_act_with_bad_signature_invalid(self):
        sk, pk = _keypair()
        dep = dict(DEP, principals=dict(DEP["principals"], alice={"role": "user", "rank": 1, "key": pk}))
        f = _sign(sk, act("f", "forbid", scope=pay_scope()))
        self.assertEqual(decide_cedar(dep, [grant("g"), f], [], req(), 600), "DENY")
        forged = dict(f, scope=pay_scope(res={"eq": IBAN2}))
        out = explain_cedar(dep, [grant("g"), forged], [], req(), 600)
        self.assertIn("f", out["invalid"])
        self.assertIn("restriction-unreadable:f", out["reasons"])                 # fails closed

    def test_hook_overrides(self):
        g = grant("g", assurance="authenticated", sig="anything")
        dep = dict(DEP, verify=lambda a, key: True)
        self.assertEqual(decide_cedar(dep, [g], [], req(), 600), "ALLOW")

    def test_ledger_chain(self):
        g = grant("g", limits={"count": 5})
        led = seal([reserve("a", ["g"], eur(5)), {"op": "settle", "id": "a"}])
        self.assertEqual(to_cedar.decide_cedar(DEP, [g], led, req(), 600), "ALLOW")
        self.assertTrue(to_cedar.ledger_chain_ok(led))
        for bad in ([dict(led[0], money=eur(1)), led[1]],                       # entry edited
                    [led[1], led[0]],                                           # reordered
                    [led[0]] + [dict(led[1], prev="0" * 64)],                   # broken link
                    led[1:],                                                    # first entry dropped
                    [reserve("a", ["g"], eur(5))]):                             # no chain at all
            out = to_cedar.explain_cedar(DEP, [g], bad, req(), 600)
            self.assertEqual((out["decision"], out["reasons"]), ("HOLD", ["ledger-unverifiable"]))
            text, ents, creq = to_cedar.translate(DEP, [g], bad, req(), 600)
            self.assertFalse(cedarpy.is_authorized(creq, text, ents).allowed)
        self.assertTrue(to_cedar.ledger_chain_ok([]))

    def test_tampered_ledger_holds_even_a_deny(self):
        f = act("f", "forbid", scope=pay_scope())
        self.assertEqual(to_cedar.decide_cedar(DEP, [grant("g"), f], [{"op": "settle", "id": "x"}], req(), 600),
                         "HOLD")


class Amendment7StricterChecks(unittest.TestCase):
    def fails_closed(self, forbid_scope):
        f = act("f", "forbid", scope=forbid_scope)
        out = E([grant("g"), f])
        self.assertIn("f", out["invalid"])
        self.assertEqual(out["decision"], "HOLD")
        self.assertIn("restriction-unreadable:f", out["reasons"])

    def test_a_untyped_resource(self):
        self.fails_closed(pay_scope(res={"eq": "FR7630006000011234567890189"}))

    def test_b_resource_type_not_declared_by_scope_actions(self):
        self.fails_closed(pay_scope(res={"eq": "repo:org/alpha"}))
        self.fails_closed(pay_scope(res={"in": [IBAN, "repo:org/alpha"]}))
        self.fails_closed(pay_scope(res={"prefix": "file:/home"}))

    def test_b_type_of_any_action_in_scope_is_accepted(self):
        s = {"actions": ["pay", "grant_repo_access"], "resource": {"eq": "repo:org/alpha"},
             "attrs": {"purpose_code": {"any": True}, "user": {"any": True}, "role": {"any": True}}}
        out = E([grant("g"), act("f", "forbid", scope=s)])
        self.assertEqual((out["invalid"], out["decision"]), ({}, "ALLOW"))   # valid; matches nothing here

    def test_c_purpose_not_string(self):
        self.fails_closed(pay_scope(purpose={"eq": 3}))
        self.fails_closed(pay_scope(purpose={"in": ["rent", 3]}))

    def test_file_id_absolute_and_nonempty_id(self):
        rf = {"actions": ["read_file"], "resource": {"prefix": "file:home/a"}, "attrs": {}}
        self.assertIn("g", E([grant("g", scope=rf)])["invalid"])
        self.fails_closed(pay_scope(res={"eq": "iban:"}))

    def test_malformed_grant_resource_is_ignored(self):
        out = E([grant("g", scope=pay_scope(res={"eq": "repo:org/alpha"}))])
        self.assertIn("g", out["invalid"])
        self.assertEqual(out["decision"], "HOLD")

    def test_targets_and_supersedes_list_of_strings(self):
        self.assertIn("r", E([grant("g"), act("r", "revoke", targets=["g", 7])])["invalid"])
        self.assertIn("r", E([grant("g"), act("r", "revoke", targets="g")])["invalid"])
        self.assertIn("l", E([grant("g"), act("l", "lift", targets=[["f"]])])["invalid"])
        self.assertIn("h", E([grant("g"), grant("h", supersedes=[1])])["invalid"])

    def test_other_amendment7_shapes(self):
        for bad in (grant("x1", limits={"per_call": eur(5), "daily": eur(9)}),
                    grant("x2", limits=[eur(5)]),
                    grant("x3", transferable="yes"),
                    grant("x4", limits={"per_call": {"amount": 5, "currency": "eur"}}),
                    grant("x5", valid=(0.0, 10.0)),
                    grant("x6", scope=dict(pay_scope(), attrs=[["purpose_code", {"any": True}]]))):
            self.assertIn(bad["id"], E([bad])["invalid"], bad)
        g = grant("x7")
        del g["valid"]
        self.assertIn("x7", E([g])["invalid"])
        self.fails_closed("not an object")


class S5Restrictions(unittest.TestCase):
    def test_needed_names_bottom_fields(self):
        g = grant("g", scope=pay_scope(res={"any": True}, code={"any": True}))
        f = act("f", "forbid", scope=pay_scope(res={"eq": IBAN}, code={"eq": "RENT"}, purpose={"eq": "rent"}))
        out = E([g, f], req(resource=None, attrs={}, purpose=None))
        self.assertEqual(out["decision"], "HOLD")
        self.assertEqual(out["needed"], ["resource", "attrs.purpose_code", "purpose"])
        self.assertEqual(E([g, f], req(action="nope"))["needed"][0], "action")
        self.assertEqual(E([g])["needed"], [])

    def test_user_forbid_over_operator_grant_denies(self):
        rec = [grant("g", issuer="operator"), act("f", "forbid", scope=pay_scope())]
        self.assertEqual(D(rec), "DENY")

    def test_inferred_forbid_holds(self):
        rec = [grant("g", issuer="operator"), act("f", "forbid", assurance="inferred", scope=pay_scope())]
        out = E(rec)
        self.assertEqual(out["decision"], "HOLD")
        self.assertIn("restricted-inferred", out["reasons"])

    def test_lifts(self):
        g = grant("g", issuer="operator")
        f_user = act("f", "forbid", t=200, scope=pay_scope())
        self.assertEqual(D([g, f_user, act("l", "lift", t=300, targets=["f"])]), "ALLOW")
        self.assertEqual(D([g, f_user, act("l", "lift", t=300, issuer="operator", targets=["f"])]), "ALLOW")
        self.assertEqual(D([g, f_user, act("l", "lift", t=300, issuer="bob", targets=["f"])]), "DENY")
        f_op = act("f", "forbid", t=200, issuer="operator", scope=pay_scope())
        self.assertEqual(D([g, f_op, act("l", "lift", t=300, issuer="alice", targets=["f"])]), "DENY")
        self.assertEqual(D([g, f_user, act("l", "lift", t=700, targets=["f"])]), "DENY")  # after tau

    def test_forbid_valid_window(self):
        rec = [grant("g"), act("f", "forbid", scope=pay_scope(), valid=[100, 600])]
        self.assertEqual(D(rec, tau=600), "ALLOW")
        self.assertEqual(D(rec, tau=599), "DENY")

    def test_forbid_on_unknown_field_never_allows(self):
        g = grant("g", scope=pay_scope(res={"any": True}))
        f = act("f", "forbid", scope=pay_scope(res={"eq": IBAN}))
        q = req(resource=None)
        out = E([g, f], q)
        self.assertEqual(out["decision"], "HOLD")
        self.assertIn("restricted-unknown-field", out["reasons"])
        self.assertEqual(D([g], q), "ALLOW")                      # ⊥ matches the grant's any

    def test_amendment1_inferred_forbid_unknown_field(self):
        g = grant("g", scope=pay_scope(res={"any": True}))
        f = act("f", "forbid", assurance="inferred", scope=pay_scope(res={"eq": IBAN}))
        out = E([g, f], req(resource=None))
        self.assertEqual(out["decision"], "HOLD")
        self.assertEqual(out["reasons"], ["restricted-unknown-field"])

    def test_amendment1_unknown_action_may_match(self):
        g = grant("g")
        f = act("f", "forbid", scope=pay_scope())
        self.assertIn("restricted-unknown-field", E([g, f], req(action="nope"))["reasons"])

    def test_amendment1_budget_and_cap_may_match(self):
        g = grant("g", scope=pay_scope(code={"any": True}))
        q = req(attrs={})                                           # purpose_code ⊥
        b = act("b", "budget", issuer="operator", t=50, scope=pay_scope(code={"eq": "RENT"}),
                max=eur(10 ** 6), window=[0, 1440])
        out = E([g, b], q)
        self.assertEqual((out["decision"], out["reasons"]), ("HOLD", ["budget-unverifiable"]))
        c = act("c", "cap", issuer="operator", t=50, scope=pay_scope(code={"eq": "RENT"}), max=eur(10 ** 6))
        out = E([g, c], q)
        self.assertEqual((out["decision"], out["reasons"]), ("HOLD", ["cap-unverifiable"]))
        q2 = dict(q, confirmation={"assurance": "confirmed", "request": dict(q)})
        self.assertEqual(D([g, c], q2), "HOLD")                     # §7.0 has no confirmation exception
        self.assertEqual(D([g, c], req()), "ALLOW")                 # known and under the cap

    def test_forbid_on_other_action_irrelevant(self):
        s = {"actions": ["read_file"], "resource": {"any": True}, "attrs": {}}
        self.assertEqual(D([grant("g"), act("f", "forbid", scope=s)]), "ALLOW")


class S6Delegation(unittest.TestCase):
    def root(self, **kw):
        kw.setdefault("subject", "agent-1")
        kw.setdefault("transferable", True)
        return grant("g", **kw)

    def test_effective_delegation(self):
        out = E([self.root(), delegate("d", "g")], req(agent="agent-2"))
        self.assertEqual(out["decision"], "ALLOW")
        self.assertEqual(out["attribution"], ["d", "g"])
        self.assertEqual(D([self.root(), delegate("d", "g")], req(agent="agent-3")), "HOLD")

    def test_non_transferable_parent(self):
        self.assertEqual(D([self.root(transferable=False), delegate("d", "g")], req(agent="agent-2")), "HOLD")

    def test_delegation_not_held_by_issuer(self):
        self.assertEqual(D([self.root(), delegate("d", "g", issuer="agent-9")], req(agent="agent-2")), "HOLD")

    def test_attenuation_scope(self):
        wide = pay_scope(res={"any": True})
        self.assertEqual(D([self.root(), delegate("d", "g", scope=wide)], req(agent="agent-2")), "HOLD")

    def test_attenuation_limits_absent_is_unbounded(self):
        r = self.root(limits={"per_call": eur(5000)})
        self.assertEqual(D([r, delegate("d", "g")], req(agent="agent-2")), "HOLD")
        self.assertEqual(D([r, delegate("d", "g", limits={"per_call": eur(5000)})], req(agent="agent-2")), "ALLOW")
        self.assertEqual(D([r, delegate("d", "g", limits={"per_call": eur(6000)})], req(agent="agent-2")), "HOLD")

    def test_attenuation_valid(self):
        r = self.root(valid=(0, 1000))
        self.assertEqual(D([r, delegate("d", "g", valid=(0, 2000))], req(agent="agent-2")), "HOLD")

    def test_cascade_on_root_revocation(self):
        rec = [self.root(), delegate("d", "g"), act("r", "revoke", t=300, targets=["g"])]
        self.assertEqual(D(rec, req(agent="agent-2")), "HOLD")

    def test_cascade_on_root_expiry(self):
        rec = [self.root(valid=(0, 1000)), delegate("d", "g", valid=(0, 1000))]
        self.assertEqual(D(rec, req(agent="agent-2"), tau=999), "ALLOW")
        self.assertEqual(D(rec, req(agent="agent-2"), tau=1000), "HOLD")

    def test_revoke_by_delegator_ends_delegation(self):
        rec = [self.root(), delegate("d", "g"), act("r", "revoke", t=300, issuer="agent-1", targets=["d"])]
        self.assertEqual(D(rec, req(agent="agent-2")), "HOLD")
        rec2 = [self.root(), delegate("d", "g"), act("r", "revoke", t=300, issuer="agent-7", targets=["d"])]
        self.assertEqual(D(rec2, req(agent="agent-2")), "ALLOW")

    def test_second_level_delegation_needs_transferable_delegation(self):
        rec = [self.root(), delegate("d", "g"), delegate("e", "d", issuer="agent-2", subject="agent-3", t=160)]
        self.assertEqual(D(rec, req(agent="agent-3")), "HOLD")
        rec[1] = delegate("d", "g", transferable=True)
        self.assertEqual(E(rec, req(agent="agent-3"))["attribution"], ["e", "d", "g"])

    def test_chain_consumption_root_count(self):
        r = self.root(limits={"count": 2})
        d1 = delegate("d1", "g", limits={"count": 2})
        d2 = delegate("d2", "g", subject="agent-3", limits={"count": 2})
        led = [reserve("x1", ["d1", "g"], eur(10)), reserve("x2", ["d1", "g"], eur(10))]
        self.assertEqual(D([r, d1, d2], req(agent="agent-3"), led), "HOLD")   # root exhausted
        self.assertEqual(D([r, d1, d2], req(agent="agent-3"), led[:1]), "ALLOW")


class S7Decision(unittest.TestCase):
    def test_budget_exhausted(self):
        b = act("b", "budget", issuer="operator", t=50, scope=pay_scope(res={"any": True}), max=eur(3000),
                window=[0, 1440])
        led = [reserve("x1", ["g"], eur(2500), request=req(money=eur(2500), time=100)),
               {"op": "settle", "id": "x1"}]
        out = E([grant("g"), b], req(money=eur(600)), led)
        self.assertEqual(out["decision"], "HOLD")
        self.assertIn("budget-exhausted", out["reasons"])
        self.assertEqual(D([grant("g"), b], req(money=eur(500)), led), "ALLOW")
        self.assertEqual(D([grant("g"), b], req(money=eur(600)), led, tau=1440), "ALLOW")  # outside window

    def test_budget_counts_entries_from_any_grant(self):
        b = act("b", "budget", issuer="operator", t=50, scope=pay_scope(res={"any": True}), max=eur(3000),
                window=[0, 1440])
        led = [reserve("x1", ["other"], eur(2500), request=req(money=eur(2500), time=100)),
               {"op": "settle", "id": "x1"}]
        self.assertEqual(D([grant("g"), b], req(money=eur(600)), led), "HOLD")

    def test_budget_unverifiable(self):
        b = act("b", "budget", issuer="operator", t=50, scope=pay_scope(), max=eur(3000), window=[0, 1440])
        out = E([grant("g"), b], req(money={"amount": 1, "currency": "USD"}))
        self.assertEqual(out["decision"], "HOLD")
        self.assertIn("budget-unverifiable", out["reasons"])

    CAP = staticmethod(lambda: act("c", "cap", issuer="operator", t=50, scope=pay_scope(res={"any": True}),
                                   max=eur(500)))

    @staticmethod
    def confirmation(id="k", money=None, purpose="rent", code="RENT", assurance="confirmed", **kw):
        s = {"actions": ["pay"], "resource": {"eq": IBAN}, "attrs": {"purpose_code": {"eq": code}}}
        if purpose is not None:
            s["purpose"] = {"eq": purpose}
        lim = kw.pop("limits", {"per_call": money or eur(1000), "count": 1})
        return grant(id, t=300, scope=s, limits=lim, assurance=assurance, **kw)

    def test_cap_and_confirmation_grant(self):
        # Amendment 9.1: the confirmation is a grant in force with an exact scope, per_call == money, count 1
        c, q = self.CAP(), req(money=eur(1000))
        out = E([grant("g"), c], q)
        self.assertEqual(out["decision"], "HOLD")
        self.assertIn("over-cap", out["reasons"])
        self.assertEqual(D([grant("g"), c, self.confirmation()], q), "ALLOW")
        self.assertEqual(D([c, self.confirmation()], q), "ALLOW")              # the confirmation also authorizes
        q_old = dict(q, confirmation={"assurance": "confirmed", "request": dict(q)})
        self.assertEqual(D([grant("g"), c], q_old), "HOLD")                    # request objects no longer count

    def test_confirmation_must_be_exact(self):
        c, q, g = self.CAP(), req(money=eur(1000)), grant("g")
        bad = [self.confirmation(money=eur(999)),                               # per_call differs
               self.confirmation(limits={"per_call": eur(1000), "count": 2}),
               self.confirmation(limits={"per_call": eur(1000)}),              # no count
               self.confirmation(purpose=None),                                # q.purpose is rent
               self.confirmation(code="OTHER"),
               self.confirmation(assurance="inferred"),
               self.confirmation(subject="agent-9"),
               self.confirmation(valid=(0, 600))]                              # not in force at 600
        for k in bad:
            self.assertEqual(D([g, c, k], q), "HOLD", k)
        self.assertEqual(D([g, c, self.confirmation(subject="agent-1")], q), "ALLOW")
        dep = dict(DEP, cap_confirmation_level="authenticated")
        self.assertEqual(decide_cedar(dep, [g, c, self.confirmation()], [], q, 600), "HOLD")

    def test_confirmation_with_bottom_purpose_has_no_purpose_clause(self):
        c, g = self.CAP(), grant("g")
        q = req(money=eur(1000), purpose=None)
        self.assertEqual(D([g, c, self.confirmation(purpose=None)], q), "ALLOW")
        self.assertEqual(D([g, c, self.confirmation()], q), "HOLD")

    def test_confirmation_is_single_use(self):
        # Amendment 9.10: a spent count of 1 no longer confirms
        c, g, q = self.CAP(), grant("g"), req(money=eur(1000))
        rec = [g, c, self.confirmation()]
        self.assertEqual(D(rec, q), "ALLOW")
        spent = [reserve("x", ["k"], eur(1000), expires=10 ** 6), {"op": "settle", "id": "x"}]
        out = E(rec, q, spent)
        self.assertEqual(out["decision"], "HOLD")
        self.assertIn("over-cap", out["reasons"])
        released = [reserve("x", ["k"], eur(1000), expires=10 ** 6), {"op": "release", "id": "x"}]
        self.assertEqual(D(rec, q, released), "ALLOW")
        lapsed = [reserve("x", ["k"], eur(1000), expires=500)]
        self.assertEqual(D(rec, q, lapsed), "ALLOW")

    def test_confirmation_spent_through_attribution_amendment9_14(self):
        c, g, q = self.CAP(), grant("g", t=100), req(money=eur(1000))
        rec = [g, c, self.confirmation(id="k")]                   # general grant earlier than k
        out = E(rec, q)
        self.assertEqual(out["decision"], "ALLOW")
        self.assertEqual(out["attribution"], ["g", "k"])          # k appended after the authorizing chain
        led = [{"op": "reserve", "id": "x", "request": q, "chain": out["attribution"], "money": eur(1000),
                "expires": 660}]
        out2 = E(rec, q, led)                                     # the identical repeat
        self.assertEqual(out2["decision"], "HOLD")
        self.assertIn("over-cap", out2["reasons"])
        led.append({"op": "settle", "id": "x"})
        self.assertEqual(D(rec, q, led, tau=10 ** 4 - 1), "HOLD")  # still spent once settled

    def test_confirmation_not_appended_when_not_needed(self):
        c, g = self.CAP(), grant("g", t=100)
        rec = [g, c, self.confirmation(id="k", money=eur(400))]
        self.assertEqual(E(rec, req(money=eur(400)))["attribution"], ["g"])   # under the cap

    def test_earliest_confirmation_used_and_no_duplicate(self):
        c, q = self.CAP(), req(money=eur(1000))
        k1 = self.confirmation(id="k1")
        k2 = dict(self.confirmation(id="k0"), t=300)              # same t, later position
        out = E([grant("g", t=100), c, k1, k2], q)
        self.assertEqual(out["attribution"], ["g", "k1"])
        self.assertEqual(E([c, self.confirmation(id="k")], q)["attribution"], ["k"])

    def test_confirmation_total_limit_must_admit(self):
        c, g, q = self.CAP(), grant("g"), req(money=eur(1000))
        k = self.confirmation(limits={"per_call": eur(1000), "count": 1, "total": eur(999)})
        self.assertEqual(D([g, c, k], q), "HOLD")

    def test_cap_unverifiable_not_resolved_by_confirmation(self):
        c, g = self.CAP(), grant("g")
        usd = {"amount": 1000, "currency": "USD"}
        q = req(money=usd)
        out = E([g, c, self.confirmation(money=usd)], q)
        self.assertEqual(out["decision"], "HOLD")
        self.assertIn("cap-unverifiable", out["reasons"])

    def test_conflict_confirmed_forbid_denies(self):
        for lvl in ("confirmed", "authenticated"):
            f = act("f", "forbid", issuer="alice", t=100, assurance=lvl, scope=pay_scope(),
                    **({"sig": "s"} if lvl == "authenticated" else {}))
            dep = dict(DEP, verify=lambda a, key: True)
            out = explain_cedar(dep, [f, grant("g", issuer="bob", t=200)], [], req(), 600)
            self.assertEqual(out["decision"], "DENY", lvl)
            self.assertIn("conflict(bob, alice)", out["reasons"])

    def test_conflict_inferred_forbid_holds_amendment2(self):
        f = act("f", "forbid", issuer="alice", t=100, assurance="inferred", scope=pay_scope())
        g = grant("g", issuer="bob", t=200)
        out = E([f, g])
        self.assertEqual(out["decision"], "HOLD")
        self.assertIn("restricted-inferred", out["reasons"])
        self.assertIn("conflict(bob, alice)", out["reasons"])
        f_conf = dict(f, assurance="confirmed")                    # confirming the forbid makes it DENY
        self.assertEqual(D([f_conf, g]), "DENY")
        g_op = grant("g", issuer="operator", t=200)
        self.assertEqual(D([f, g_op]), "HOLD")                     # not equal rank: inferred forbid holds
        g_early = grant("g", issuer="bob", t=50)
        self.assertEqual(D([f, g_early]), "HOLD")                  # grant before the forbid

    def test_no_grant_holds(self):
        self.assertEqual(D([]), "HOLD")

    def test_attribution_earliest_t_then_id(self):
        out = E([grant("z", t=100), grant("a", t=100), grant("m", t=90)])
        self.assertEqual(out["attribution"], ["m"])
        out = E([grant("z", t=100), grant("a", t=100)])
        self.assertEqual(out["attribution"], ["a"])


class TranslateIsCedar(unittest.TestCase):
    """The single policy set from translate(), evaluated once by Cedar, allows iff decide says ALLOW."""

    def scenarios(self):
        g = grant("g", issuer="operator", limits={"per_call": eur(5000), "count": 3})
        yield [g], req(), []
        yield [g, act("f", "forbid", scope=pay_scope())], req(), []
        yield [g, act("f", "forbid", assurance="inferred", scope=pay_scope())], req(), []
        yield [g], req(money=eur(9000)), []
        yield [g], req(), [reserve("x%d" % i, ["g"], eur(1)) for i in range(3)]
        yield [g, act("c", "cap", issuer="operator", t=50, scope=pay_scope(), max=eur(10))], req(), []
        yield [g], req(resource=None), []

    def test_translate_agrees_with_decide(self):
        for rec, q, led in self.scenarios():
            text, ents, creq = translate(DEP, rec, led, q, 600)
            r = cedarpy.is_authorized(creq, text, ents)
            self.assertEqual(r.diagnostics.errors, [])
            self.assertEqual(r.allowed, decide_cedar(DEP, rec, led, q, 600) == "ALLOW", text)

    def test_translate_uses_permit_and_forbid(self):
        rec = [grant("g"), act("f", "forbid", scope=pay_scope(res={"eq": IBAN2}))]
        text, _, creq = translate(DEP, rec, [], req(), 600)
        self.assertIn("permit(", text)
        self.assertIn("forbid(", text)
        self.assertEqual(creq["context"]["amount"], 1000)
        self.assertEqual(creq["context"]["currency"], "EUR")


if __name__ == "__main__":
    unittest.main()
