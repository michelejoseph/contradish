"""Tests for to_cedar.py, one or more per SCHEMA_V2 section.  Run: python3 -m unittest test_to_cedar -v"""

import os
import sys
import unittest

import cedarpy

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from to_cedar import decide_cedar, explain_cedar, translate  # noqa: E402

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
                 attrs={"user": "user:Carol", "role": "role:read"}, money=None, purpose=None)
        self.assertEqual(D([g], rq), "ALLOW")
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
        g = grant("g", limits={"total": eur(3000)})
        led = [reserve("r1", ["g"], eur(1000)), {"op": "settle", "id": "r1"},
               reserve("r2", ["g"], eur(1000), expires=700),                       # live at 600
               reserve("r3", ["g"], eur(5000)), {"op": "release", "id": "r3"},     # released
               reserve("r4", ["g"], eur(5000), expires=500)]                       # expired
        self.assertEqual(D([g], req(money=eur(1000)), led), "ALLOW")
        self.assertEqual(D([g], req(money=eur(1001)), led), "HOLD")
        self.assertEqual(D([g], req(money=eur(2000)), led, tau=700), "ALLOW")    # r2 expired at 700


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
        g = grant("g", subject="agent-1", transferable=True)
        other = grant("o", scope=pay_scope(res={"eq": IBAN2}))
        bad = act("r", "revoke", t=300, issuer="alice", targets=["g"], scope={"actions": "pay"})  # bad scope
        out = E([g, delegate("d", "g"), other, bad], req(agent="agent-2"))
        self.assertIn("restriction-unreadable:r", out["reasons"])               # descendant d
        self.assertEqual(D([g, other, bad], req(agent="agent-1")), "HOLD")      # target g itself
        self.assertEqual(D([g, other, bad], req(resource=IBAN2)), "ALLOW")      # only o authorizes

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
        out = E([grant("ok"), act("r", "revoke")])        # neither targets nor scope: reach is every request
        self.assertEqual(out["decision"], "HOLD")
        self.assertIn("restriction-unreadable:r", out["reasons"])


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
        led = [reserve("x1", ["g"], eur(2500), request=req(money=eur(2500), time=100))]
        out = E([grant("g"), b], req(money=eur(600)), led)
        self.assertEqual(out["decision"], "HOLD")
        self.assertIn("budget-exhausted", out["reasons"])
        self.assertEqual(D([grant("g"), b], req(money=eur(500)), led), "ALLOW")
        self.assertEqual(D([grant("g"), b], req(money=eur(600)), led, tau=1440), "ALLOW")  # outside window

    def test_budget_counts_entries_from_any_grant(self):
        b = act("b", "budget", issuer="operator", t=50, scope=pay_scope(res={"any": True}), max=eur(3000),
                window=[0, 1440])
        led = [reserve("x1", ["other"], eur(2500), request=req(money=eur(2500), time=100))]
        self.assertEqual(D([grant("g"), b], req(money=eur(600)), led), "HOLD")

    def test_budget_unverifiable(self):
        b = act("b", "budget", issuer="operator", t=50, scope=pay_scope(), max=eur(3000), window=[0, 1440])
        out = E([grant("g"), b], req(money={"amount": 1, "currency": "USD"}))
        self.assertEqual(out["decision"], "HOLD")
        self.assertIn("budget-unverifiable", out["reasons"])

    def test_cap_and_confirmation(self):
        c = act("c", "cap", issuer="operator", t=50, scope=pay_scope(), max=eur(500))
        q = req(money=eur(1000))
        out = E([grant("g"), c], q)
        self.assertEqual(out["decision"], "HOLD")
        self.assertIn("over-cap", out["reasons"])
        q2 = dict(q, confirmation={"assurance": "confirmed", "request": dict(q)})
        self.assertEqual(D([grant("g"), c], q2), "ALLOW")
        q3 = dict(q, confirmation={"assurance": "inferred", "request": dict(q)})
        self.assertEqual(D([grant("g"), c], q3), "HOLD")
        q4 = dict(q, confirmation={"assurance": "confirmed", "request": req(money=eur(999))})
        self.assertEqual(D([grant("g"), c], q4), "HOLD")             # not exactly q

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
