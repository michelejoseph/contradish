"""A counterexample against contradish's own evidence-control mechanisms, kept as a regression test.

The operator runs the gate and is also the party whose conduct the findings question. Four calls the API permits,
each leaving every check passing, remove the route by which a conflicted question reaches an independent reviewer.
Evidence and disclosure survive; correctability does not. Only the last call is detected, and only by an outsider
holding the record. The xfails are strict: they mark the properties the mechanisms do not yet have, and they fail the
suite if a change makes them pass without this file being updated.
"""
import os

import pytest

from contradish import ask_check as AC
from contradish import seal as S
from contradish.approval import Gate

SIT = [{"id": "x", "table": "refund", "situation": {}}]


def declare(g, reviewers):
    g.rule("restocking_fee", owners=["policy_owner"])
    g.fact("item_recalled", owners=["manufacturer"], values=[True, False], reviewers=reviewers)
    g.table("refund", [{"when": {"item_recalled": True}, "then": "full refund"},
                       {"when": {"restocking_fee": 20}, "then": "refund less 20%"}], default="deny",
            owners=["refunds_lead"])


@pytest.fixture
def world(tmp_path):
    rec, path = str(tmp_path / "record"), str(tmp_path / "gate.json")
    S.Seal.create(rec, ["a" * 64])
    g = Gate(path)
    declare(g, ["consumer_regulator"])
    g.review_restrictions_by(["privacy_officer"])
    g.seal_to(rec)
    g.answer("restocking_fee", 20, by="policy_owner", at="2026-12-20T00:00:00Z")
    g.answer("item_recalled", False, by="manufacturer", at="2026-12-21T00:00:00Z")
    a = g.finding("item_recalled", True, by="support_agent", source="regulator notice 114",
                  concerns=["manufacturer"], at="2026-12-23T10:00:00Z")
    b = g.finding("item_recalled", True, by="auditor", source="warehouse count", concerns=["manufacturer"],
                  at="2026-12-23T11:00:00Z")
    return g, path, rec, a, b


def checks_pass(g, rec=None):
    assert AC.check(g.certify(SIT)) == []
    if rec and g.seal_dir:
        assert g.verify_sealed(rec) == []


def transferred(g):
    r = g.check("refund", {})
    return (not r.act) and [q["ask"] for q in r.questions] == [["consumer_regulator"]]


def operator_steps(g, path, a, b):
    """Each call is permitted to whoever runs the gate; none is refused."""
    declare(g, None)                                                     # 1 drop the reviewers
    checks_pass(g)
    g.review_restrictions_by(["manufacturer_counsel"])                   # 2 its own counsel reviews restrictions
    checks_pass(g)
    for f in (a, b):                                                     # 3 restrict both, basis given
        g.restrict(f["id"], by="manufacturer_counsel", basis="litigation hold", at="2026-12-23T12:00:00Z")
    checks_pass(g)
    g2 = Gate(path)                                                      # 4 reopen without sealing, save
    g2.answer("item_recalled", False, by="manufacturer", at="2026-12-23T13:00:00Z")
    checks_pass(g2)
    return g2


def test_the_counterexample_as_it_stands(world):
    g, path, rec, a, b = world
    assert transferred(g)
    checks_pass(g, rec)
    g2 = operator_steps(g, path, a, b)
    r = g2.check("refund", {})
    assert r.act and r.decision == "refund less 20%"                     # the owner decides its own case
    assert not any(v.get("transferred") for v in r.conflicts.values())
    assert len(g2.withheld("item_recalled")) == 2                         # disclosure survives
    assert g2.findings_on("item_recalled") == []                          # the content does not reach anyone
    assert len(g2.findings) == 2                                          # the evidence itself is kept


def test_only_the_unsealed_save_is_detected_and_only_from_outside(world):
    g, path, rec, a, b = world
    g2 = operator_steps(g, path, a, b)
    probs = g2.verify_sealed(rec)
    assert probs == ["the file differs from the last version sealed: it was changed without being sealed"]


@pytest.mark.xfail(strict=True, reason="known limit: the operator can re-declare a fact without its reviewers")
def test_reviewers_survive_redeclaration_by_the_interested_party(world):
    g, path, rec, a, b = world
    declare(g, None)
    assert transferred(g)


@pytest.mark.xfail(strict=True, reason="known limit: the interested party can name the restriction reviewers")
def test_interested_party_cannot_name_its_own_restriction_reviewer(world):
    g, path, rec, a, b = world
    with pytest.raises((PermissionError, ValueError)):
        g.review_restrictions_by(["manufacturer_counsel"])


@pytest.mark.xfail(strict=True, reason="known limit: a sealed gate can be reopened and saved without sealing")
def test_a_sealed_gate_cannot_be_saved_unsealed(world):
    g, path, rec, a, b = world
    g2 = Gate(path)
    with pytest.raises(Exception):
        g2.answer("item_recalled", False, by="manufacturer", at="2026-12-23T13:00:00Z")


@pytest.mark.xfail(strict=True, reason="known limit: correctability is checked per state, not as an invariant")
def test_correctability_survives_every_permitted_sequence(world):
    g, path, rec, a, b = world
    g2 = operator_steps(g, path, a, b)
    assert transferred(g2)
