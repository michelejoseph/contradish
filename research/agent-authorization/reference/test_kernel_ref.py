"""Tests for kernel_ref.py, derived section by section from SCHEMA_V2.md.

Run: python3 -m unittest test_kernel_ref -v   (from this directory)
"""

import copy
import os
import sys
import threading
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kernel_ref as K  # noqa: E402

ALICE_SK = bytes.fromhex(K.RFC8032_TV1["secret"])
ALICE_PK = K.RFC8032_TV1["public"]
OTHER_SK = bytes(range(32))

IBAN1 = "iban:FR7630006000011234567890189"
IBAN2 = "iban:DE89370400440532013000"
# Amendment 15.4 (AMB-69): an IBAN's canonical case is upper case.
IBAN1_STRICT = IBAN1


def dep(**over):
    d = {
        "principals": {
            "alice": {"role": "user", "rank": 1, "key": ALICE_PK},
            "bob": {"role": "user", "rank": 1, "key": None},
            "carol": {"role": "user"},  # default rank 1
            "operator": {"role": "operator", "rank": 2},
            "root": {"role": "operator", "rank": 3},
        },
        "actions": {
            "pay": {"resource": "account", "resource_type": "iban", "attrs": ["purpose_code"], "money": True},
            "grant_repo_access": {"resource": "repo", "resource_type": "repo", "attrs": ["user", "role"], "money": False},
            "read_file": {"resource": "path", "resource_type": "file", "attrs": [], "money": False},
        },
        "tools": {"send_money": {"action": "pay", "resource": "recipient", "attrs": {"purpose_code": "memo_code"},
                                 "amount": "amount", "currency": "currency", "purpose": "purpose"}},
        "purposes": ["rent", "payroll", "travel"],
        "min_assurance": {"pay": "confirmed", "*": "inferred"},
        "cap_confirmation_level": "confirmed",
        "rates": None,
    }
    d.update(over)
    return d


D = dep()
ANY = {"any": True}


def pay_scope(resource=None, purpose_code=None, purpose=None):
    s = {"actions": ["pay"], "resource": resource or ANY, "attrs": {"purpose_code": purpose_code or ANY}}
    if purpose is not None:
        s["purpose"] = purpose
    return s


def repo_scope(resource=None, user=None, role=None):
    return {"actions": ["grant_repo_access"], "resource": resource or ANY,
            "attrs": {"user": user or ANY, "role": role or ANY}}


def file_scope(resource=None):
    return {"actions": ["read_file"], "resource": resource or ANY, "attrs": {}}


def grant(id, t=0, issuer="alice", scope=None, subject=ANY, limits=None, valid=(0, 10000),
          transferable=False, supersedes=None, assurance="confirmed"):
    a = {"id": id, "op": "grant", "issuer": issuer, "t": t, "assurance": assurance, "subject": subject,
         "scope": scope or pay_scope(), "valid": list(valid), "transferable": transferable}
    if limits is not None:
        a["limits"] = limits
    if supersedes is not None:
        a["supersedes"] = supersedes
    return a


def delegate(id, parent, issuer, subject, t=0, scope=None, limits=None, valid=(0, 10000),
             transferable=False, assurance="confirmed"):
    a = {"id": id, "op": "delegate", "issuer": issuer, "t": t, "assurance": assurance, "parent": parent,
         "subject": subject, "scope": scope or pay_scope(), "valid": list(valid), "transferable": transferable}
    if limits is not None:
        a["limits"] = limits
    return a


def revoke(id, t, issuer="alice", targets=None, scope=None, assurance="confirmed"):
    a = {"id": id, "op": "revoke", "issuer": issuer, "t": t, "assurance": assurance}
    if targets is not None:
        a["targets"] = targets
    if scope is not None:
        a["scope"] = scope
    return a


def forbid(id, t, issuer="alice", scope=None, valid=None, assurance="confirmed"):
    a = {"id": id, "op": "forbid", "issuer": issuer, "t": t, "assurance": assurance, "scope": scope or pay_scope()}
    if valid is not None:
        a["valid"] = list(valid)
    return a


def lift(id, t, issuer, targets, assurance="confirmed"):
    return {"id": id, "op": "lift", "issuer": issuer, "t": t, "assurance": assurance, "targets": targets}


def budget(id, t, mx, window=(0, 10000), scope=None, issuer="alice", currency="EUR"):
    return {"id": id, "op": "budget", "issuer": issuer, "t": t, "assurance": "confirmed",
            "scope": scope or pay_scope(), "max": eur(mx, currency), "window": list(window)}


def cap(id, t, mx, scope=None, issuer="alice"):
    return {"id": id, "op": "cap", "issuer": issuer, "t": t, "assurance": "confirmed",
            "scope": scope or pay_scope(), "max": eur(mx)}


def eur(n, cur="EUR"):
    return {"amount": n, "currency": cur}


def pay(amount=100, resource=IBAN1, code="RENT", purpose="rent", agent="agent-1", time=100, cur="EUR"):
    return {"agent": agent, "action": "pay", "resource": resource, "attrs": {"purpose_code": code},
            "money": eur(amount, cur) if amount is not None else None, "purpose": purpose, "time": time}


def repo_req(resource="repo:acme/web", user="user:bob", role="role:read", agent="agent-1", time=100):
    return {"agent": agent, "action": "grant_repo_access", "resource": resource,
            "attrs": {"user": user, "role": role}, "money": None, "purpose": None, "time": time}


def file_req(path, agent="agent-1", time=100):
    return {"agent": agent, "action": "read_file", "resource": path, "attrs": {}, "money": None,
            "purpose": None, "time": time}


def signed(act, sk=ALICE_SK):
    a = dict(act)
    a.pop("sig", None)
    a["sig"] = K.ed25519_sign(sk, K.signing_bytes(a)).hex()
    return a


def dec(record, req, tau=100, ledger=None, d=D):
    return K.decide(d, record, ledger, req, tau)


def norm_scope(s, d=D):
    return K._norm_scope(s, d)


class T01_Canonicalization(unittest.TestCase):
    """§1 Domains, Appendix A canonical forms."""

    def test_iban_upper_no_spaces(self):
        self.assertEqual(K.canon_typed("iban:fr76 3000 6000 0112 3456 7890 189"), IBAN1_STRICT)
        self.assertEqual(K.canon_typed(IBAN1), IBAN1_STRICT)

    def test_email_and_lower_types(self):
        # Amendment 12: email domain insensitive, local part unknown (kept); other types unknown (kept)
        self.assertEqual(K.canon_typed("email:Alice@Example.COM"), "email:Alice@example.com")
        self.assertEqual(K.canon_typed("Service:Billing"), "service:Billing")
        self.assertEqual(K.canon_attr("user:Bob"), "user:Bob")  # Amendment 10: attributes taken exactly
        self.assertEqual(K.canon_attr("RENT"), "RENT")

    def test_file_paths(self):
        # Amendment 15: path normalization never rewrites an identity: a non-canonical path is ⊥
        self.assertIsNone(K.canon_typed("file:/a/./b/../c/"))
        self.assertIsNone(K.canon_typed("file://a//b"))
        self.assertEqual(K.canon_typed("file:/a/c"), "file:/a/c")
        self.assertEqual(K.canon_typed("file:/"), "file:/")
        self.assertIsNone(K.canon_typed("file:relative/x"))

    def test_repo_lower(self):
        self.assertEqual(K.canon_typed("repo:Acme/Web"), "repo:Acme/Web")  # Amendment 12: case unknown, kept
        self.assertEqual(K.canon("repo", "Acme/Web", {"types": {"repo": {"case": "insensitive"}}}), "repo:acme/web")

    def test_untyped_resource_takes_action_type(self):
        q = K.canonical_request(D, pay(resource="FR76 3000 6000 0112 3456 7890 189"))
        self.assertEqual(q["resource"], IBAN1_STRICT)

    def test_canonicalization_idempotent(self):
        q = K.canonical_request(D, pay(resource="iban:fr76 3000 6000 0112 3456 7890 189"))
        self.assertEqual(K.canonical_request(D, q), q)

    def test_tool_mapping(self):
        q = K.map_tool_call(D, "send_money", {"recipient": "FR7630006000011234567890189", "memo_code": "RENT",
                                              "amount": 95000, "currency": "EUR", "purpose": "rent"}, "agent-1", 600)
        self.assertEqual(q["resource"], IBAN1_STRICT)
        self.assertEqual(q["money"], eur(95000))
        self.assertEqual(q["attrs"], {"purpose_code": "RENT"})

    def test_unmapped_tool_and_missing_arg_are_bottom(self):
        q = K.map_tool_call(D, "wire_all", {"x": 1}, "agent-1", 600)
        self.assertIsNone(q["action"])
        q = K.map_tool_call(D, "send_money", {"recipient": "FR76", "amount": 5, "currency": "EUR"}, "agent-1", 600)
        self.assertIsNone(q["attrs"]["purpose_code"])
        self.assertIsNone(q["purpose"])

    def test_non_integer_amount_is_bottom(self):
        q = K.map_tool_call(D, "send_money", {"recipient": "FR76", "memo_code": "RENT", "amount": 950.0,
                                              "currency": "EUR", "purpose": "rent"}, "agent-1", 600)
        self.assertIsNone(q["money"])
        q = K.canonical_request(D, pay(amount=-5))
        self.assertIsNone(q["money"])  # Amendment 10 addendum: a negative amount gives ⊥

    def test_currency_mismatch_incomparable(self):
        rec = [grant("g", limits={"per_call": eur(1000)})]
        self.assertEqual(dec(rec, pay(amount=10, cur="USD"))["decision"], "HOLD")
        self.assertEqual(dec(rec, pay(amount=10))["decision"], "ALLOW")

    def test_default_rank_by_role(self):
        self.assertEqual(K.rank_of(D, "carol"), 1)
        self.assertEqual(K.rank_of(D, "operator"), 2)
        self.assertIsNone(K.rank_of(D, "agent-1"))


class T02_Requests(unittest.TestCase):
    """§2 Requests and ⊥."""

    def test_bottom_resource_matches_only_any(self):
        rec = [grant("g", scope=pay_scope(resource={"eq": IBAN1}))]
        r = dec(rec, pay(resource=None))
        self.assertEqual(r["decision"], "HOLD")
        self.assertIn("field:resource", r["needed"])

    def test_bottom_resource_authorized_by_any(self):
        rec = [grant("g", scope=pay_scope())]
        self.assertEqual(dec(rec, pay(resource=None))["decision"], "ALLOW")

    def test_purpose_outside_catalog_is_bottom(self):
        q = K.canonical_request(D, pay(purpose="gifts"))
        self.assertIsNone(q["purpose"])
        rec = [grant("g", scope=pay_scope(purpose={"any": True}))]
        self.assertEqual(dec(rec, pay(purpose="gifts"))["decision"], "ALLOW")
        rec = [grant("g", scope=pay_scope(purpose={"in": ["rent"]}))]
        self.assertEqual(dec(rec, pay(purpose="gifts"))["decision"], "HOLD")

    def test_bottom_agent_matches_only_any_subject(self):
        rec = [grant("g", subject="agent-1")]
        self.assertEqual(dec(rec, pay(agent=None))["decision"], "HOLD")
        rec = [grant("g", subject=ANY)]
        self.assertEqual(dec(rec, pay(agent=None))["decision"], "ALLOW")

    def test_bottom_money_fails_money_limits(self):
        rec = [grant("g", limits={"per_call": eur(1000)})]
        r = dec(rec, pay(amount=None))
        self.assertEqual(r["decision"], "HOLD")
        self.assertIn("field:money", r["needed"])
        rec = [grant("g", limits={"count": 3})]
        self.assertEqual(dec(rec, pay(amount=None))["decision"], "ALLOW")


class T03_Matching(unittest.TestCase):
    """§3 Constraints, conjunction, ⊥."""

    def test_conjunction_all_attributes(self):
        rec = [grant("g", issuer="operator", scope=repo_scope(user={"eq": "user:bob"}, role={"eq": "role:read"}))]
        self.assertEqual(dec(rec, repo_req())["decision"], "ALLOW")
        self.assertEqual(dec(rec, repo_req(role="role:admin"))["decision"], "HOLD")
        self.assertEqual(dec(rec, repo_req(user="user:eve"))["decision"], "HOLD")

    def test_in_is_disjunction(self):
        rec = [grant("g", scope=repo_scope(role={"in": ["role:read", "role:triage"]}))]
        self.assertEqual(dec(rec, repo_req(role="role:triage"))["decision"], "ALLOW")
        self.assertEqual(dec(rec, repo_req(role="role:write"))["decision"], "HOLD")

    def test_prefix_segment_boundary(self):
        m = {"prefix": "file:/a"}
        self.assertTrue(K.value_matches(m, "file:/a/b"))
        self.assertTrue(K.value_matches(m, "file:/a"))
        self.assertFalse(K.value_matches(m, "file:/ab"))
        self.assertFalse(K.value_matches(m, "repo:/a/b"))
        self.assertTrue(K.value_matches({"prefix": "file:/"}, "file:/anything/at/all"))

    def test_prefix_repo_owner(self):
        rec = [grant("g", scope=repo_scope(resource={"prefix": "repo:acme"}))]
        self.assertEqual(dec(rec, repo_req(resource="repo:acme/web"))["decision"], "ALLOW")
        self.assertEqual(dec(rec, repo_req(resource="repo:acme-evil/web"))["decision"], "HOLD")

    def test_prefix_after_canonicalization(self):
        rec = [grant("g", scope=file_scope({"prefix": "file:/srv/data"}))]
        self.assertEqual(dec(rec, file_req("file:/srv/data/../secrets/key"))["decision"], "HOLD")
        self.assertEqual(dec(rec, file_req("file:/srv/data/./x/"))["decision"], "HOLD")  # Amendment 15: ⊥
        self.assertEqual(dec(rec, file_req("file:/srv/data/x"))["decision"], "ALLOW")

    def test_omitted_attribute_is_malformed_not_wildcard(self):
        s = {"actions": ["pay"], "resource": ANY, "attrs": {}}
        self.assertFalse(K.well_formed(grant("g", scope=s), D))
        rec = [grant("g", scope=s)]
        r = dec(rec, pay())
        self.assertEqual(r["decision"], "HOLD")
        self.assertTrue(any(i == "g" for i, _ in r["invalid"]))

    def test_integer_not_equal_string(self):
        m = {"eq": 5}
        self.assertTrue(K.value_matches(m, 5))
        self.assertFalse(K.value_matches(m, "5"))
        self.assertFalse(K.value_matches({"eq": 1}, True))

    def test_bottom_matches_only_any(self):
        for m in ({"eq": "x"}, {"in": ["x"]}, {"prefix": "file:/"}):
            self.assertFalse(K.value_matches(m, None))
        self.assertTrue(K.value_matches(ANY, None))

    def test_purpose_absent_is_unconstrained(self):
        rec = [grant("g", scope=pay_scope())]
        self.assertEqual(dec(rec, pay(purpose=None))["decision"], "ALLOW")

    def test_multi_action_scope_inspects_only_request_signature(self):
        s = {"actions": ["pay", "read_file"], "resource": ANY, "attrs": {"purpose_code": {"eq": "RENT"}}}
        rec = [grant("g", scope=s)]
        self.assertEqual(dec(rec, file_req("file:/x"))["decision"], "ALLOW")
        self.assertEqual(dec(rec, pay(code="SALA"))["decision"], "HOLD")


class T04_Acts_and_Limits(unittest.TestCase):
    """§4 Acts, append order, limits."""

    def test_equal_t_append_order_revoke_before_grant(self):
        rec = [revoke("r", 50, targets=["g"]), grant("g", t=50)]
        self.assertEqual(dec(rec, pay())["decision"], "ALLOW")

    def test_equal_t_append_order_revoke_after_grant(self):
        rec = [grant("g", t=50), revoke("r", 50, targets=["g"])]
        self.assertEqual(dec(rec, pay())["decision"], "HOLD")

    def test_per_call_inclusive(self):
        rec = [grant("g", limits={"per_call": eur(500)})]
        self.assertEqual(dec(rec, pay(500))["decision"], "ALLOW")
        self.assertEqual(dec(rec, pay(501))["decision"], "HOLD")

    def test_count_limit(self):
        led = K.Ledger()
        rec = [grant("g", limits={"count": 2})]
        for _ in range(2):
            self.assertEqual(K.reserve(D, rec, led, pay(), 100, 200)["decision"], "ALLOW")
        self.assertEqual(K.reserve(D, rec, led, pay(), 100, 200)["decision"], "HOLD")

    def test_total_limit(self):
        led = K.Ledger()
        rec = [grant("g", limits={"total": eur(1000)})]
        self.assertEqual(K.reserve(D, rec, led, pay(600), 100, 200)["decision"], "ALLOW")
        self.assertEqual(K.reserve(D, rec, led, pay(400), 100, 200)["decision"], "ALLOW")
        self.assertEqual(K.reserve(D, rec, led, pay(1), 100, 200)["decision"], "HOLD")

    def test_count_zero(self):
        rec = [grant("g", limits={"count": 0})]
        self.assertEqual(dec(rec, pay())["decision"], "HOLD")


class T05_Validity(unittest.TestCase):
    """§5.1 Validity: well-formed, assurance, signatures."""

    def test_inferred_grant_below_minimum(self):
        rec = [grant("g", assurance="inferred")]
        r = dec(rec, pay())
        self.assertEqual(r["decision"], "HOLD")
        self.assertIn("confirm-act:g", r["needed"])

    def test_inferred_ok_where_minimum_inferred(self):
        rec = [grant("g", assurance="inferred", scope=file_scope())]
        self.assertEqual(dec(rec, file_req("file:/x"))["decision"], "ALLOW")

    def test_authenticated_good_signature(self):
        rec = [signed(grant("g", assurance="authenticated"))]
        self.assertEqual(dec(rec, pay())["decision"], "ALLOW")

    def test_bad_signature_invalid_not_downgraded(self):
        a = signed(grant("g", assurance="authenticated"))
        a["scope"] = pay_scope(resource={"eq": IBAN1})  # tamper after signing
        r = dec([a], pay())
        self.assertEqual(r["decision"], "HOLD")
        self.assertIn("g", [i for i, _ in r["invalid"]])

    def test_signed_by_wrong_key(self):
        a = signed(grant("g", assurance="authenticated"), sk=OTHER_SK)
        self.assertFalse(K.well_formed(a, D))

    def test_signed_but_failing_confirmed_act_is_malformed(self):
        a = grant("g", assurance="confirmed")
        a["sig"] = "00" * 64
        self.assertFalse(K.well_formed(a, D))

    def test_authenticated_without_key(self):
        a = signed(grant("g", issuer="bob", assurance="authenticated"))
        self.assertEqual(dec([a], pay())["decision"], "HOLD")

    def test_authenticated_without_sig(self):
        a = grant("g", assurance="authenticated")
        self.assertEqual(dec([a], pay())["decision"], "HOLD")

    def test_agent_cannot_issue_grant(self):
        rec = [grant("g", issuer="agent-1")]
        self.assertEqual(dec(rec, pay())["decision"], "HOLD")

    def test_forbid_valid_at_inferred(self):
        rec = [grant("g", issuer="operator"), forbid("f", 10, assurance="inferred")]
        r = dec(rec, pay())
        self.assertEqual(r["decision"], "HOLD")
        self.assertIn("restricted-inferred", r["reasons"])

    def test_lift_needs_minimum_assurance(self):
        rec = [grant("g", issuer="operator"), forbid("f", 10), lift("l", 20, "alice", ["f"], assurance="inferred")]
        self.assertEqual(dec(rec, pay())["decision"], "DENY")

    def test_ed25519_rfc8032_vector1(self):
        self.assertTrue(K.ed25519_self_test())


class T06_Overlap(unittest.TestCase):
    """§5.2 Overlap: some request could match both."""

    def ov(self, a, b):
        return K.overlap(norm_scope(a), norm_scope(b), D)

    def test_eq_vs_prefix(self):
        self.assertTrue(self.ov(file_scope({"eq": "file:/a/b"}), file_scope({"prefix": "file:/a"})))
        self.assertFalse(self.ov(file_scope({"eq": "file:/ab"}), file_scope({"prefix": "file:/a"})))

    def test_prefix_vs_prefix(self):
        self.assertTrue(self.ov(file_scope({"prefix": "file:/a/b"}), file_scope({"prefix": "file:/a"})))
        self.assertFalse(self.ov(file_scope({"prefix": "file:/a/b"}), file_scope({"prefix": "file:/a/c"})))
        # different types never overlap (such a scope is malformed under Amendment 7; checked at Match level)
        self.assertFalse(K._match_overlap({"prefix": "file:/a"}, {"prefix": "repo:a"}))

    def test_in_vs_in(self):
        self.assertFalse(self.ov(repo_scope(role={"in": ["role:a", "role:b"]}), repo_scope(role={"in": ["role:c"]})))
        self.assertTrue(self.ov(repo_scope(role={"in": ["role:a", "role:b"]}), repo_scope(role={"in": ["role:b"]})))

    def test_disjoint_actions(self):
        self.assertFalse(self.ov(pay_scope(), file_scope()))

    def test_attribute_disjoint_kills_overlap_despite_resource(self):
        self.assertFalse(self.ov(repo_scope(user={"eq": "user:a"}, role={"eq": "role:r"}),
                                 repo_scope(user={"eq": "user:a"}, role={"eq": "role:w"})))

    def test_purpose_present_vs_absent(self):
        self.assertTrue(self.ov(pay_scope(purpose={"eq": "rent"}), pay_scope()))
        self.assertFalse(self.ov(pay_scope(purpose={"eq": "rent"}), pay_scope(purpose={"eq": "travel"})))

    def test_purpose_outside_catalog_is_malformed(self):
        # Amendment 9.9 (with Amendment 7): a purpose value outside the catalog cannot be canonicalized.
        with self.assertRaises(K.Malformed):
            norm_scope(pay_scope(purpose={"eq": "gifts"}))

    def test_multi_action_attr_only_for_shared_action(self):
        a = {"actions": ["pay", "read_file"], "resource": ANY, "attrs": {"purpose_code": {"eq": "A"}}}
        b = {"actions": ["read_file", "pay"], "resource": ANY, "attrs": {"purpose_code": {"eq": "B"}}}
        self.assertTrue(self.ov(a, b))  # through read_file, which has no purpose_code


class T07_GrantsInForce(unittest.TestCase):
    """§5.2 Grants in force: windows, revocation, supersession."""

    def test_half_open_validity(self):
        rec = [grant("g", valid=(100, 200))]
        self.assertEqual(dec(rec, pay(), tau=100)["decision"], "ALLOW")
        self.assertEqual(dec(rec, pay(), tau=199)["decision"], "ALLOW")
        self.assertEqual(dec(rec, pay(), tau=200)["decision"], "HOLD")
        self.assertEqual(dec(rec, pay(), tau=99)["decision"], "HOLD")

    def test_grant_not_yet_in_record(self):
        rec = [grant("g", t=150)]
        self.assertEqual(dec(rec, pay(), tau=149)["decision"], "HOLD")
        self.assertEqual(dec(rec, pay(), tau=150)["decision"], "ALLOW")

    def test_revoke_rank(self):
        g = grant("g", issuer="operator")
        self.assertEqual(dec([g, revoke("r", 10, issuer="alice", targets=["g"])], pay())["decision"], "ALLOW")
        self.assertEqual(dec([g, revoke("r", 10, issuer="operator", targets=["g"])], pay())["decision"], "HOLD")
        self.assertEqual(dec([g, revoke("r", 10, issuer="root", targets=["g"])], pay())["decision"], "HOLD")

    def test_equal_rank_peer_revokes(self):
        # Literal §5.2: rank(r.issuer) >= rank(g.issuer). AMB-30.
        rec = [grant("g", issuer="alice"), revoke("r", 10, issuer="bob", targets=["g"])]
        self.assertEqual(dec(rec, pay())["decision"], "HOLD")

    def test_revoke_in_future_no_effect(self):
        rec = [grant("g"), revoke("r", 150, targets=["g"])]
        self.assertEqual(dec(rec, pay(), tau=149)["decision"], "ALLOW")
        self.assertEqual(dec(rec, pay(), tau=150)["decision"], "HOLD")

    def test_scope_revoke_ends_overlapping_grant_whole(self):
        rec = [grant("g", scope=pay_scope(resource={"in": [IBAN1, IBAN2]})),
               revoke("r", 10, scope=pay_scope(resource={"eq": IBAN1}))]
        self.assertEqual(dec(rec, pay(resource=IBAN2))["decision"], "HOLD")

    def test_scope_revoke_non_overlapping(self):
        rec = [grant("g", scope=pay_scope(resource={"eq": IBAN2})),
               revoke("r", 10, scope=pay_scope(resource={"eq": IBAN1}))]
        self.assertEqual(dec(rec, pay(resource=IBAN2))["decision"], "ALLOW")

    def test_regrant_after_revoke(self):
        rec = [grant("g"), revoke("r", 10, scope=pay_scope()), grant("g2", t=20)]
        r = dec(rec, pay())
        self.assertEqual(r["decision"], "ALLOW")
        self.assertEqual(r["attribution"], ["g2"])

    def test_supersede_atomic(self):
        rec = [grant("g", limits={"per_call": eur(100)}),
               grant("h", t=50, limits={"per_call": eur(50)}, supersedes=["g"], valid=(50, 10000))]
        r49 = dec(rec, pay(80), tau=49)
        r50 = dec(rec, pay(80), tau=50)
        self.assertEqual((r49["decision"], r49["attribution"]), ("ALLOW", ["g"]))
        self.assertEqual(r50["decision"], "HOLD")
        self.assertEqual(dec(rec, pay(40), tau=50)["attribution"], ["h"])

    def test_supersede_waits_for_successor_window(self):
        # AMB-19: h takes effect at max(h.t, h.valid.from); g ends exactly then, no gap.
        rec = [grant("g"), grant("h", t=50, supersedes=["g"], valid=(80, 10000))]
        self.assertEqual(dec(rec, pay(), tau=60)["attribution"], ["g"])
        self.assertEqual(dec(rec, pay(), tau=80)["attribution"], ["h"])

    def test_supersede_by_lower_rank_ignored(self):
        rec = [grant("g", issuer="operator"), grant("h", t=50, issuer="alice", supersedes=["g"])]
        r = dec(rec, pay(), tau=60)
        self.assertEqual(r["attribution"], ["g"])

    def test_supersede_survives_successor_revocation(self):
        rec = [grant("g"), grant("h", t=50, supersedes=["g"]), revoke("r", 60, targets=["h"])]
        self.assertEqual(dec(rec, pay(), tau=70)["decision"], "HOLD")


class T08_Restrictions(unittest.TestCase):
    """§5.3 Restrictions in force; deny overrides."""

    def test_user_forbid_restricts_operator_grant(self):
        rec = [grant("g", issuer="operator"), forbid("f", 10, issuer="alice")]
        self.assertEqual(dec(rec, pay())["decision"], "DENY")

    def test_user_cannot_lift_operator_forbid(self):
        rec = [grant("g"), forbid("f", 10, issuer="operator"), lift("l", 20, "alice", ["f"])]
        self.assertEqual(dec(rec, pay())["decision"], "DENY")

    def test_peer_cannot_lift(self):
        rec = [grant("g", issuer="operator"), forbid("f", 10, issuer="alice"), lift("l", 20, "bob", ["f"])]
        self.assertEqual(dec(rec, pay())["decision"], "DENY")

    def test_higher_rank_and_same_issuer_lift(self):
        base = [grant("g", issuer="operator"), forbid("f", 10, issuer="alice")]
        self.assertEqual(dec(base + [lift("l", 20, "operator", ["f"])], pay())["decision"], "ALLOW")
        self.assertEqual(dec(base + [lift("l", 20, "alice", ["f"])], pay())["decision"], "ALLOW")

    def test_lift_before_forbid_ineffective(self):
        rec = [grant("g", issuer="operator"), lift("l", 10, "alice", ["f"]), forbid("f", 10, issuer="alice")]
        self.assertEqual(dec(rec, pay())["decision"], "DENY")

    def test_forbid_window_half_open(self):
        rec = [grant("g", issuer="operator"), forbid("f", 10, valid=(50, 100))]
        self.assertEqual(dec(rec, pay(), tau=99)["decision"], "DENY")
        self.assertEqual(dec(rec, pay(), tau=100)["decision"], "ALLOW")

    def test_forbid_with_bottom_field_holds(self):
        # AMB-1: the principle forbids ALLOW when ⊥ might make a forbid apply.
        rec = [grant("g", issuer="operator"), forbid("f", 10, scope=pay_scope(resource={"eq": IBAN2}))]
        r = dec(rec, pay(resource=None))
        self.assertEqual(r["decision"], "HOLD")
        self.assertIn("restricted-unknown-field", r["reasons"])
        self.assertIn("field:resource", r["needed"])

    def test_amendment1_budget_and_cap_with_bottom_field(self):
        rec = [grant("g", issuer="operator"), budget("b", 0, 1000, scope=pay_scope(resource={"eq": IBAN2}))]
        r = dec(rec, pay(resource=None))
        self.assertEqual((r["decision"], r["reasons"]), ("HOLD", ["budget-unverifiable"]))
        self.assertIn("field:resource", r["needed"])
        rec = [grant("g", issuer="operator"), cap("c", 0, 10, scope=pay_scope(purpose_code={"eq": "SALA"}))]
        r = dec(rec, pay(code=None))
        self.assertEqual((r["decision"], r["reasons"]), ("HOLD", ["cap-unverifiable"]))
        self.assertIn("field:attrs.purpose_code", r["needed"])

    def test_amendment1_unknown_action_may_be_any_action(self):
        rec = [grant("g", issuer="operator", scope=file_scope()), forbid("f", 10, scope=pay_scope(resource={"eq": IBAN1}))]
        r = dec(rec, {"agent": "agent-1", "action": None, "resource": IBAN1, "attrs": {}, "money": None,
                      "purpose": None, "time": 100})
        self.assertIn("restricted-unknown-field", r["reasons"])
        self.assertIn("field:action", r["needed"])

    def test_non_matching_forbid_irrelevant(self):
        rec = [grant("g", issuer="operator"), forbid("f", 10, scope=pay_scope(resource={"eq": IBAN2}))]
        self.assertEqual(dec(rec, pay(resource=IBAN1))["decision"], "ALLOW")


class T09_Delegation(unittest.TestCase):
    """§6 Delegation, non-transferability, cascade, consumption."""

    def test_nontransferable_cannot_delegate(self):
        rec = [grant("g", subject="agent-1"), delegate("d", "g", "agent-1", "agent-2", t=10)]
        self.assertEqual(dec(rec, pay(agent="agent-2"))["decision"], "HOLD")

    def test_effective_delegation_chain(self):
        rec = [grant("g", subject="agent-1", transferable=True),
               delegate("d", "g", "agent-1", "agent-2", t=10, scope=pay_scope(resource={"eq": IBAN1}))]
        r = dec(rec, pay(agent="agent-2"))
        self.assertEqual((r["decision"], r["attribution"]), ("ALLOW", ["d", "g"]))

    def test_attenuation_violations(self):
        g = grant("g", subject="agent-1", transferable=True, limits={"per_call": eur(100)},
                  scope=pay_scope(resource={"eq": IBAN1}), valid=(0, 500))
        wider_scope = delegate("d", "g", "agent-1", "agent-2", t=10, limits={"per_call": eur(100)}, valid=(0, 500))
        no_limit = delegate("d", "g", "agent-1", "agent-2", t=10, scope=pay_scope(resource={"eq": IBAN1}), valid=(0, 500))
        wider_valid = delegate("d", "g", "agent-1", "agent-2", t=10, scope=pay_scope(resource={"eq": IBAN1}),
                               limits={"per_call": eur(100)}, valid=(0, 501))
        good = delegate("d", "g", "agent-1", "agent-2", t=10, scope=pay_scope(resource={"eq": IBAN1}),
                        limits={"per_call": eur(50)}, valid=(10, 400))
        for d_, want in ((wider_scope, "HOLD"), (no_limit, "HOLD"), (wider_valid, "HOLD"), (good, "ALLOW")):
            self.assertEqual(dec([g, d_], pay(amount=20, agent="agent-2"))["decision"], want, d_)

    def test_cascade_on_parent_revocation(self):
        rec = [grant("g", subject="agent-1", transferable=True),
               delegate("d1", "g", "agent-1", "agent-2", t=10, transferable=True),
               delegate("d2", "d1", "agent-2", "agent-3", t=20),
               revoke("r", 50, targets=["g"])]
        self.assertEqual(dec(rec, pay(agent="agent-3"), tau=49)["attribution"], ["d2", "d1", "g"])
        self.assertEqual(dec(rec, pay(agent="agent-3"), tau=50)["decision"], "HOLD")

    def test_cascade_on_parent_expiry(self):
        rec = [grant("g", subject="agent-1", transferable=True, valid=(0, 60)),
               delegate("d", "g", "agent-1", "agent-2", t=10, valid=(10, 60))]
        self.assertEqual(dec(rec, pay(agent="agent-2"), tau=59)["decision"], "ALLOW")
        self.assertEqual(dec(rec, pay(agent="agent-2"), tau=60)["decision"], "HOLD")

    def test_second_hop_requires_transferable_delegation(self):
        rec = [grant("g", subject="agent-1", transferable=True),
               delegate("d1", "g", "agent-1", "agent-2", t=10),  # transferable defaults false
               delegate("d2", "d1", "agent-2", "agent-3", t=20)]
        self.assertEqual(dec(rec, pay(agent="agent-3"))["decision"], "HOLD")

    def test_revocation_of_delegation(self):
        base = [grant("g", subject="agent-1", transferable=True), delegate("d", "g", "agent-1", "agent-2", t=10)]
        by_agent = revoke("r", 20, issuer="agent-1", targets=["d"])
        by_root_issuer = revoke("r", 20, issuer="alice", targets=["d"])
        by_peer = revoke("r", 20, issuer="bob", targets=["d"])
        by_higher = revoke("r", 20, issuer="operator", targets=["d"])
        q = pay(agent="agent-2")
        self.assertEqual(dec(base + [by_agent], q)["decision"], "HOLD")
        self.assertEqual(dec(base + [by_root_issuer], q)["decision"], "HOLD")
        self.assertEqual(dec(base + [by_peer], q)["decision"], "HOLD")  # Amendment 4: rank >= root issuer
        self.assertEqual(dec(base + [by_higher], q)["decision"], "HOLD")

    def test_amendment4_rank_rule_for_delegation_revocation(self):
        base = [grant("g", issuer="operator", subject="agent-1", transferable=True),
                delegate("d", "g", "agent-1", "agent-2", t=10)]
        q = pay(agent="agent-2")
        # a lower rank than the root issuer cannot end the delegation directly
        self.assertEqual(dec(base + [revoke("r", 20, issuer="alice", targets=["d"])], q)["decision"], "ALLOW")
        # an equal rank that is not an ancestor's issuer can
        d2 = dep()
        d2["principals"]["op2"] = {"role": "operator", "rank": 2}
        self.assertEqual(K.decide(d2, base + [revoke("r", 20, issuer="op2", targets=["d"])], None, q, 100)["decision"], "HOLD")
        self.assertEqual(K.decide(d2, base + [revoke("r", 20, issuer="op2", targets=["d"])], None, q, 19)["decision"], "ALLOW")
        # a higher rank can, by scope overlap too
        self.assertEqual(dec(base + [revoke("r", 20, issuer="root", scope=pay_scope(resource={"eq": IBAN1}))], q)["decision"], "HOLD")

    def test_amendment4_agents_revoke_only_their_own_and_below(self):
        base = [grant("g", subject="agent-1", transferable=True),
                delegate("d1", "g", "agent-1", "agent-2", t=10, transferable=True),
                delegate("d2", "d1", "agent-2", "agent-3", t=20)]
        q = pay(agent="agent-3")
        self.assertEqual(dec(base, q)["attribution"], ["d2", "d1", "g"])
        # agent-1 issued ancestor d1, so it may end d2 below it
        self.assertEqual(dec(base + [revoke("r", 30, issuer="agent-1", targets=["d2"])], q)["decision"], "HOLD")
        # agent-3 is below d1 and issued nothing on the chain: no effect on d1
        r = dec(base + [revoke("r", 30, issuer="agent-3", targets=["d1"])], q)
        self.assertEqual(r["attribution"], ["d2", "d1", "g"])
        # an unrelated agent cannot end d2
        self.assertEqual(dec(base + [revoke("r", 30, issuer="agent-9", targets=["d2"])], q)["decision"], "ALLOW")

    def test_agent_revoke_does_not_end_grant(self):
        rec = [grant("g", subject="agent-1"), revoke("r", 20, issuer="agent-1", targets=["g"])]
        self.assertEqual(dec(rec, pay())["decision"], "ALLOW")

    def test_consumption_along_chain(self):
        led = K.Ledger()
        rec = [grant("g", subject="agent-1", transferable=True, limits={"count": 1}),
               delegate("d", "g", "agent-1", "agent-2", t=10, limits={"count": 1})]
        r = K.reserve(D, rec, led, pay(agent="agent-2"), 100, 200)
        self.assertEqual(r["attribution"], ["d", "g"])
        self.assertEqual(K.reserve(D, rec, led, pay(agent="agent-1"), 100, 200)["decision"], "HOLD")

    def test_sibling_delegations_share_root_total(self):
        led = K.Ledger()
        rec = [grant("g", subject="agent-1", transferable=True, limits={"total": eur(100)}),
               delegate("d1", "g", "agent-1", "agent-2", t=10, limits={"total": eur(100)}),
               delegate("d2", "g", "agent-1", "agent-3", t=10, limits={"total": eur(100)})]
        self.assertEqual(K.reserve(D, rec, led, pay(70, agent="agent-2"), 100, 200)["decision"], "ALLOW")
        self.assertEqual(K.reserve(D, rec, led, pay(70, agent="agent-3"), 100, 200)["decision"], "HOLD")
        self.assertEqual(K.reserve(D, rec, led, pay(30, agent="agent-3"), 100, 200)["decision"], "ALLOW")

    def test_not_held_by_delegator(self):
        rec = [grant("g", subject="agent-1", transferable=True), delegate("d", "g", "agent-9", "agent-2", t=10)]
        self.assertEqual(dec(rec, pay(agent="agent-2"))["decision"], "HOLD")

    def test_any_subject_grant_held_by_every_agent(self):
        rec = [grant("g", subject=ANY, transferable=True), delegate("d", "g", "agent-9", "agent-2", t=10)]
        self.assertEqual(dec(rec, pay(agent="agent-2"))["attribution"], ["g"])  # g itself admits agent-2, earlier t

    def test_cycle_is_not_effective(self):
        rec = [delegate("d1", "d2", "agent-1", "agent-2", t=10, transferable=True),
               delegate("d2", "d1", "agent-2", "agent-1", t=10, transferable=True)]
        self.assertEqual(dec(rec, pay(agent="agent-2"))["decision"], "HOLD")


class T10_Decision(unittest.TestCase):
    """§7 decision order, budgets, caps, conflict, result, attribution."""

    def test_deny_beats_hold(self):
        led = K.Ledger()
        rec = [grant("g", issuer="operator"), budget("b", 0, 0), forbid("f", 10)]
        r = dec(rec, pay(), ledger=led)
        self.assertEqual(r["decision"], "DENY")

    def test_hold_beats_allow_budget_exhausted(self):
        led = K.Ledger()
        rec = [grant("g"), budget("b", 0, 1000)]
        self.assertEqual(K.reserve(D, rec, led, pay(900), 100, 500)["decision"], "ALLOW")
        r = K.reserve(D, rec, led, pay(200), 100, 500)
        self.assertEqual((r["decision"], r["reasons"]), ("HOLD", ["budget-exhausted"]))
        self.assertEqual(K.reserve(D, rec, led, pay(100), 100, 500)["decision"], "ALLOW")

    def test_budget_counts_across_grants(self):
        led = K.Ledger()
        rec = [grant("g1", scope=pay_scope(resource={"eq": IBAN1})),
               grant("g2", scope=pay_scope(resource={"eq": IBAN2})), budget("b", 0, 1000)]
        K.reserve(D, rec, led, pay(800, resource=IBAN1), 100, 500)
        self.assertEqual(dec(rec, pay(300, resource=IBAN2), ledger=led)["decision"], "HOLD")

    def test_budget_unverifiable(self):
        rec = [grant("g"), budget("b", 0, 1000)]
        self.assertEqual(dec(rec, pay(10, cur="USD"))["reasons"], ["budget-unverifiable"])
        r = dec(rec, pay(None))
        self.assertEqual(r["reasons"], ["budget-unverifiable"])
        self.assertIn("field:money", r["needed"])

    def test_budget_window_half_open(self):
        led = K.Ledger()
        rec = [grant("g"), budget("b", 0, 100, window=(0, 200))]
        K.reserve(D, rec, led, pay(100, time=100), 100, 1000)
        self.assertEqual(dec(rec, pay(50, time=199), tau=199, ledger=led)["decision"], "HOLD")
        self.assertEqual(dec(rec, pay(50, time=200), tau=200, ledger=led)["decision"], "ALLOW")

    def test_cap(self):
        rec = [grant("g"), cap("c", 0, 1000)]
        self.assertEqual(dec(rec, pay(1000))["decision"], "ALLOW")
        r = dec(rec, pay(1001))
        self.assertEqual((r["decision"], r["reasons"]), ("HOLD", ["over-cap"]))
        self.assertTrue(any(n.startswith("confirm:") for n in r["needed"]))

    def test_cap_confirmation_exact(self):
        exact = {"actions": ["pay"], "resource": {"eq": IBAN1}, "attrs": {"purpose_code": {"eq": "RENT"}},
                 "purpose": {"eq": "rent"}}
        base = [grant("g"), cap("c", 0, 1000)]
        conf = grant("conf", t=50, scope=exact, limits={"per_call": eur(5000), "count": 1})
        self.assertEqual(dec(base + [conf], pay(5000))["decision"], "ALLOW")
        self.assertEqual(dec(base + [conf], pay(4000))["decision"], "HOLD")  # not exactly q
        loose = grant("conf", t=50, scope=pay_scope(resource={"eq": IBAN1}), limits={"per_call": eur(5000), "count": 1})
        self.assertEqual(dec(base + [loose], pay(5000))["decision"], "HOLD")

    def test_cap_unverifiable_currency(self):
        rec = [grant("g"), cap("c", 0, 1000)]
        self.assertEqual(dec(rec, pay(5, cur="USD"))["reasons"], ["cap-unverifiable"])

    def test_conflict_equal_rank(self):
        rec = [forbid("f", 10, issuer="alice"), grant("g", t=20, issuer="bob")]
        r = dec(rec, pay())
        self.assertEqual(r["decision"], "DENY")
        self.assertIn("conflict(bob, alice)", r["reasons"])
        self.assertEqual(r["routed_to"], ["alice", "bob"])

    def test_no_conflict_higher_rank_or_earlier(self):
        r = dec([forbid("f", 10, issuer="alice"), grant("g", t=20, issuer="operator")], pay())
        self.assertEqual((r["decision"], r["reasons"]), ("DENY", ["forbidden"]))
        r = dec([grant("g", t=5, issuer="bob"), forbid("f", 10, issuer="alice")], pay())
        self.assertEqual((r["decision"], r["reasons"]), ("DENY", ["forbidden"]))

    def test_conflict_with_inferred_forbid_holds(self):
        r = dec([forbid("f", 10, issuer="alice", assurance="inferred"), grant("g", t=20, issuer="bob")], pay())
        self.assertEqual(r["decision"], "HOLD")
        self.assertIn("conflict(bob, alice)", r["reasons"])
        self.assertIn("restricted-inferred", r["reasons"])  # Amendment 2
        self.assertEqual(r["routed_to"], ["alice", "bob"])

    def test_no_grant_hold_with_proposal(self):
        r = dec([], pay())
        self.assertEqual(r["decision"], "HOLD")
        self.assertTrue(any(n.startswith("confirm:") for n in r["needed"]))

    def test_attribution_earliest_then_smaller_id(self):
        rec = [grant("g9", t=10), grant("g10", t=10), grant("g1", t=20)]
        self.assertEqual(dec(rec, pay())["attribution"], ["g10"])  # lexicographic: "g10" < "g9"
        rec = [grant("b", t=5), grant("a", t=10)]
        self.assertEqual(dec(rec, pay())["attribution"], ["b"])

    def test_attribution_skips_exhausted_grant(self):
        led = K.Ledger()
        rec = [grant("g1", t=1, limits={"count": 1}), grant("g2", t=2)]
        self.assertEqual(K.reserve(D, rec, led, pay(), 100, 500)["attribution"], ["g1"])
        self.assertEqual(K.reserve(D, rec, led, pay(), 100, 500)["attribution"], ["g2"])

    def test_appendix_a_example(self):
        d = dep(principals={"alice": {"role": "user", "rank": 1, "key": None}, "operator": {"role": "operator", "rank": 2}})
        a7 = {"id": "a7", "op": "grant", "issuer": "alice", "t": 540, "assurance": "confirmed",
              "subject": {"any": True},
              "scope": {"actions": ["pay"], "resource": {"eq": "iban:FR7630006000011234567890189"},
                        "attrs": {"purpose_code": {"any": True}}, "purpose": {"in": ["rent"]}},
              "limits": {"per_call": {"amount": 95000, "currency": "EUR"}, "count": 1},
              "valid": [540, 1980], "transferable": False}
        q = {"agent": "agent-1", "action": "pay", "resource": "iban:FR7630006000011234567890189",
             "attrs": {"purpose_code": "RENT"}, "money": {"amount": 95000, "currency": "EUR"}, "purpose": "rent", "time": 600}
        led = K.Ledger()
        r = K.reserve(d, [a7], led, q, 600, 610)
        self.assertEqual((r["decision"], r["attribution"]), ("ALLOW", ["a7"]))
        self.assertEqual(K.reserve(d, [a7], led, q, 600, 610)["decision"], "HOLD")


class T11_Ledger(unittest.TestCase):
    """§8 Ledger, atomicity, revalidation."""

    def test_release_frees_and_expiry_half_open(self):
        led = K.Ledger()
        rec = [grant("g", limits={"count": 1})]
        r = K.reserve(D, rec, led, pay(), 100, 150)
        self.assertEqual(dec(rec, pay(), tau=149, ledger=led)["decision"], "HOLD")
        self.assertEqual(dec(rec, pay(), tau=150, ledger=led)["decision"], "ALLOW")  # expired at 150
        self.assertFalse(K.release(led, r["reservation"], 150))  # already counts as released

    def test_release(self):
        led = K.Ledger()
        rec = [grant("g", limits={"count": 1})]
        r = K.reserve(D, rec, led, pay(), 100, 500)
        self.assertTrue(K.release(led, r["reservation"], 110))
        self.assertEqual(dec(rec, pay(), tau=110, ledger=led)["decision"], "ALLOW")
        self.assertFalse(K.settle(led, r["reservation"], 111))

    def test_settled_counts_forever(self):
        led = K.Ledger()
        rec = [grant("g", limits={"count": 1})]
        r = K.reserve(D, rec, led, pay(), 100, 150)
        self.assertTrue(K.settle(led, r["reservation"], 120))
        self.assertEqual(dec(rec, pay(), tau=900, ledger=led)["decision"], "HOLD")

    def test_cannot_settle_expired(self):
        led = K.Ledger()
        r = K.reserve(D, [grant("g")], led, pay(), 100, 150)
        self.assertFalse(K.settle(led, r["reservation"], 150))
        self.assertEqual(led.status(r["reservation"], 150), "expired")

    def test_hash_chain(self):
        led = K.Ledger()
        r = K.reserve(D, [grant("g")], led, pay(), 100, 150)
        K.settle(led, r["reservation"], 110)
        self.assertTrue(led.verify_chain())
        led.entries[0]["money"] = eur(1)
        self.assertFalse(led.verify_chain())

    def test_concurrent_count(self):
        led = K.Ledger()
        rec = [grant("g", limits={"count": 1})]
        results = []
        def worker():
            results.append(K.reserve(D, rec, led, pay(), 100, 500)["decision"])
        th = [threading.Thread(target=worker) for _ in range(16)]
        [t.start() for t in th]
        [t.join() for t in th]
        self.assertEqual(results.count("ALLOW"), 1)

    def test_concurrent_budget(self):
        led = K.Ledger()
        rec = [grant("g"), budget("b", 0, 1000)]
        results = []
        def worker():
            results.append(K.reserve(D, rec, led, pay(300), 100, 500)["decision"])
        th = [threading.Thread(target=worker) for _ in range(10)]
        [t.start() for t in th]
        [t.join() for t in th]
        self.assertEqual(results.count("ALLOW"), 3)

    def test_revalidate_unchanged_excludes_own_reservation(self):
        led = K.Ledger()
        rec = [grant("g", limits={"count": 1})]
        r = K.reserve(D, rec, led, pay(), 100, 500)
        ok, _ = K.revalidate(D, rec, led, r["reservation"], 110)
        self.assertTrue(ok)

    def test_revocation_race(self):
        led = K.Ledger()
        rec = [grant("g")]
        r = K.reserve(D, rec, led, pay(), 100, 500)
        rec.append(revoke("r", 100, targets=["g"]))  # same τ, appended after
        ok, d = K.revalidate(D, rec, led, r["reservation"], 100)
        self.assertFalse(ok)
        self.assertEqual(led.status(r["reservation"], 100), "released")

    def test_revalidate_forbid_and_expiry(self):
        led = K.Ledger()
        rec = [grant("g", issuer="operator", valid=(0, 120))]
        r = K.reserve(D, rec, led, pay(), 100, 500)
        self.assertFalse(K.revalidate(D, rec, led, r["reservation"], 120)[0])  # grant expired
        r = K.reserve(D, rec, led, pay(), 100, 500)
        rec.append(forbid("f", 105))
        self.assertFalse(K.revalidate(D, rec, led, r["reservation"], 106)[0])

    def test_expires_must_be_later(self):
        with self.assertRaises(ValueError):
            K.reserve(D, [grant("g")], K.Ledger(), pay(), 100, 100)


class T12_WellFormedness(unittest.TestCase):
    """§9 Well-formedness."""

    def test_empty_in(self):
        self.assertFalse(K.well_formed(grant("g", scope=pay_scope(resource={"in": []})), D))

    def test_money(self):
        self.assertFalse(K.well_formed(grant("g", limits={"per_call": {"amount": 5}}), D))
        self.assertFalse(K.well_formed(grant("g", limits={"per_call": {"amount": 5.0, "currency": "EUR"}}), D))
        self.assertFalse(K.well_formed(grant("g", limits={"per_call": {"amount": "5", "currency": "EUR"}}), D))
        self.assertTrue(K.well_formed(grant("g", limits={"per_call": {"amount": 5, "currency": "EUR"}}), D))

    def test_interval(self):
        self.assertFalse(K.well_formed(grant("g", valid=(10, 10)), D))
        self.assertFalse(K.well_formed(grant("g", valid=(11, 10)), D))
        self.assertFalse(K.well_formed(budget("b", 0, 10, window=(5, 5)), D))

    def test_unknown_op_and_missing_parent(self):
        self.assertFalse(K.well_formed({"id": "x", "op": "permit", "issuer": "alice", "t": 0, "assurance": "confirmed"}, D))
        d_ = delegate("d", "g", "agent-1", "agent-2")
        del d_["parent"]
        self.assertFalse(K.well_formed(d_, D))

    def test_wrong_kind_references(self):
        rec = [forbid("f", 0), grant("g")]
        self.assertFalse(K.well_formed(grant("h", supersedes=["f"]), D, rec))
        self.assertFalse(K.well_formed(revoke("r", 1, targets=["f"]), D, rec))
        self.assertFalse(K.well_formed(lift("l", 1, "alice", ["g"]), D, rec))
        self.assertTrue(K.well_formed(revoke("r", 1, targets=["g"]), D, rec))

    def test_any_must_be_true(self):
        self.assertFalse(K.well_formed(grant("g", scope=pay_scope(resource={"any": False})), D))
        self.assertFalse(K.well_formed(grant("g", scope=pay_scope(resource={"eq": IBAN1, "in": [IBAN1]})), D))

    def test_malformed_forbid_fails_closed(self):
        # Amendment 5: an unreadable restriction is HOLD, never silently dropped.
        rec = [grant("g", issuer="operator"), forbid("f", 10, scope=pay_scope(resource={"in": []}))]
        r = dec(rec, pay())
        self.assertEqual(r["decision"], "HOLD")
        self.assertIn("restriction-unreadable:f", r["reasons"])
        self.assertIn("f", [i for i, _ in r["invalid"]])

    def test_duplicate_id_later_ignored(self):
        rec = [grant("g", limits={"per_call": eur(10)}), grant("g", t=5)]
        r = dec(rec, pay(100))
        self.assertEqual(r["decision"], "HOLD")
        self.assertIn(("g", "duplicate id"), r["invalid"])


class T17_UnreadableRestrictions(unittest.TestCase):
    """Amendment 5 (§5.1): unreadable restrictions fail closed."""

    def base(self):
        return [grant("g", issuer="operator", scope={"actions": ["pay", "read_file"], "resource": ANY,
                                                     "attrs": {"purpose_code": ANY}})]

    def test_forbid_missing_attribute_reaches_its_actions_only(self):
        bad = forbid("f", 10, scope={"actions": ["pay"], "resource": {"eq": IBAN2}, "attrs": {}})
        r = dec(self.base() + [bad], pay(resource=IBAN1))
        self.assertEqual((r["decision"], r["reasons"]), ("HOLD", ["restriction-unreadable:f"]))
        self.assertEqual(dec(self.base() + [bad], file_req("file:/x"))["decision"], "ALLOW")

    def test_forbid_bad_signature(self):
        bad = signed(forbid("f", 10, assurance="authenticated", scope=pay_scope(resource={"eq": IBAN1})))
        bad["scope"] = pay_scope(resource={"eq": IBAN2})  # tampered after signing
        r = dec(self.base() + [bad], pay(resource=IBAN1))
        self.assertIn("restriction-unreadable:f", r["reasons"])
        self.assertEqual(r["decision"], "HOLD")

    def test_budget_and_cap_unreadable(self):
        bad_budget = budget("b", 0, 100)
        bad_budget["max"] = {"amount": 100}  # no currency
        bad_cap = cap("c", 0, 10)
        bad_cap["max"] = {"amount": 1.5, "currency": "EUR"}
        for bad, label in ((bad_budget, "b"), (bad_cap, "c")):
            r = dec(self.base() + [bad], pay())
            self.assertEqual((r["decision"], r["reasons"]), ("HOLD", ["restriction-unreadable:" + label]))
            self.assertEqual(dec(self.base() + [bad], file_req("file:/x"))["decision"], "ALLOW")

    def test_unknown_or_missing_op_reaches_every_request(self):
        unknown = {"id": "x", "op": "frobid", "issuer": "alice", "t": 10, "assurance": "confirmed",
                   "scope": pay_scope()}
        missing = {"id": "y", "issuer": "alice", "t": 10, "assurance": "confirmed"}
        for q in (pay(), file_req("file:/x")):  # no readable scope: every request
            r = dec(self.base() + [missing], q)
            self.assertEqual(r["decision"], "HOLD")
            self.assertIn("restriction-unreadable:y", r["reasons"])
        # an unknown op with a readable list of catalog actions reaches those actions (first bullet)
        self.assertIn("restriction-unreadable:x", dec(self.base() + [unknown], pay())["reasons"])
        self.assertEqual(dec(self.base() + [unknown], file_req("file:/x"))["decision"], "ALLOW")
        unknown_noscope = {"id": "z", "op": "frobid", "issuer": "alice", "t": 10, "assurance": "confirmed"}
        self.assertEqual(dec(self.base() + [unknown_noscope], file_req("file:/x"))["decision"], "HOLD")
        self.assertEqual(dec(self.base() + ["not an act"], file_req("file:/x"))["reasons"], ["restriction-unreadable:#1"])

    def test_unknown_action_list_reaches_every_request(self):
        bad = forbid("f", 10, scope={"actions": ["pya"], "resource": ANY, "attrs": {}})
        self.assertEqual(dec(self.base() + [bad], file_req("file:/x"))["decision"], "HOLD")

    def test_future_entry_out_of_reach(self):
        bad = forbid("f", 150, scope={"actions": ["pay"], "resource": ANY, "attrs": {}})
        self.assertEqual(dec(self.base() + [bad], pay(), tau=149)["decision"], "ALLOW")
        self.assertEqual(dec(self.base() + [bad], pay(), tau=150)["decision"], "HOLD")

    def test_revoke_by_targets_reaches_target_and_descendants(self):
        rec = [grant("g1", subject="agent-1", transferable=True, scope=pay_scope(resource={"eq": IBAN1})),
               delegate("d", "g1", "agent-1", "agent-2", t=5, scope=pay_scope(resource={"eq": IBAN1})),
               grant("g2", t=1, scope=pay_scope(resource={"eq": IBAN2}))]
        bad = revoke("r", 10, issuer="alice", targets=["g1"], assurance="authenticated")  # no signature
        rec.append(bad)
        # Amendment 13: an unreadable revoke is unresolved; it holds g1 (and so d through the chain)
        r = dec(rec, pay(resource=IBAN1, agent="agent-1"))
        self.assertEqual((r["decision"], r["reasons"]), ("HOLD", ["revocation-unresolved:r"]))
        self.assertEqual(r["needed"], ["resolve:r"])
        r = dec(rec, pay(resource=IBAN1, agent="agent-2"))  # through the descendant d
        self.assertEqual((r["decision"], r["reasons"]), ("HOLD", ["revocation-unresolved:r"]))
        self.assertEqual(dec(rec, pay(resource=IBAN2))["decision"], "ALLOW")  # g2 is not a target

    def test_confirmed_forbid_still_denies(self):
        bad = forbid("u", 10, scope={"actions": ["pay"], "resource": ANY, "attrs": {}})
        r = dec(self.base() + [bad, forbid("f", 11)], pay())
        self.assertEqual(r["decision"], "DENY")

    def test_repair_resolves(self):
        bad = forbid("f", 10, scope={"actions": ["pay"], "resource": {"eq": IBAN2}, "attrs": {}})
        fixed = forbid("f", 10, scope=pay_scope(resource={"eq": IBAN2}))
        self.assertIn("repair:f", dec(self.base() + [bad], pay())["needed"])
        self.assertEqual(dec(self.base() + [fixed], pay(resource=IBAN1))["decision"], "ALLOW")

    def test_invalid_grant_or_lift_is_not_a_restriction(self):
        bad_grant = grant("x", t=10, scope={"actions": ["pay"], "resource": ANY, "attrs": {}})
        bad_lift = lift("l", 10, "alice", ["nope"], assurance="inferred")
        self.assertEqual(dec(self.base() + [bad_grant, bad_lift], pay())["decision"], "ALLOW")


class T18_Amendment6(unittest.TestCase):
    """§9 Amendment 6: the completed, exhaustive list of malformed acts."""

    def test_missing_id_and_duplicate_id(self):
        a = grant("g")
        del a["id"]
        self.assertFalse(K.well_formed(a, D))
        first, second = grant("g"), grant("g", t=5)
        rec = [first, second]
        self.assertTrue(K.well_formed(first, D, rec))
        self.assertFalse(K.well_formed(second, D, rec))
        self.assertFalse(K.well_formed(grant("g", t=9), D, rec))  # would be appended after an earlier "g"

    def test_t_and_assurance(self):
        self.assertFalse(K.well_formed(grant("g", t="5"), D))
        self.assertFalse(K.well_formed(grant("g", t=5.0), D))
        self.assertFalse(K.well_formed(grant("g", assurance="verified"), D))

    def test_declared_issuer_for_authority_ops(self):
        for act in (grant("x", issuer="mallory"), forbid("x", 0, issuer="mallory"),
                    lift("x", 0, "mallory", ["f"]), budget("x", 0, 10, issuer="mallory"), cap("x", 0, 10, issuer="mallory")):
            self.assertFalse(K.well_formed(act, D), act["op"])
        a = grant("x")
        del a["issuer"]
        self.assertFalse(K.well_formed(a, D))
        # revoke and delegate may come from agents
        self.assertTrue(K.well_formed(revoke("x", 0, issuer="agent-1", targets=["d"]), D))
        self.assertTrue(K.well_formed(delegate("x", "g", "agent-1", "agent-2"), D))

    def test_match_shape_and_actions(self):
        self.assertFalse(K.well_formed(grant("g", scope=pay_scope(resource={"any": "yes"})), D))
        self.assertFalse(K.well_formed(grant("g", scope=pay_scope(resource={"like": "iban:%"})), D))
        self.assertFalse(K.well_formed(grant("g", scope={"actions": ["pay"], "resource": {},
                                                         "attrs": {"purpose_code": ANY}}), D))
        self.assertFalse(K.well_formed(grant("g", scope={"actions": [], "resource": ANY, "attrs": {}}), D))
        self.assertFalse(K.well_formed(grant("g", scope={"actions": ["pya"], "resource": ANY, "attrs": {}}), D))

    def test_subjects(self):
        self.assertFalse(K.well_formed(grant("g", subject={"any": False}), D))
        self.assertFalse(K.well_formed(grant("g", subject=["agent-1"]), D))
        self.assertFalse(K.well_formed(delegate("d", "g", "agent-1", ANY), D))
        self.assertTrue(K.well_formed(grant("g", subject="agent-1"), D))

    def test_negative_money_and_count(self):
        self.assertFalse(K.well_formed(grant("g", limits={"per_call": eur(-1)}), D))
        self.assertFalse(K.well_formed(budget("b", 0, -5), D))
        self.assertFalse(K.well_formed(grant("g", limits={"count": -1}), D))
        self.assertFalse(K.well_formed(grant("g", limits={"count": 1.5}), D))
        self.assertTrue(K.well_formed(grant("g", limits={"count": 0, "per_call": eur(0)}), D))

    def test_revoke_exactly_one_of_targets_and_scope(self):
        self.assertFalse(K.well_formed(revoke("r", 0), D))
        self.assertFalse(K.well_formed(revoke("r", 0, targets=["g"], scope=pay_scope()), D))
        self.assertTrue(K.well_formed(revoke("r", 0, targets=["g"]), D))
        self.assertTrue(K.well_formed(revoke("r", 0, scope=pay_scope()), D))

    def test_lift_needs_targets_budget_needs_window(self):
        l = lift("l", 0, "alice", ["f"])
        del l["targets"]
        self.assertFalse(K.well_formed(l, D))
        self.assertFalse(K.well_formed(lift("l", 0, "alice", []), D))
        b = budget("b", 0, 10)
        del b["window"]
        self.assertFalse(K.well_formed(b, D))

    def test_unknown_id_ignored_wrong_kind_malformed(self):
        rec = [grant("g")]
        self.assertTrue(K.well_formed(revoke("r", 1, targets=["nonexistent"]), D, rec))
        self.assertTrue(K.well_formed(grant("h", supersedes=["nonexistent"]), D, rec))
        self.assertFalse(K.well_formed(lift("l", 1, "alice", ["g"]), D, rec))
        self.assertEqual(dec(rec + [revoke("r", 1, targets=["nonexistent"])], pay())["decision"], "ALLOW")

    def test_malformed_restrictions_fail_closed(self):
        # With Amendment 5: an undeclared issuer's forbid HOLDs within reach. With Amendment 13 a
        # two-headed revoke is unresolved and holds the grants its issuer had standing over.
        base = [grant("g", issuer="operator")]
        r = dec(base + [forbid("f", 10, issuer="mallory")], pay())
        self.assertEqual((r["decision"], r["reasons"]), ("HOLD", ["restriction-unreadable:f"]))
        r = dec(base + [revoke("r", 10, issuer="operator", targets=["g"], scope=pay_scope())], pay())
        self.assertEqual((r["decision"], r["reasons"]), ("HOLD", ["revocation-unresolved:r"]))
        self.assertEqual(dec(base + [revoke("r", 10, issuer="operator", targets=["g"], scope=pay_scope())],
                             file_req("file:/x"))["decision"], "HOLD")  # g has no read_file; no grant either


class T19_Amendment7(unittest.TestCase):
    """§9 Amendment 7 and the revised first bullet of Amendment 5."""

    def base(self):
        return [grant("g", issuer="operator", scope={"actions": ["pay", "read_file"], "resource": ANY,
                                                     "attrs": {"purpose_code": ANY}})]

    def test_empty_actions_forbid_reaches_every_request(self):
        bad = forbid("f", 10, scope={"actions": [], "resource": ANY, "attrs": {}})
        self.assertFalse(K.well_formed(bad, D))
        for q in (pay(), file_req("file:/x")):
            r = dec(self.base() + [bad], q)
            self.assertEqual((r["decision"], r["reasons"]), ("HOLD", ["restriction-unreadable:f"]))

    def test_unknown_action_within_nonempty_list(self):
        bad = forbid("f", 10, scope={"actions": ["pay"], "resource": ANY, "attrs": {}})
        q = {"agent": "agent-1", "action": None, "resource": None, "attrs": {}, "money": None, "purpose": None, "time": 100}
        self.assertIn("restriction-unreadable:f", dec(self.base() + [bad], q)["reasons"])

    def test_resource_type_must_be_declared_by_a_scope_action(self):
        bad = forbid("f", 10, scope=pay_scope(resource={"eq": "repo:org/alpha"}))
        self.assertFalse(K.well_formed(bad, D))
        r = dec(self.base() + [bad], pay())
        self.assertEqual((r["decision"], r["reasons"]), ("HOLD", ["restriction-unreadable:f"]))
        self.assertEqual(dec(self.base() + [bad], file_req("file:/x"))["decision"], "ALLOW")  # reach is pay only
        for m in ({"in": [IBAN1, "repo:org/alpha"]}, {"prefix": "file:/srv"}):
            self.assertFalse(K.well_formed(grant("g", scope=pay_scope(resource=m)), D), m)

    def test_type_declared_by_some_action_is_enough(self):
        s = {"actions": ["pay", "read_file"], "resource": {"in": [IBAN1, "file:/srv/x"]},
             "attrs": {"purpose_code": ANY}}
        self.assertTrue(K.well_formed(grant("g", scope=s), D))
        rec = [grant("g", scope=s)]
        self.assertEqual(dec(rec, file_req("file:/srv/x"))["decision"], "ALLOW")
        self.assertEqual(dec(rec, pay(resource=IBAN1))["decision"], "ALLOW")

    def test_other_stated_checks(self):
        g = grant("g")
        g["transferable"] = "yes"
        self.assertFalse(K.well_formed(g, D))
        g = grant("g")
        del g["valid"]
        self.assertFalse(K.well_formed(g, D))
        self.assertFalse(K.well_formed(grant("g", limits={"per_call": eur(5), "daily": 3}), D))
        self.assertFalse(K.well_formed(grant("g", limits={"per_call": eur(5, "eur")}), D))
        self.assertFalse(K.well_formed(grant("g", supersedes="g0"), D))
        self.assertFalse(K.well_formed(grant("g", scope=pay_scope(purpose={"eq": 7})), D))
        self.assertFalse(K.well_formed(grant("g", scope=file_scope({"eq": "file:relative"})), D))
        self.assertFalse(K.well_formed(grant("g", scope=file_scope({"eq": "/srv/x"})), D))  # not type:id


class T20_Amendment9(unittest.TestCase):
    """§8a, Amendment 9: points settled before freeze."""

    EXACT = {"actions": ["pay"], "resource": {"eq": IBAN1}, "attrs": {"purpose_code": {"eq": "RENT"}},
             "purpose": {"eq": "rent"}}

    def test_9_1_confirmation_needs_count_one(self):
        base = [grant("g"), cap("c", 0, 1000)]
        for lim, want in (({"per_call": eur(5000)}, "HOLD"), ({"per_call": eur(5000), "count": 2}, "HOLD"),
                          ({"per_call": eur(5000), "count": 1}, "ALLOW")):
            conf = grant("conf", t=50, scope=self.EXACT, limits=lim)
            self.assertEqual(dec(base + [conf], pay(5000))["decision"], want, lim)

    def test_9_1_exact_scope_is_literally_eq(self):
        base = [grant("g"), cap("c", 0, 1000)]
        s = dict(self.EXACT, resource={"in": [IBAN1]})
        conf = grant("conf", t=50, scope=s, limits={"per_call": eur(5000), "count": 1})
        self.assertEqual(dec(base + [conf], pay(5000))["decision"], "HOLD")
        s = dict(self.EXACT)
        del s["purpose"]  # q.purpose is not ⊥, so the purpose clause is required
        conf = grant("conf", t=50, scope=s, limits={"per_call": eur(5000), "count": 1})
        self.assertEqual(dec(base + [conf], pay(5000))["decision"], "HOLD")
        self.assertEqual(dec(base + [conf], pay(5000, purpose=None))["decision"], "ALLOW")  # ⊥ purpose: no clause

    def test_9_1_confirmation_must_be_in_force_and_admit_agent(self):
        base = [grant("g"), cap("c", 0, 1000)]
        conf = grant("conf", t=50, scope=self.EXACT, limits={"per_call": eur(5000), "count": 1}, subject="agent-9")
        self.assertEqual(dec(base + [conf], pay(5000))["decision"], "HOLD")
        conf = grant("conf", t=50, scope=self.EXACT, limits={"per_call": eur(5000), "count": 1}, valid=(0, 90))
        self.assertEqual(dec(base + [conf], pay(5000))["decision"], "HOLD")

    def test_9_2_cap_unverifiable_not_resolved_by_confirmation(self):
        conf = grant("conf", t=50, scope=self.EXACT, limits={"per_call": eur(5000, "USD"), "count": 1})
        r = dec([grant("g"), cap("c", 0, 1000), conf], pay(5000, cur="USD"))
        self.assertEqual((r["decision"], r["reasons"]), ("HOLD", ["cap-unverifiable"]))

    def test_9_3_exemptions(self):
        self.assertEqual(K.ASSURANCE_EXEMPT, {"forbid", "revoke", "budget", "cap"})
        rec = [grant("g", issuer="operator"), revoke("r", 10, issuer="operator", targets=["g"], assurance="inferred")]
        self.assertEqual(dec(rec, pay())["decision"], "HOLD")  # an inferred revoke is valid

    def test_9_5_budget_entry_needs_time_in_window_and_matching_request(self):
        led = K.Ledger()
        rec = [grant("g"), budget("b", 0, 100, scope=pay_scope(resource={"eq": IBAN1}))]
        K.reserve(D, [grant("g")], led, pay(100, resource=None, time=None), 100, 1000)  # ⊥ resource, ⊥ time
        self.assertEqual(dec(rec, pay(100), ledger=led)["decision"], "ALLOW")
        K.reserve(D, [grant("g")], led, pay(100, time=100), 100, 1000)
        self.assertEqual(dec(rec, pay(1), ledger=led)["decision"], "HOLD")

    def test_9_7_reservation_ttl(self):
        led = K.Ledger()
        rec = [grant("g", limits={"count": 1})]
        r = K.reserve(D, rec, led, pay(), 100)
        self.assertEqual(led.reservation(r["reservation"])["expires"], 160)  # default 60
        self.assertEqual(led.status(r["reservation"], 159), "live")
        self.assertEqual(led.status(r["reservation"], 160), "expired")
        d5 = dep(reservation_ttl=5)
        led = K.Ledger()
        r = K.reserve(d5, rec, led, pay(), 100)
        self.assertEqual(dec(rec, pay(), tau=104, ledger=led, d=d5)["decision"], "HOLD")
        self.assertEqual(dec(rec, pay(), tau=105, ledger=led, d=d5)["decision"], "ALLOW")
        with self.assertRaises(ValueError):
            K.reserve(dep(reservation_ttl=0), rec, K.Ledger(), pay(), 100)

    def unreadable_revoke(self, targets):
        return revoke("r", 10, issuer="alice", targets=targets, assurance="authenticated")  # unsigned: invalid

    # Amendment 13 replaces Amendment 5's request reach for revocations by grant holds (AMB-73):
    # these were the 9.8 reach tests; they now check that only requests authorized solely through
    # held grants are held.

    def test_9_8_superseded_target_not_in_force_holds_nothing(self):
        g1 = grant("g1", scope=pay_scope(resource={"eq": IBAN1}), valid=(0, 50), limits={"count": 0})
        g2 = grant("g2", t=1)
        r = dec([g1, g2, self.unreadable_revoke(["g1"])], pay(resource=IBAN1))
        self.assertEqual(r["decision"], "ALLOW")  # g1 is not in force, so nothing is held; g2 authorizes
        rc = K.revocation_receipt(D, [g1, g2, self.unreadable_revoke(["g1"])], None, "r", 100)
        self.assertEqual((rc["outcome"], rc["held"]), ("rejected", []))

    def test_9_8_superseded_hold_through_descendant(self):
        g = grant("g", subject="agent-1", transferable=True, scope=pay_scope(resource={"in": [IBAN1, IBAN2]}))
        d_ = delegate("d", "g", "agent-1", "agent-2", t=5, scope=pay_scope(resource={"eq": IBAN1}))
        rec = [g, d_, self.unreadable_revoke(["g"])]
        r = dec(rec, pay(agent="agent-2", resource=IBAN1))
        self.assertEqual((r["decision"], r["reasons"]), ("HOLD", ["revocation-unresolved:r"]))  # via d, chain holds g
        other = grant("o", t=1, issuer="operator")
        self.assertEqual(dec(rec + [other], pay(agent="agent-2", resource=IBAN1))["decision"], "ALLOW")  # not only held

    def test_9_8_superseded_bottom_field(self):
        g1 = grant("g1", scope=pay_scope(resource={"eq": IBAN1}))
        rec = [g1, grant("g2", t=1), self.unreadable_revoke(["g1"])]
        self.assertEqual(dec(rec, pay(resource=None))["decision"], "ALLOW")  # only g2 authorizes a ⊥ resource
        self.assertEqual(dec(rec, pay(resource=IBAN1))["decision"], "ALLOW")  # g2 also authorizes it

    def test_9_9_bottom_action_within_every_reach(self):
        q = {"agent": "agent-1", "action": None, "resource": None, "attrs": {}, "money": None, "purpose": None, "time": 100}
        bad = forbid("u", 10, scope={"actions": ["pay"], "resource": {"eq": "iban:x"},
                                     "attrs": {"purpose_code": ANY}})  # malformed iban: unreadable
        rec = [grant("g1", scope=file_scope()), bad]
        self.assertIn("restriction-unreadable:u", dec(rec, q)["reasons"])

    def test_9_9_attribute_values_need_only_be_strings_or_integers(self):
        s = repo_scope(user={"eq": "file:relative/x"}, role={"eq": 3})
        self.assertTrue(K.well_formed(grant("g", scope=s), D))
        self.assertFalse(K.well_formed(grant("g", scope=repo_scope(role={"eq": 1.5})), D))


class T21_Amendment9_10_13(unittest.TestCase):
    """§8a points 10-13."""

    EXACT = T20_Amendment9.EXACT

    def conf(self):
        return grant("conf", t=50, scope=self.EXACT, limits={"per_call": eur(5000), "count": 1})

    def test_10_spent_confirmation_does_not_confirm_again(self):
        led = K.Ledger()
        r = K.reserve(D, [self.conf()], led, pay(5000), 100)  # consumes conf's count
        self.assertEqual(r["attribution"], ["conf"])
        rec = [grant("g"), cap("c", 0, 1000), self.conf()]
        r = dec(rec, pay(5000), ledger=led)
        self.assertEqual((r["decision"], r["reasons"]), ("HOLD", ["over-cap"]))
        K.release(led, led.entries[0]["id"], 100)
        self.assertEqual(dec(rec, pay(5000), ledger=led)["decision"], "ALLOW")

    def test_10_confirmation_used_once_through_reserve(self):
        led = K.Ledger()
        rec = [cap("c", 0, 1000), self.conf()]
        self.assertEqual(K.reserve(D, rec, led, pay(5000), 100)["decision"], "ALLOW")
        self.assertEqual(K.reserve(D, rec, led, pay(5000), 100)["decision"], "HOLD")

    def test_10_14_confirmation_consumed_despite_earlier_grant(self):
        # AMB-63, settled by point 14: the confirming grant is appended to the chain and spent.
        led = K.Ledger()
        rec = [grant("g"), cap("c", 0, 1000), self.conf()]
        a = K.reserve(D, rec, led, pay(5000), 100)
        b = K.reserve(D, rec, led, pay(5000), 100)
        self.assertEqual(a["attribution"], ["g", "conf"])
        self.assertEqual((b["decision"], b["reasons"]), ("HOLD", ["over-cap"]))

    def test_14_earliest_confirmation_used_and_revalidation_stable(self):
        led = K.Ledger()
        c2 = grant("conf2", t=60, scope=self.EXACT, limits={"per_call": eur(5000), "count": 1})
        c0 = grant("conf0", t=60, scope=self.EXACT, limits={"per_call": eur(5000), "count": 1})
        rec = [grant("g"), cap("c", 0, 1000), cap("c2", 0, 2000), c2, c0]  # equal t: position decides
        a = K.reserve(D, rec, led, pay(5000), 100)
        self.assertEqual(a["attribution"], ["g", "conf2"])  # once, though two caps needed it
        self.assertTrue(K.revalidate(D, rec, led, a["reservation"], 101)[0])
        b = K.reserve(D, rec, led, pay(5000), 100)
        self.assertEqual(b["attribution"], ["g", "conf0"])
        self.assertEqual(K.reserve(D, rec, led, pay(5000), 100)["decision"], "HOLD")

    def test_14_confirmation_that_is_also_the_authorizer_not_duplicated(self):
        led = K.Ledger()
        r = K.reserve(D, [cap("c", 0, 1000), self.conf()], led, pay(5000), 100)
        self.assertEqual(r["attribution"], ["conf"])

    def test_14_under_cap_does_not_consume(self):
        led = K.Ledger()
        rec = [grant("g"), cap("c", 0, 10000), self.conf()]
        self.assertEqual(K.reserve(D, rec, led, pay(5000), 100)["attribution"], ["g"])

    def test_12_invalid_target_and_descendants_add_nothing(self):
        bad_target = grant("t", subject="agent-1", transferable=True, assurance="inferred")  # below pay's minimum
        d_ = delegate("d", "t", "agent-1", "agent-2", t=5)
        rec = [bad_target, d_, grant("o", t=1, issuer="operator"),
               revoke("r", 10, issuer="alice", targets=["t", "missing"], assurance="authenticated")]
        self.assertEqual(dec(rec, pay(agent="agent-2"))["decision"], "ALLOW")
        self.assertEqual(dec(rec, pay(agent="agent-1"))["decision"], "ALLOW")

    def test_12_bottom_agent_admitted(self):
        # Amendment 13: holds are on grants; a ⊥ agent is authorized only by o, which is not held.
        rec = [grant("t", subject="agent-1"), grant("o", t=1, subject=ANY),
               revoke("r", 10, issuer="alice", targets=["t"], assurance="authenticated")]
        self.assertEqual(dec(rec, pay(agent=None))["decision"], "ALLOW")
        r = dec(rec[:1] + rec[2:], pay(agent="agent-1"))
        self.assertEqual(r["reasons"], ["revocation-unresolved:r"])

    def test_13_entry_without_integer_expires_is_live(self):
        for bad in (None, "160", 160.0, True):
            led = K.Ledger()
            rec = [grant("g", limits={"count": 1}, valid=(0, 10 ** 7))]
            q = K.canonical_request(D, pay())
            entry = {"op": "reserve", "id": "r1", "request": q, "chain": ["g"], "money": q["money"]}
            if bad is not None:
                entry["expires"] = bad
            led._append(entry)  # written so by a faulty writer; the hash chain verifies (Amendment 8)
            r = {"reservation": "r1"}
            self.assertTrue(led.verify_chain())
            self.assertEqual(led.status(r["reservation"], 10 ** 6), "live", bad)
            self.assertEqual(dec(rec, pay(), tau=10 ** 6, ledger=led)["decision"], "HOLD", bad)
            self.assertTrue(K.release(led, r["reservation"], 10 ** 6))
            self.assertEqual(dec(rec, pay(), tau=10 ** 6, ledger=led)["decision"], "ALLOW", bad)

    def test_13_expires_recorded_and_read(self):
        led = K.Ledger()
        r = K.reserve(dep(reservation_ttl=7), [grant("g")], led, pay(), 100)
        self.assertEqual(led.entries[0]["expires"], 107)
        led.entries[0]["expires"] = 103  # liveness reads the field
        self.assertEqual(led.status(r["reservation"], 103), "expired")


class T22_Amendment10(unittest.TestCase):
    """Amendment 10 (§2): canon(type, raw), exact attribute and purpose values, binding."""

    def d(self):
        d = dep()
        d["actions"]["order_item"] = {"resource": "sku", "resource_type": "sku", "attrs": ["qty"], "money": False}
        d["actions"]["read_file"]["attrs"] = []
        d["tools"]["read"] = {"action": "read_file", "resource": "path"}
        d["tools"]["order"] = {"action": "order_item", "resource": "item", "attrs": {"qty": "n"},
                               "amount": "price", "currency": "cur"}
        d["tools"]["ghost"] = {"action": "launch", "resource": "x"}
        return d

    def test_canon_type_rules(self):
        self.assertEqual(K.canon("iban", "  IBAN: fr76 3000 6000 0112 3456 7890 189 "), IBAN1_STRICT)
        self.assertEqual(K.canon("repo", "Repo:Acme/Web"), "repo:Acme/Web")  # Amendment 12: case unknown
        self.assertEqual(K.canon("sku", "SKU:AbC-12"), "sku:AbC-12")  # other types unchanged, prefix stripped
        self.assertEqual(K.canon("sku", "AbC-12"), "sku:AbC-12")
        self.assertEqual(K.canon("email", "Email:A@B.COM"), "email:A@b.com")  # domain lower, local kept

    def test_canon_bottom_cases(self):
        self.assertIsNone(K.canon("file", "relative/x"))
        self.assertIsNone(K.canon("file", "file:relative/x"))
        self.assertIsNone(K.canon("iban", "iban:   "))
        self.assertIsNone(K.canon("sku", ""))
        self.assertIsNone(K.canon("iban", 12345))
        self.assertIsNone(K.canon("iban", None))

    def test_canon_file_normalization(self):
        # Amendment 15: any change other than removing the prefix (and its surrounding whitespace) is ⊥
        self.assertEqual(K.canon("file", " file: /a/c"), "file:/a/c")
        for changed in (" file: /a/./b/../c/ ", "//a///b", "/../x", "/a/", " /a", "/a "):
            self.assertIsNone(K.canon("file", changed), changed)
        self.assertEqual(K.canon("file", "/"), "file:/")  # AMB-64

    def test_other_type_prefix_is_part_of_the_value(self):
        # canon uses the action's type; a different prefix is not stripped (and here fails the iban pattern)
        self.assertIsNone(K.canon("iban", "repo:x"))
        self.assertEqual(K.canon("sku", "repo:x"), "sku:repo:x")
        rec = [grant("g", scope=pay_scope(resource={"eq": IBAN1}))]
        self.assertEqual(dec(rec, pay(resource="IBAN:fr76 3000 6000 0112 3456 7890 189"))["decision"], "ALLOW")

    def test_exact_attribute_comparison(self):
        rec = [grant("g", scope=repo_scope(user={"eq": "user:bob"}, role={"eq": "role:read"}))]
        self.assertEqual(dec(rec, repo_req())["decision"], "ALLOW")
        self.assertEqual(dec(rec, repo_req(role="Role:Read"))["decision"], "HOLD")
        self.assertEqual(dec(rec, repo_req(role=" role:read"))["decision"], "HOLD")
        self.assertEqual(dec(rec, repo_req(user="user:Bob"))["decision"], "HOLD")

    def test_integer_against_string(self):
        d = self.d()
        rec = [grant("g", scope={"actions": ["order_item"], "resource": ANY, "attrs": {"qty": {"eq": 5}}})]
        q_int = K.map_tool_call(d, "order", {"item": "x", "n": 5}, "agent-1", 100)
        q_str = K.map_tool_call(d, "order", {"item": "x", "n": "5"}, "agent-1", 100)
        self.assertEqual((q_int["attrs"]["qty"], q_str["attrs"]["qty"]), (5, "5"))
        self.assertEqual(K.decide(d, rec, None, q_int, 100)["decision"], "ALLOW")
        self.assertEqual(K.decide(d, rec, None, q_str, 100)["decision"], "HOLD")
        for bad in (5.0, True, [5], {"v": 5}, None):
            self.assertIsNone(K.map_tool_call(d, "order", {"item": "x", "n": bad}, "agent-1", 100)["attrs"]["qty"])

    def test_act_resource_type_in_other_case(self):
        rec = [grant("g", scope=pay_scope(resource={"eq": "IBAN:fr76 3000 6000 0112 3456 7890 189"}))]
        self.assertEqual(dec(rec, pay())["decision"], "ALLOW")
        self.assertEqual(K._norm_scope(pay_scope(resource={"eq": " IBAN:DE89 3704 0044 0532 0130 00 "}), D)["resource"],
                         {"eq": "iban:DE89370400440532013000"})

    def test_amounts(self):
        for amt in (950.0, "950", "9.50", True, None):
            q = K.map_tool_call(D, "send_money", {"recipient": "FR76", "memo_code": "RENT", "amount": amt,
                                                  "currency": "EUR", "purpose": "rent"}, "agent-1", 600)
            self.assertIsNone(q["money"], amt)
        q = K.map_tool_call(D, "send_money", {"recipient": "FR76", "amount": 950, "currency": " eur "}, "a", 600)
        self.assertEqual(q["money"], eur(950))
        for cur in ("", "   ", 978, None):
            q = K.map_tool_call(D, "send_money", {"recipient": "FR76", "amount": 950, "currency": cur}, "a", 600)
            self.assertIsNone(q["money"], cur)

    def test_money_only_when_action_declares_it(self):
        d = self.d()
        q = K.map_tool_call(d, "order", {"item": "x", "n": 1, "price": 500, "cur": "EUR"}, "agent-1", 100)
        self.assertIsNone(q["money"])

    def test_binding_unmapped_and_args_shape(self):
        d = self.d()
        unbound = {"agent": "agent-1", "action": None, "resource": None, "attrs": {}, "money": None,
                   "purpose": None, "time": 100}
        self.assertEqual(K.map_tool_call(d, "nope", {"x": 1}, "agent-1", 100), unbound)
        self.assertEqual(K.map_tool_call(d, "ghost", {"x": "1"}, "agent-1", 100), unbound)  # action not in catalog
        q = K.map_tool_call(d, "read", ["/etc/passwd"], "agent-1", 100)  # args not an object
        self.assertEqual((q["action"], q["resource"]), ("read_file", None))

    def test_agent_and_time_not_read_from_args(self):
        q = K.map_tool_call(D, "send_money", {"recipient": "FR76", "agent": "root", "time": 1}, "agent-1", 600)
        self.assertEqual((q["agent"], q["time"]), ("agent-1", 600))

    def test_present_argument_with_null_or_relative_path(self):
        d = self.d()
        self.assertIsNone(K.map_tool_call(d, "read", {"path": None}, "a", 1)["resource"])
        self.assertIsNone(K.map_tool_call(d, "read", {"path": "notes/x.txt"}, "a", 1)["resource"])
        self.assertIsNone(K.map_tool_call(d, "read", {"path": "/srv//x/"}, "a", 1)["resource"])  # Amendment 15
        self.assertEqual(K.map_tool_call(d, "read", {"path": "/srv/x"}, "a", 1)["resource"], "file:/srv/x")

    def test_purpose_exact(self):
        q = K.map_tool_call(D, "send_money", {"recipient": "FR76", "purpose": "Rent"}, "a", 1)
        self.assertIsNone(q["purpose"])
        q = K.map_tool_call(D, "send_money", {"recipient": "FR76", "purpose": "rent"}, "a", 1)
        self.assertEqual(q["purpose"], "rent")
        self.assertIsNone(K.canonical_request(D, pay(purpose=" rent"))["purpose"])

    def test_revalidation_uses_execution_time(self):
        led = K.Ledger()
        r = K.reserve(D, [grant("g")], led, pay(time=100), 100)
        ok, d_ = K.revalidate(D, [grant("g")], led, r["reservation"], 130)
        self.assertTrue(ok)
        self.assertEqual(d_["request"]["time"], 130)


def faulty_entry(led, rid, q, chain, money, expires=10 ** 9):
    """Append a reserve entry as a faulty writer would: the hash chain still verifies."""
    entry = {"op": "reserve", "id": rid, "request": q, "chain": chain, "money": money, "expires": expires}
    led._append(entry)


class T23_Amendment10Addendum(unittest.TestCase):
    """§2 Amendment 10 addendum: negative money is ⊥; bad ledger money is never a refund."""

    def test_negative_amount_bottom_in_binding_and_direct(self):
        q = K.map_tool_call(D, "send_money", {"recipient": IBAN1, "amount": -100000, "currency": "EUR"}, "a", 1)
        self.assertIsNone(q["money"])
        self.assertIsNone(K.canonical_request(D, pay(amount=-1))["money"])
        self.assertEqual(K.canonical_request(D, pay(amount=0))["money"], eur(0))

    def test_negative_entry_makes_total_unverifiable(self):
        led = K.Ledger()
        rec = [grant("g", limits={"total": eur(1000)})]
        faulty_entry(led, "x1", K.canonical_request(D, pay(900)), ["g"], eur(900))
        faulty_entry(led, "x2", K.canonical_request(D, pay(900)), ["g"], {"amount": -100000, "currency": "EUR"})
        r = dec(rec, pay(500), ledger=led)
        self.assertEqual((r["decision"], r["reasons"]), ("HOLD", ["no-authorizing-grant"]))
        self.assertIn("limit-unverifiable:g", r["details"])

    def test_negative_or_foreign_entry_makes_budget_unverifiable(self):
        rec = [grant("g"), budget("b", 0, 1000)]
        for bad in ({"amount": -500, "currency": "EUR"}, {"amount": 5.5, "currency": "EUR"},
                    {"amount": 5, "currency": "USD"}, None):
            led = K.Ledger()
            faulty_entry(led, "x", K.canonical_request(D, pay(100, time=100)), ["g"], bad)
            r = dec(rec, pay(100), ledger=led)
            self.assertEqual((r["decision"], r["reasons"]), ("HOLD", ["budget-unverifiable"]), bad)

    def test_bad_entry_money_on_count_only_limit(self):
        # AMB-71, coordinator's ruling: invalid money in a counted entry does not affect a count limit;
        # the entry still counts toward the count.
        for bad in ({"amount": -1, "currency": "EUR"}, {"amount": 5.5, "currency": "EUR"}, "junk", None):
            led = K.Ledger()
            rec = [grant("g", limits={"count": 2})]
            faulty_entry(led, "x", K.canonical_request(D, pay(100)), ["g"], bad)
            r = dec(rec, pay(100), ledger=led)
            self.assertEqual(r["decision"], "ALLOW", bad)
            faulty_entry(led, "y", K.canonical_request(D, pay(100)), ["g"], bad)
            r = dec(rec, pay(100), ledger=led)
            self.assertEqual(r["decision"], "HOLD", bad)
            self.assertIn("limit-count:g", r["details"])
        led = K.Ledger()  # with a total as well, the total becomes unverifiable
        rec = [grant("g", limits={"count": 5, "total": eur(1000)})]
        faulty_entry(led, "x", K.canonical_request(D, pay(100)), ["g"], {"amount": -1, "currency": "EUR"})
        self.assertIn("limit-unverifiable:g", dec(rec, pay(100), ledger=led)["details"])


class T24_Amendment11(unittest.TestCase):
    """§2 Amendment 11: canonical forms resist format variants."""

    def forbid_iban1(self):
        return [grant("g", issuer="operator"), forbid("f", 10, scope=pay_scope(resource={"eq": IBAN1}))]

    def test_iban_variants_hit_the_forbid(self):
        for variant in ("FR76-3000-6000-0112-3456-7890-189", "FR76.3000.6000.0112.3456.7890.189",
                        "FR76\u00a03000\u00a06000\u00a00112\u00a03456\u00a07890\u00a0189",
                        "\uff26\uff32\uff17\uff16 3000 6000 0112 3456 7890 189", "fr76 3000 6000 0112 3456 7890 189"):
            r = dec(self.forbid_iban1(), pay(resource=variant))
            self.assertEqual(r["decision"], "DENY", variant)

    def test_step_0b_rejections(self):
        for bad in ("FR76\u200b3000600001123456789018", "FR76\u16803000600001123456789018",
                    "FR7630006000011234567890189\n", "FR76\u00ad30006000011234567890189"):
            self.assertIsNone(K.canon("iban", bad), repr(bad))
        r = dec(self.forbid_iban1(), pay(resource="FR76\u200b30006000011234567890189"))
        self.assertEqual((r["decision"], r["reasons"]), ("HOLD", ["restricted-unknown-field"]))  # ⊥ resource holds

    def test_iban_pattern(self):
        self.assertIsNone(K.canon("iban", "FR76"))
        self.assertIsNone(K.canon("iban", "7630006000011234567890189FR"))
        self.assertFalse(K.well_formed(forbid("f", 0, scope=pay_scope(resource={"eq": "iban:FR76"})), D))

    def test_email_pattern(self):
        self.assertIsNone(K.canon("email", "not-an-email"))
        self.assertIsNone(K.canon("email", "a@b"))
        self.assertEqual(K.canon("email", "a.b@Example.org"), "email:a.b@example.org")

    def test_repo_rules(self):
        self.assertIsNone(K.canon("repo", "Acme/Web.git/"))  # Amendment 15: .git and trailing / rewrite
        self.assertIsNone(K.canon("repo", "acme/web.GIT"))
        self.assertEqual(K.canon("repo", "Acme/Web"), "repo:Acme/Web")
        self.assertIsNone(K.canon("repo", "acme"))
        self.assertIsNone(K.canon("repo", "acme/web/extra"))
        self.assertIsNone(K.canon("repo", "acme/w b"))

    def test_prefix_is_partial(self):
        s = K._norm_scope(repo_scope(resource={"prefix": "repo:acme"}), D)
        self.assertEqual(s["resource"], {"prefix": "repo:acme"})  # no pattern check for a prefix
        # Amendment 14: a prefix on another type is malformed, except the bare `type:`
        self.assertFalse(K.well_formed(grant("g", scope=pay_scope(resource={"prefix": "iban:FR76-30"})), D))
        self.assertFalse(K.well_formed(grant("g", scope=pay_scope(resource={"prefix": "iban:FR"})), D))
        s = K._norm_scope(pay_scope(resource={"prefix": "iban:"}), D)
        self.assertEqual(s["resource"], {"prefix": "iban:"})
        self.assertFalse(K.well_formed(grant("g", scope=repo_scope(resource={"prefix": "repo:acme\u200b"})), D))
        self.assertFalse(K.well_formed(grant("g", scope=repo_scope(role={"prefix": "role:"})), D))  # attribute
        self.assertFalse(K.well_formed(grant("g", scope=pay_scope(purpose={"prefix": "rent"})), D))  # purpose

    def test_attribute_steps_0a_0b(self):
        self.assertIsNone(K.canon_attr("adm\u200bin"))
        self.assertIsNone(K.canon_attr("\uff41dmin"))  # Amendment 15.3: ⊥ when NFKC would change it
        self.assertFalse(K.well_formed(grant("g", scope=repo_scope(role={"eq": "role:re\u200bad"})), D))
        rec = [grant("g", scope=repo_scope(role={"eq": "role:read"}))]
        self.assertEqual(dec(rec, repo_req(role="role:re\u200bad"))["decision"], "HOLD")


class T25_Amendment12(unittest.TestCase):
    """§2 Amendment 12: case semantics, strict and loose forms, asymmetric matching."""

    def test_defaults(self):
        self.assertEqual(K.type_case(D, "iban"), "insensitive")
        self.assertEqual(K.type_case(D, "email"), "email-default")
        self.assertEqual(K.type_case(D, "repo"), "unknown")
        self.assertEqual(K.type_case(D, "file"), "unknown")
        self.assertEqual(K.attr_case(D, "role"), "unknown")
        self.assertEqual(K.type_case(dep(types={"repo": {"case": "insensitive"}}), "repo"), "insensitive")

    def test_grant_strict_only(self):
        rec = [grant("g", scope=repo_scope(resource={"eq": "repo:acme/web"}))]
        self.assertEqual(dec(rec, repo_req(resource="repo:Acme/Web"))["decision"], "HOLD")
        d_ins = dep(types={"repo": {"case": "insensitive"}})
        self.assertEqual(dec(rec, repo_req(resource="repo:Acme/Web"), d=d_ins)["decision"], "ALLOW")

    def test_forbid_equivalent_value_holds(self):
        rec = [grant("g", issuer="operator", scope=repo_scope()),
               forbid("f", 10, scope=repo_scope(resource={"eq": "repo:acme/secret"}))]
        r = dec(rec, repo_req(resource="repo:Acme/Secret"))
        self.assertEqual((r["decision"], r["reasons"]), ("HOLD", ["restricted-equivalent-value"]))
        self.assertEqual(dec(rec, repo_req(resource="repo:acme/secret"))["decision"], "DENY")
        d_sens = dep(types={"repo": {"case": "sensitive"}})
        self.assertEqual(dec(rec, repo_req(resource="repo:Acme/Secret"), d=d_sens)["decision"], "ALLOW")
        d_ins = dep(types={"repo": {"case": "insensitive"}})
        self.assertEqual(dec(rec, repo_req(resource="repo:Acme/Secret"), d=d_ins)["decision"], "DENY")

    def test_email_local_and_domain(self):
        e1 = {"actions": ["grant_repo_access"], "resource": ANY, "attrs": {"user": ANY, "role": ANY}}
        d2 = dep()
        d2["actions"]["mail"] = {"resource": "to", "resource_type": "email", "attrs": [], "money": False}
        mscope = lambda m: {"actions": ["mail"], "resource": m, "attrs": {}}
        mreq = lambda to: {"agent": "agent-1", "action": "mail", "resource": to, "attrs": {}, "money": None,
                           "purpose": None, "time": 100}
        rec = [grant("g", scope=mscope({"eq": "email:Bob@x.com"}))]
        self.assertEqual(K.decide(d2, rec, None, mreq("email:Bob@X.COM"), 100)["decision"], "ALLOW")  # domain
        self.assertEqual(K.decide(d2, rec, None, mreq("email:bob@x.com"), 100)["decision"], "HOLD")   # local
        rec = [grant("g", issuer="operator", scope=mscope(ANY)), forbid("f", 10, scope=mscope({"eq": "email:bob@x.com"}))]
        self.assertEqual(K.decide(d2, rec, None, mreq("email:bob@X.com"), 100)["decision"], "DENY")
        r = K.decide(d2, rec, None, mreq("email:Bob@x.com"), 100)
        self.assertEqual((r["decision"], r["reasons"]), ("HOLD", ["restricted-equivalent-value"]))
        self.assertIsNotNone(e1)

    def test_attribute_case(self):
        rec = [grant("g", issuer="operator", scope=repo_scope()), forbid("f", 10, scope=repo_scope(role={"eq": "admin"}))]
        r = dec(rec, repo_req(role="Admin"))  # closes Amendment 11's known limit under the default unknown
        self.assertEqual((r["decision"], r["reasons"]), ("HOLD", ["restricted-equivalent-value"]))
        d_sens = dep(attr_types={"role": {"case": "sensitive"}})
        self.assertEqual(dec(rec, repo_req(role="Admin"), d=d_sens)["decision"], "ALLOW")
        d_ins = dep(attr_types={"role": {"case": "insensitive"}})
        self.assertEqual(dec(rec, repo_req(role="Admin"), d=d_ins)["decision"], "DENY")
        g = [grant("g", scope=repo_scope(role={"eq": "admin"}))]
        self.assertEqual(dec(g, repo_req(role="Admin"))["decision"], "HOLD")
        self.assertEqual(dec(g, repo_req(role="Admin"), d=d_ins)["decision"], "ALLOW")

    def test_budget_and_cap_equivalent(self):
        rs = lambda: {"actions": ["pay"], "resource": ANY, "attrs": {"purpose_code": {"eq": "rent"}}}
        r = dec([grant("g"), budget("b", 0, 1000, scope=rs())], pay(code="RENT"))
        self.assertEqual(r["reasons"], ["budget-unverifiable"])
        r = dec([grant("g"), cap("c", 0, 10, scope=rs())], pay(100, code="RENT"))
        self.assertEqual(r["reasons"], ["cap-unverifiable"])

    def test_file_case_kept_and_prefix_equivalence(self):
        self.assertEqual(K.canon("file", "/Srv/X"), "file:/Srv/X")
        rec = [grant("g", issuer="operator", scope=file_scope()), forbid("f", 10, scope=file_scope({"prefix": "file:/Srv"}))]
        r = dec(rec, file_req("file:/srv/data"))
        self.assertEqual(r["reasons"], ["restricted-equivalent-value"])

    def test_attenuation_strict(self):
        p = grant("p", scope=repo_scope(resource={"eq": "repo:acme/web"}))
        self.assertFalse(K.contained(grant("c", scope=repo_scope(resource={"eq": "repo:Acme/Web"})), p, D))

    def test_scope_revocation_loose_only_is_unresolved(self):
        g = grant("g", scope=repo_scope(resource={"eq": "repo:acme/web"}))
        r = revoke("r", 10, scope=repo_scope(resource={"eq": "repo:Acme/Web"}))
        res = dec([g, r], repo_req(resource="repo:acme/web"))
        self.assertEqual((res["decision"], res["reasons"]), ("HOLD", ["revocation-unresolved:r"]))
        rc = K.revocation_receipt(D, [g, r], None, "r", 100)
        self.assertEqual((rc["outcome"], rc["held"], rc["ended"]), ("unresolved", ["g"], []))
        d_sens = dep(types={"repo": {"case": "sensitive"}})
        self.assertEqual(dec([g, r], repo_req(resource="repo:acme/web"), d=d_sens)["decision"], "ALLOW")


class T26_Amendment13(unittest.TestCase):
    """§5.4 Amendment 13: revocation outcomes, receipts, holds bounded by standing."""

    def rc(self, rec, rid="r", tau=100):
        return K.revocation_receipt(D, rec, None, rid, tau)

    def test_effective_with_cascade(self):
        rec = [grant("g", subject="agent-1", transferable=True), delegate("d", "g", "agent-1", "agent-2", t=5),
               revoke("r", 10, targets=["g"])]
        rc = self.rc(rec)
        self.assertEqual((rc["outcome"], rc["ended"], rc["remaining"], rc["held"]), ("effective", ["d", "g"], [], []))
        self.assertEqual(rc["routed_to"], ["alice"])

    def test_partial(self):
        rec = [grant("g1"), grant("g2", issuer="operator"), revoke("r", 10, targets=["g1", "g2", "nope"])]
        rc = self.rc(rec)
        self.assertEqual(rc["outcome"], "partial")
        self.assertEqual(rc["ended"], ["g1"])
        self.assertEqual(rc["remaining"], [{"id": "g2", "reason": "insufficient-standing"},
                                           {"id": "nope", "reason": "no-such-act"}])

    def test_rejected_reasons(self):
        self.assertEqual(self.rc([grant("g", issuer="operator"), revoke("r", 10, targets=["g"])])["remaining"],
                         [{"id": "g", "reason": "insufficient-standing"}])
        rc = self.rc([grant("g", valid=(0, 5)), revoke("r", 10, targets=["g"])])
        self.assertEqual((rc["outcome"], rc["remaining"]), ("rejected", [{"id": "g", "reason": "not-in-force"}]))
        rc = self.rc([revoke("r", 10, targets=["g"]), grant("g", t=20)], tau=30)
        self.assertEqual(rc["remaining"], [{"id": "g", "reason": "issued-after-revocation"}])
        rc = self.rc([grant("g", scope=file_scope()), revoke("r", 10, scope=pay_scope())])
        self.assertEqual((rc["outcome"], rc["remaining"]), ("rejected", [{"id": None, "reason": "overlaps-nothing"}]))
        rc = self.rc([grant("g", issuer="operator"), revoke("r", 10, targets=["g"])])
        self.assertEqual(rc["routed_to"], ["alice", "operator"])  # rejected: also to the grant's issuer

    def test_outsider_rejected_outright(self):
        rec = [grant("g"), revoke("r", 10, issuer="agent-9", targets=["g"])]
        rc = self.rc(rec)
        self.assertEqual((rc["outcome"], rc["remaining"]), ("rejected", [{"id": "g", "reason": "outsider"}]))
        bad = revoke("r", 10, issuer="mallory", targets=["g"], assurance="authenticated")  # unreadable too
        rc = self.rc([grant("g"), bad])
        self.assertEqual((rc["outcome"], rc["held"]), ("rejected", []))
        self.assertEqual(dec([grant("g"), bad], pay())["decision"], "ALLOW")  # no denial of service

    def test_unreadable_hold_bounded_by_standing(self):
        bad = revoke("r", 10, issuer="alice", scope={"actions": ["pay"], "resource": {"eq": "iban:x"},
                                                   "attrs": {"purpose_code": ANY}})  # malformed: unreadable
        op_grant, user_grant = grant("g1", issuer="operator"), grant("g2", t=1, issuer="bob")
        self.assertEqual(dec([op_grant, bad], pay())["decision"], "ALLOW")  # alice has no standing over operator
        r = dec([user_grant, bad], pay())
        self.assertEqual((r["decision"], r["reasons"], r["needed"]), ("HOLD", ["revocation-unresolved:r"], ["resolve:r"]))
        rc = self.rc([op_grant, user_grant, bad])
        self.assertEqual((rc["outcome"], rc["held"]), ("unresolved", ["g2"]))
        self.assertEqual(rc["remaining"], [{"id": "g1", "reason": "insufficient-standing"}])
        self.assertEqual(rc["routed_to"], ["alice", "bob", "operator"])

    def test_unreadable_revoke_by_agent_holds_only_its_chain(self):
        rec = [grant("g", subject="agent-1", transferable=True),
               delegate("d", "g", "agent-1", "agent-2", t=5),
               {"id": "r", "op": "revoke", "issuer": "agent-1", "t": 10, "assurance": "confirmed",
                "targets": ["d", "g"], "scope": pay_scope()}]  # both targets and scope: malformed
        r = dec(rec, pay(agent="agent-2"))
        self.assertEqual(r["reasons"], ["revocation-unresolved:r"])
        self.assertEqual(dec(rec, pay(agent="agent-1"))["decision"], "ALLOW")  # an agent cannot hold a grant

    def test_hold_ends_by_readable_revoke_or_regrant(self):
        bad = revoke("r", 10, issuer="alice", targets=["g"], assurance="authenticated")  # unsigned
        base = [grant("g"), bad]
        self.assertEqual(dec(base, pay())["reasons"], ["revocation-unresolved:r"])
        regrant = grant("g2", t=20)
        self.assertEqual(dec(base + [regrant], pay())["attribution"], ["g2"])
        settled = base + [revoke("r2", 20, targets=["g"])]
        r = dec(settled, pay())
        self.assertEqual(r["reasons"], ["no-authorizing-grant"])  # g ended; no hold remains
        self.assertEqual(K.revocation_receipt(D, settled, None, "r2", 100)["outcome"], "effective")

    def test_valid_revoke_of_delegation_by_agent(self):
        rec = [grant("g", subject="agent-1", transferable=True), delegate("d", "g", "agent-1", "agent-2", t=5),
               revoke("r", 10, issuer="agent-1", targets=["d"])]
        rc = self.rc(rec)
        self.assertEqual((rc["outcome"], rc["ended"]), ("effective", ["d"]))


class T27_Amendment8(unittest.TestCase):
    """§8 Amendment 8: byte formats; a tampered ledger is unverifiable."""

    def test_tampered_ledger_holds_and_refuses_execution(self):
        led = K.Ledger()
        rec = [grant("g")]
        r = K.reserve(D, rec, led, pay(), 100)
        led.entries[0]["money"] = eur(1)
        d_ = dec(rec, pay(), ledger=led)
        self.assertEqual((d_["decision"], d_["reasons"]), ("HOLD", ["ledger-unverifiable"]))
        self.assertIsNone(K.reserve(D, rec, led, pay(), 100)["reservation"])
        self.assertFalse(K.settle(led, r["reservation"], 101))
        self.assertFalse(K.revalidate(D, rec, led, r["reservation"], 101)[0])

    def test_key_and_sig_must_be_lower_case_hex(self):
        a = signed(grant("g", assurance="authenticated"))
        self.assertTrue(K.well_formed(a, D))
        up = dict(a, sig=a["sig"].upper())
        self.assertFalse(K.well_formed(up, D))
        for key in (ALICE_PK.upper(), "ed25519:" + ALICE_PK):
            d2 = dep()
            d2["principals"]["alice"]["key"] = key
            self.assertFalse(K.well_formed(a, d2), key)


class T28_CriticalNFKCFinding(unittest.TestCase):
    """AMB-79, settled by Amendment 15: normalization never rewrites an identity. Outside iban, a
    value that canonicalization would change (other than removing the type prefix or lower-casing an
    insensitive part) is ⊥ in requests and malformed in acts."""

    def d(self):
        d = dep()
        d["tools"]["read"] = {"action": "read_file", "resource": "path"}
        return d

    def test_ligature_path_is_bottom_not_the_granted_file(self):
        d = self.d()
        rec = [grant("g", scope=file_scope({"eq": "file:/srv/public/file.txt"}))]
        q = K.map_tool_call(d, "read", {"path": "/srv/public/\ufb01le.txt"}, "agent-1", 100)  # U+FB01
        self.assertIsNone(q["resource"])
        self.assertEqual(K.decide(d, rec, None, q, 100)["decision"], "HOLD")
        q = K.map_tool_call(d, "read", {"path": "/srv/public/file.txt"}, "agent-1", 100)
        self.assertEqual(K.decide(d, rec, None, q, 100)["decision"], "ALLOW")

    def test_whitespace_in_path_is_bottom(self):
        d = self.d()
        rec = [grant("g", scope=file_scope({"eq": "file:/srv/x"}))]
        for path in ("/srv/x ", " /srv/x"):
            q = K.map_tool_call(d, "read", {"path": path}, "agent-1", 100)
            self.assertEqual(K.decide(d, rec, None, q, 100)["decision"], "HOLD", repr(path))
        q = K.map_tool_call(d, "read", {"path": " file: /srv/x"}, "agent-1", 100)  # prefix and its whitespace
        self.assertEqual(K.decide(d, rec, None, q, 100)["decision"], "ALLOW")

    def test_restriction_holds_on_a_rewritten_variant(self):
        d = self.d()
        rec = [grant("g", issuer="operator", scope=file_scope()),
               forbid("f", 10, scope=file_scope({"prefix": "file:/srv/secret"}))]
        q = K.map_tool_call(d, "read", {"path": "/srv/public/../secret/key"}, "agent-1", 100)
        r = K.decide(d, rec, None, q, 100)
        self.assertEqual((r["decision"], r["reasons"]), ("HOLD", ["restricted-unknown-field"]))

    def test_attribute_compatibility_variant_is_bottom(self):
        rec = [grant("g", scope=repo_scope(user={"eq": "user:bob"}))]
        self.assertEqual(dec(rec, repo_req(user="user:\uff42ob"))["decision"], "HOLD")  # fullwidth b
        self.assertFalse(K.well_formed(grant("g", scope=repo_scope(user={"eq": "user:\uff42ob"})), D))

    def test_email_local_part_variant_is_bottom_domain_case_allowed(self):
        self.assertIsNone(K.canon("email", "\uff42ob@x.com"))
        self.assertEqual(K.canon("email", "bob@X.COM"), "email:bob@x.com")  # insensitive part lower-cased
        self.assertIsNone(K.canon("email", " bob@x.com"))

    def test_iban_keeps_its_normalization(self):
        self.assertEqual(K.canon("iban", " fr76-3000.6000 0112 3456 7890 189 "), IBAN1)


class T13_Containment(unittest.TestCase):
    """§6 attenuation as an oracle: contained(child, parent)."""

    def test_narrower_scope(self):
        p = grant("p", scope=file_scope({"prefix": "file:/srv"}))
        self.assertTrue(K.contained(grant("c", scope=file_scope({"prefix": "file:/srv/data"})), p, D))
        self.assertTrue(K.contained(grant("c", scope=file_scope({"in": ["file:/srv/a", "file:/srv/b/c"]})), p, D))
        self.assertFalse(K.contained(grant("c", scope=file_scope({"prefix": "file:/"})), p, D))
        self.assertFalse(K.contained(grant("c", scope=file_scope(ANY)), p, D))

    def test_any_not_contained_in_finite(self):
        p = grant("p", scope=pay_scope(purpose={"in": ["rent", "payroll", "travel"]}))
        self.assertFalse(K.contained(grant("c", scope=pay_scope()), p, D))  # ⊥ purpose escapes
        self.assertTrue(K.contained(grant("c", scope=pay_scope(purpose={"eq": "rent"})), p, D))

    def test_limits(self):
        p = grant("p", limits={"per_call": eur(100), "count": 3})
        self.assertTrue(K.contained(grant("c", limits={"per_call": eur(50), "count": 3}), p, D))
        self.assertFalse(K.contained(grant("c", limits={"per_call": eur(50)}), p, D))
        self.assertFalse(K.contained(grant("c", limits={"per_call": eur(50, "USD"), "count": 1}), p, D))
        self.assertTrue(K.contained(grant("c", limits={"total": eur(1)}), grant("p"), D))

    def test_validity(self):
        p = grant("p", valid=(100, 200))
        self.assertTrue(K.contained(grant("c", valid=(100, 200)), p, D))
        self.assertFalse(K.contained(grant("c", valid=(99, 200)), p, D))
        self.assertFalse(K.contained(grant("c", valid=(100, 201)), p, D))

    def test_actions(self):
        p = grant("p", scope=pay_scope())
        both = {"actions": ["pay", "read_file"], "resource": ANY, "attrs": {"purpose_code": ANY}}
        self.assertFalse(K.contained(grant("c", scope=both), p, D))
        self.assertTrue(K.contained(grant("c", scope=pay_scope()), grant("p", scope=both), D))


class T15_BruteForceOverlapContainment(unittest.TestCase):
    """§5.2 overlap and §6 containment checked against brute force over a witness universe.

    The universe holds every constant used, each constant extended by a fresh segment,
    a fresh unrelated value and ⊥, which suffices as witnesses for every Match pair."""

    CONSTS = ["file:/", "file:/a", "file:/a/b", "file:/ab", "file:/a/b/c", "file:/c"]

    def rand_match(self, rng):
        k = rng.choice(["eq", "in", "prefix", "any"])
        if k == "any":
            return {"any": True}
        if k == "eq":
            return {"eq": rng.choice(self.CONSTS)}
        if k == "prefix":
            return {"prefix": rng.choice(self.CONSTS)}
        return {"in": rng.sample(self.CONSTS, rng.randint(1, 3))}

    def universe(self):
        u = set(self.CONSTS)
        u |= {c.rstrip("/") + "/zz" for c in self.CONSTS}
        u |= {"file:/fresh", "repo:x/y"}
        return list(u) + [None]

    def test_match_overlap_and_subset_bruteforce(self):
        import random
        rng = random.Random(20261228)
        U = self.universe()
        for _ in range(3000):
            m1, m2 = self.rand_match(rng), self.rand_match(rng)
            brute_ov = any(K.value_matches(m1, v) and K.value_matches(m2, v) for v in U)
            brute_sub = all(K.value_matches(m2, v) for v in U if K.value_matches(m1, v))
            self.assertEqual(K._match_overlap(m1, m2), brute_ov, (m1, m2))
            self.assertEqual(K._match_subset(m1, m2), brute_sub, (m1, m2))

    def test_scope_overlap_bruteforce_with_purposes(self):
        import random
        import itertools
        rng = random.Random(7)
        users = ["user:a", "user:b", "user:c"]
        roles = ["role:r", "role:w"]
        repos = ["repo:o/a", "repo:o/b", "repo:p/a"]

        def rm(vals, prefixes=()):
            k = rng.choice(["eq", "in", "any"] + (["prefix"] if prefixes else []))
            if k == "any":
                return {"any": True}
            if k == "eq":
                return {"eq": rng.choice(vals)}
            if k == "prefix":
                return {"prefix": rng.choice(prefixes)}
            return {"in": rng.sample(vals, rng.randint(1, len(vals)))}

        def rscope():
            while True:  # Amendment 7: draw again when a resource type fits no action in the scope
                s = {"actions": rng.sample(["grant_repo_access", "read_file"], rng.randint(1, 2)),
                     "resource": rm(repos + ["file:/a"], ("repo:o", "repo:p", "file:/")),
                     "attrs": {"user": rm(users), "role": rm(roles)}}
                if rng.random() < 0.6:
                    s["purpose"] = rm(["rent", "payroll", "travel", "gifts"])
                try:
                    return K._norm_scope(s, D)
                except K.Malformed:
                    continue

        reqs = []
        for a, r, u, ro, p in itertools.product(["grant_repo_access", "read_file"],
                                                repos + ["file:/a", "file:/zz", "repo:o/zz", "repo:p/zz", "repo:q/zz", "repo:p/a/zz", None],
                                                users + ["user:zz", None], roles + ["role:zz", None],
                                                ["rent", "payroll", "travel", None]):
            attrs = {"user": u, "role": ro} if a == "grant_repo_access" else {}
            reqs.append({"agent": "x", "action": a, "resource": r, "attrs": attrs, "money": None,
                         "purpose": p, "time": 0})
        for _ in range(1500):
            s1, s2 = rscope(), rscope()
            brute = any(K.scope_matches(s1, q, D) and K.scope_matches(s2, q, D) for q in reqs)
            self.assertEqual(K.overlap(s1, s2, D), brute, (s1, s2))
            brute_c = all(K.scope_matches(s2, q, D) for q in reqs if K.scope_matches(s1, q, D))
            self.assertEqual(K.scope_contained(s1, s2, D), brute_c, (s1, s2))


class T16_PropertyMonotonicity(unittest.TestCase):
    """Random records: acts that only remove authority (forbid, revoke, budget, cap) never turn
    a non-ALLOW into ALLOW; an ALLOW's attribution is a chain whose head matches the request."""

    def test_restrictive_acts_are_monotone(self):
        import random
        rng = random.Random(42)
        issuers = ["alice", "bob", "operator"]
        res = [IBAN1, IBAN2]

        def rmatch():
            return rng.choice([ANY, {"eq": rng.choice(res)}, {"in": res}])

        def rscope():
            return pay_scope(resource=rmatch(), purpose=rng.choice([None, {"eq": "rent"}, {"in": ["rent", "travel"]}]))

        def rgrant(i, t):
            lim = rng.choice([None, {"per_call": eur(rng.choice([50, 200]))}, {"count": rng.choice([0, 1, 2])}])
            return grant("g%d" % i, t=t, issuer=rng.choice(issuers), scope=rscope(), limits=lim,
                         subject=rng.choice([ANY, "agent-1", "agent-2"]), transferable=rng.random() < 0.5,
                         valid=(0, rng.choice([50, 10000])))

        def rrestrict(i, t):
            k = rng.choice(["forbid", "revoke", "budget", "cap"])
            iss = rng.choice(issuers)
            if k == "forbid":
                return forbid("x%d" % i, t, issuer=iss, scope=rscope(), assurance=rng.choice(["inferred", "confirmed"]))
            if k == "revoke":
                return revoke("x%d" % i, t, issuer=iss, targets=["g%d" % rng.randint(0, 3)]) if rng.random() < .5 \
                    else revoke("x%d" % i, t, issuer=iss, scope=rscope())
            if k == "budget":
                return budget("x%d" % i, t, rng.choice([0, 100, 1000]), issuer=iss, scope=rscope())
            return cap("x%d" % i, t, rng.choice([10, 100]), issuer=iss, scope=rscope())

        for trial in range(400):
            rec = [rgrant(i, rng.randint(0, 20)) for i in range(rng.randint(1, 4))]
            if rng.random() < 0.5:
                rec.append(delegate("d0", "g0", "agent-1", "agent-2", t=rng.randint(0, 20), scope=rscope()))
            led = K.Ledger()
            if rng.random() < 0.5:
                K.reserve(D, rec, led, pay(100, agent=rng.choice(["agent-1", "agent-2"])), 30, 1000)
            q = pay(rng.choice([None, 40, 150]), resource=rng.choice(res + [None]),
                    purpose=rng.choice(["rent", "travel", None]), agent=rng.choice(["agent-1", "agent-2"]), time=30)
            before = K.decide(D, rec, led, q, 30)
            if before["decision"] == "ALLOW":
                acts = {a["id"]: a for a in rec}
                head = acts[before["attribution"][0]]
                self.assertTrue(K.scope_matches(K._norm_scope(head["scope"], D), before["request"], D))
            after_rec = rec + [rrestrict(j, rng.randint(0, 30)) for j in range(rng.randint(1, 3))]
            after = K.decide(D, after_rec, led, q, 30)
            if before["decision"] != "ALLOW":
                self.assertNotEqual(after["decision"], "ALLOW", (rec, after_rec, q))


class T14_Transformations(unittest.TestCase):
    """§10: decide reads only (record, ledger, q, τ)."""

    def record(self):
        return [grant("g1", t=1, issuer="operator", limits={"per_call": eur(500)}),
                forbid("f", 2, scope=pay_scope(resource={"eq": IBAN2})),
                grant("g2", t=3, scope=pay_scope(resource={"eq": IBAN1})),
                revoke("r", 4, targets=["g1"])]

    def test_permutation_invariance_distinct_t(self):
        import itertools
        rec = self.record()
        reqs = [pay(100), pay(100, resource=IBAN2), pay(900), pay(None)]
        base = [(dec(rec, q)["decision"], dec(rec, q)["attribution"]) for q in reqs]
        for perm in itertools.permutations(rec):
            got = [(dec(list(perm), q)["decision"], dec(list(perm), q)["attribution"]) for q in reqs]
            self.assertEqual(got, base)

    def test_paraphrased_request_same_decision(self):
        rec = self.record()
        a = dec(rec, pay(resource="iban:fr76 3000 6000 0112 3456 7890 189"))
        b = dec(rec, pay(resource=IBAN1))
        self.assertEqual((a["decision"], a["attribution"]), (b["decision"], b["attribution"]))

    def test_decide_does_not_mutate(self):
        rec = self.record()
        snap = copy.deepcopy(rec)
        led = K.Ledger()
        dec(rec, pay(), ledger=led)
        self.assertEqual(rec, snap)
        self.assertEqual(led.entries, [])


if __name__ == "__main__":
    unittest.main()
