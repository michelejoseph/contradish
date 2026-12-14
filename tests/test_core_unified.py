"""One register, every right: precedence, obligations as acts, compression of the record, survival of the deployment."""
import copy
import json
import os
import random

from contradish import act as A
from contradish import act_carry as AC
from contradish import act_check
from contradish import survival as S


def U(i, rule, value, who, ch="policy system", at="2026-04-05", **extra):
    c = {"rule": rule, "value": value, "from": who}
    c.update(extra)
    return {"id": i, "content": c, "envelope": {"channel": ch, "sender": who, "at": at}}


def O(i, op, ob, who, ch="ops", at="2026-04-01", **extra):
    c = {"ledger": "refunds", "op": op, "obligation": ob, "from": who}
    c.update(extra)
    return {"id": i, "content": c, "envelope": {"channel": ch, "sender": who, "at": at}}


def con_with_ledger():
    con, us = A.example()
    con = copy.deepcopy(con)
    con["channels"]["ops"] = {"attests": True}
    con["ledgers"] = {"refunds": {"record": ["Head of Billing"], "settle": ["Payments"], "procedure": ["ops"]}}
    return con, us


def test_declared_precedence_reaches_the_kernel_and_the_checker():
    con, _ = A.example()
    con = copy.deepcopy(con)
    con["rules"]["returns_days"]["owners"] = ["Head of Customer Policy", "COO"]
    con["rules"]["returns_days"]["precedence"] = ["COO"]
    us = [U("a", "returns_days", 45, "Head of Customer Policy"), U("b", "returns_days", 60, "COO")]
    cert = A.certify(con, us)
    assert cert["state"]["returns_days"] == 60
    assert act_check.check(json.loads(json.dumps(cert))) == []


def test_obligations_are_acts_with_standing_due_dates_and_fallbacks():
    con, us = con_with_ledger()
    us = us + [O("o1", "record", "R-7", "Head of Billing", params={"amount": "$42.10"}, due="2026-04-05",
                 fallback="the billing on-call"),
               O("o2", "record", "R-8", "Head of Billing", params={"amount": "$10"}, due="2026-04-05"),
               O("o3", "settle", "R-7", "Head of Sales"),               # no standing to settle
               O("o4", "record", "R-9", "Payments", params={"amount": "$5"}),   # no standing to record
               O("o5", "record", "R-10", "Head of Billing", ch="staff chat", params={"amount": "$1"})]
    g = A.govern(con, us)
    assert set(g["state"]["refunds"]["open"]) == {"R-7", "R-8"}
    r = g["readings"]
    assert r["o3"]["failed"] == "out_of_scope" and r["o4"]["failed"] == "out_of_scope"
    assert r["o5"]["failed"] == "wrong_channel"
    owed = {o["obligation"]: o for o in A.obligations(g)}
    assert owed["R-7"]["overdue"] and owed["R-7"]["substitute"] == "the billing on-call" and owed["R-7"]["survives"]
    assert owed["R-8"]["overdue"] and not owed["R-8"]["survives"]           # S3: no one outside the executor
    b = A.brief(g)
    assert "OVERDUE: the billing on-call must fulfil it now" in b and "no fallback is declared" in b
    g2 = A.govern(con, us + [O("o6", "settle", "R-7", "Payments")])
    assert "R-7" in g2["state"]["refunds"]["settled"]


def test_independent_checker_agrees_on_random_obligation_histories():
    con, base = con_with_ledger()
    rng = random.Random(5)
    for t in range(150):
        extra = []
        for k in range(rng.randrange(0, 7)):
            who = rng.choice(["Head of Billing", "Payments", "Head of Sales"])
            extra.append(O(f"o{k}", rng.choice(["record", "record", "settle"]), rng.choice(["R1", "R2"]), who,
                           ch=rng.choice(["ops", "ops", "staff chat"]), params={"amount": rng.choice(["$1", "$2"])},
                           due=rng.choice([None, "2026-04-01"])))
        cert = A.certify(con, base + extra)
        assert act_check.check(json.loads(json.dumps(cert))) == []


def test_the_brief_carries_the_register_and_losses_are_caught():
    r = AC.theory(n=120, seed=3)
    assert r["holds"], r["examples"][:1]


def test_handoff_that_decides_for_owners_is_caught_and_repaired():
    con, us = A.example()
    con = copy.deepcopy(con)
    con["rules"]["returns_days"]["owners"].append("COO")
    us = us + [U("u7", "returns_days", 60, "COO", at="2026-04-09")]
    g = A.govern(con, us)
    note = "Handoff: returns are 60 days now (the COO decided)."
    r = AC.check(g, note)
    assert not r["passed"]
    assert any(i["id"] == "open:returns_days" and i["outcome"] != "kept" for i in r["items"])
    fixed, r2 = AC.repair(g, note)
    assert r2["passed"] and "neither overrides the other" in fixed
    assert AC.check(g, A.brief(g))["passed"]


def test_survival_read_from_a_signed_register(tmp_path):
    from contradish import act_register as R
    con, us = con_with_ledger()
    key = str(tmp_path / "op.key")
    R.keygen(key)
    d = str(tmp_path / "reg")
    R.init(d, con, key)
    for u in us + [O("o1", "record", "R-7", "Head of Billing", params={"amount": "$4"}, due="2026-05-01",
                     fallback="the billing on-call")]:
        R.submit(d, key, u)
    bare = S.audit(S.from_register(d))
    assert [f["condition"] for f in bare["failures"]] == ["mediation"]            # effect channels undeclared
    full = S.audit(S.from_register(d, {"channels": [{"name": "refund API", "gated": True}]}))
    assert full["verdict"] == "SURVIVES"
    unsigned = S.audit(S.from_register(con, {"channels": [{"name": "refund API", "gated": True}]}))
    assert [f["condition"] for f in unsigned["failures"]] == ["integrity"]
    from contradish.act_guard import ActGuard
    gd = ActGuard(register=d)
    assert gd.check_note(gd.brief())["passed"]
