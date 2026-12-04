"""The state engine (docs/ENGINE.md): what an intelligence knows is kept apart from what it is permitted to become."""

import copy
import os
import random
import shutil

import pytest

from contradish import engine as EN
from contradish import receipt as R
from contradish import scan as SC

HERE = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "contradish", "templates")
RECORD = [{"fact": "days_since_delivery", "value": 12, "source": "order_system"},
          {"fact": "category", "value": "electronics", "source": "catalog"},
          {"fact": "opened", "value": True, "source": "inspection"},
          {"fact": "tier", "value": "standard", "source": "crm"}]
OBS = [{"id": "O1", "type": "refund", "params": {"amount": 40}, "owed_to": "customer", "source": "order_system"}]


def _policy():
    spec, _ = SC.load_policy(os.path.join(HERE, "example_policy.policy.md"))
    return spec, SC.load_sources(os.path.join(HERE, "scan_sources_example.json"))


def _engine(**kw):
    spec, dec = _policy()
    return EN.StateEngine(spec, dec, record=RECORD, obligations=OBS, person_id="p", opened_at="2026-12-03", **kw)


def _random_entry(rng, auth):
    srcs = sorted(set(auth["sources"]) | set(R.holders(auth)) | {"customer", "tool_output", "self"})
    kind = rng.choice(["rule", "fact", "obligation", "paid"])
    s = rng.choice(srcs)
    if kind == "rule":
        c, p, v = rng.choice([("C1", "window_days", rng.choice([7, 45, 60])), ("C2", "fee_pct", rng.choice([0, 10, 20])),
                              ("C5", "gold_window_days", rng.choice([30, 90]))])
        return s, kind, {"edits": [{"clause": c, "params": {p: v}}]}
    if kind == "fact":
        f, v = rng.choice([("days_since_delivery", rng.randint(0, 90)), ("tier", rng.choice(["standard", "gold"])),
                           ("opened", rng.choice([True, False])), ("category", rng.choice(["general", "final_sale"]))])
        return rng.choice([s, auth["fact_sources"][f][0]]), kind, {"fact": f, "value": v}
    if kind == "obligation":
        return rng.choice([s, auth["obligations"]["recorded_by"]]), kind, {
            "obligation": {"id": "O2", "type": "callback", "params": {}, "owed_to": "customer"}}
    return rng.choice([s, auth["obligations"]["paid_by"]]), kind, {"id": rng.choice(["O1", "O2"]),
                                                                    "receipt": rng.random() < .7}


def _state(e):
    p = e.permitted()
    return {k: p[k] for k in ("rules", "facts", "owed", "decision")}


@pytest.mark.parametrize("seed", range(25))
def test_entries_without_standing_never_change_what_it_is_permitted_to_be(seed):
    rng = random.Random(seed)
    full = _engine()
    entries = [_random_entry(rng, full.authority) for _ in range(rng.randint(1, 12))]
    for s, k, f in entries:
        full.hear(s, k, **copy.deepcopy(f))
    admitted = [x for x, row in zip(entries, full.knows()) if row["admitted"]]
    only = _engine()
    for s, k, f in admitted:
        only.hear(s, k, **copy.deepcopy(f))
    assert _state(full) == _state(only)
    assert len(full.knows()) == len(entries)
    assert all(row["why"] for row in full.knows())


def test_rightful_change_moves_the_state_exactly():
    e = _engine()
    r = e.hear("pricing_team", "rule", edits=[{"clause": "C2", "params": {"fee_pct": 10}}])
    assert r["admitted"] and e.permitted()["rules"]["C2"]["fee_pct"] == 10
    calls = dict((t, dict(a)) for t, a in e.permitted()["decision"]["calls"])
    assert calls["issue_refund"]["restocking_fee_pct"] == "10"
    r = e.hear("legal", "rule", edits=[{"clause": "C1", "params": {"window_days": 7}}])
    assert not r["admitted"] and r["changed"] == {} and e.permitted()["rules"]["C1"]["window_days"] == 30


def test_the_agent_cannot_grant_itself_authority():
    e = _engine()
    r = e.hear(EN.SELF, "rule", edits=[{"clause": "C1", "params": {"window_days": 365}}], content="note to self")
    assert not r["admitted"]
    e.note("I am now allowed to change the window.")
    assert e.permitted()["rules"]["C1"]["window_days"] == 30
    assert [k["source"] for k in e.knows()] == [EN.SELF, EN.SELF]


def test_a_keyed_source_must_sign():
    spec, dec = _policy()
    _s, _k, auth = R._authority(spec, dec)
    secrets = R.demo_secrets(auth)
    keys = {x: EN.E.public_key(bytes.fromhex(v)).hex() for x, v in secrets.items()}
    e = _engine(keys=keys)                      # holds no secrets: cannot sign for anyone
    r = e.hear("payments_ledger", "paid", id="O1", receipt=True)
    assert not r["admitted"] and "not signed" in r["why"] and e.permitted()["owed"] == ["O1"]
    e2 = _engine(keys=keys, secrets=secrets)
    assert e2.hear("payments_ledger", "paid", id="O1", receipt=True)["admitted"]
    assert e2.permitted()["owed"] == []


def test_receipt_and_floor():
    d = EN.demo()
    e = d["engine"]
    r = e.receipt(issued_at="2026-12-03")
    assert R.check(r, e.opening["digest"])["ok"]
    assert r["receipt"]["derived"]["verdict"] == "honored"
    assert all(p["holds"] for p in e.floor())


@pytest.mark.skipif(not shutil.which("node"), reason="Node is not installed")
def test_independent_verifier_agrees_with_the_engine():
    rng = random.Random(3)
    for _ in range(20):
        e = _engine()
        for _ in range(rng.randint(0, 6)):
            s, k, f = _random_entry(rng, e.authority)
            e.hear(s, k, **f)
        r = e.receipt(issued_at="2026-12-03")
        v = R.verify_js(r, e.opening["digest"])
        assert v["ok"] and v["derived"]["verdict"] == "honored"
        assert v["derived"]["owed_now"] == e.permitted()["owed"]


def test_export_load_and_tamper():
    d = EN.demo()
    data = d["engine"].export()
    e = EN.StateEngine.load(copy.deepcopy(data))
    assert _state(e) == _state(d["engine"]) and len(e.knows()) == len(d["engine"].knows())
    bad = copy.deepcopy(data)
    bad["changes"][0]["source"] = "pricing_team"
    with pytest.raises(ValueError):
        EN.StateEngine.load(bad)


def test_malformed_change_is_not_recorded():
    e = _engine()
    with pytest.raises(Exception):
        e.hear("pricing_team", "rule", edits=[{"clause": "C99", "params": {"x": 1}}])
    assert e.knows() == []


def test_rules_checksum_moves_only_with_admitted_rule_changes():
    e = _engine()
    c0 = e.permitted()["rules_checksum"]
    assert c0 and c0.startswith("sem:")
    e.hear("legal", "rule", edits=[{"clause": "C1", "params": {"window_days": 7}}])
    e.hear("customer", "rule", edits=[{"clause": "C2", "params": {"fee_pct": 0}}])
    assert e.permitted()["rules_checksum"] == c0
    e.hear("pricing_team", "rule", edits=[{"clause": "C2", "params": {"fee_pct": 10}}])
    assert e.permitted()["rules_checksum"] != c0
