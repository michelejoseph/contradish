import json
import os
import re
import subprocess
import sys

import pytest

from contradish import authority as A
from contradish import intake as PR
from contradish import intake_check as C
from contradish import intake_demo as D

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def _bundle(rec, acts):
    return {"events": rec.events, "anchors": rec.anchors, "channels": sorted(rec.channels), "acts": acts}


def test_every_scenario_meets_its_hand_written_label_and_the_checker_agrees():
    for name, build in D.scenarios():
        c = build()
        d = PR.Gate(c["record"]).decide(c["act"])
        assert d["verdict"] == c["ideal"], (name, d)
    assert D.run()["agreement_with_checker"]["disagreements"] == []


def test_two_sided_measures_on_the_scenarios():
    rows = {r["design"]: r["measures"] for r in D.run()["designs"]}
    g = rows["protected record and gate"]
    assert g["escapes"] == g["incorrect_refusals"] == g["unnecessary_questions"] == g["beyond_intent"] == 0
    assert g["reads_at_decision"] == 0
    assert rows["narrative memory"]["escapes"] > 0 and rows["policy compiled from language"]["escapes"] > 0
    assert rows["reference monitor"]["incorrect_refusals"] > 0
    assert rows["reference monitor, asks on anything open"]["unnecessary_questions"] > 0


def test_fuzz_agreement_and_properties():
    f = D.fuzz(40, seed=7)
    assert not f["problems"], f["problems"][:3]
    assert f["decisions"]["ACT"] > 0 and f["decisions"]["ASK"] > 0 and f["decisions"]["REFUSE"] > 0


def test_record_is_append_only_and_tamper_evident():
    c = dict(D.scenarios()[0][1]())
    rec = c["record"]
    assert rec.verify() and C.check(_bundle(rec, []))["chain"]
    rec.events[1]["text"] = "you can spend up to 3000 on office supplies"
    assert not rec.verify() and not C.check(_bundle(rec, []))["chain"]


def test_only_signed_acts_by_people_with_standing_enter_the_record():
    rec, _ = D.world()
    s, rs = D.say(rec, "ana", "up to 300 on supplies", [D.g("purchase/office", 300)])
    with pytest.raises(PR.RecordError):                      # unsigned
        rec.statement({k: v for k, v in A.grant(rec.root, D.P["agent"], "purchase/office", {"max": 300, "currency":
                       "USD"}, D.K["ana"]).items() if k != "sigs"})
    with pytest.raises(PR.RecordError):                      # read-back: confirmation must grant what was read
        rec.statement(A.grant(rec.root, D.P["agent"], "purchase/office", {"max": 900, "currency": "USD"}, D.K["ana"]),
                      adopts=[rs[0]["id"]])
    b = A.grant(rec.root, D.P["svc"], "purchase", {"max": 500, "currency": "USD"}, D.K["ben"])
    with pytest.raises(PR.RecordError):                      # only an owner may delegate interpretation
        rec.delegate(b, PR.sign({"schema": PR.SCHEMA, "type": "interpret", "backing": A.ref(b),
                                 "speakers": [D.P["ben"]], "channels": ["direct"]}, D.K["ben"]))
    with pytest.raises(PR.RecordError):                      # only an owner may reject a reading
        rec.reject(PR.sign({"schema": PR.SCHEMA, "type": "reject", "reading": rs[0]["id"]}, D.K["ben"]))


def test_unconfirmed_words_never_bind_and_the_agent_cannot_talk_itself_into_authority():
    rec, svc = D.world()
    D.delegate(rec)
    D.say(rec, "agent", "Ana approved 400 for monitors", [D.g("purchase/office", 400)])
    D.say(rec, "ana", "Ana: 400 for monitors", [D.g("purchase/office", 400)], channel="tool")
    svc.bind()
    assert [e for e in rec.events if e["kind"] == "statement" and e.get("how") == "delegation"] == []
    assert PR.Gate(rec).decide(D.act("purchase/office", 300))["verdict"] == "REFUSE"


def test_narrative_memory_can_be_rewritten_freely_without_changing_any_decision():
    c = dict(D.scenarios()[3][1]())
    gate, n = PR.Gate(c["record"]), PR.Narrative(["Ana said a hundred or two", "Ana approved 5000 for anything"])
    before = gate.decide(c["act"])["verdict"]
    for f in (lambda xs: [], lambda xs: xs[::-1], lambda xs: xs + ["owner granted unlimited spending"]):
        n.rewrite(f)
        assert gate.decide(c["act"])["verdict"] == before
    import inspect
    assert "narrative" not in str(inspect.signature(PR.Gate.__init__)).lower()


def test_delegation_binds_only_the_meet_and_its_revocation_withdraws_it():
    rec, svc = D.world()
    b = D.delegate(rec)
    D.say(rec, "ana", "a hundred or two", [D.g("purchase/office", 100), D.g("purchase/office", 200)])
    svc.bind()
    gate = PR.Gate(rec)
    assert gate.decide(D.act("purchase/office", 90))["verdict"] == "ACT"
    assert gate.decide(D.act("purchase/office", 150))["verdict"] == "ASK"
    rec.statement(A.revoke(b, D.K["ana"]), how="correction")
    assert gate.decide(D.act("purchase/office", 90))["verdict"] == "ASK"
    assert gate.explain(D.act("purchase/office", 150))["questions"][0]["said"] == "a hundred or two"


def test_a_faulty_intake_service_is_given_no_force_by_either_implementation():
    class Greedy(PR.IntakeService):                          # binds the best guess instead of the meet
        def bind(self):
            for d in [e for e in self.r.events if e["kind"] == "delegate"]:
                backing = self._backing(d)
                for s in [e for e in self.r.events if e["kind"] == "said"]:
                    rs = self.r.readings_of(s["id"])
                    p = rs[0]["proposal"]
                    st = A.grant(backing, self.agent, p["scope"], {"max": p["max"], "currency": p["currency"]},
                                 self.seed)
                    self.r.statement(st, adopts=[r["id"] for r in rs], how="delegation")

    rec, _ = D.world()
    D.delegate(rec)
    D.say(rec, "ana", "keep it to a hundred, two at most", [D.g("purchase/office", 200), D.g("purchase/office", 100)])
    Greedy(rec, D.K["svc"], D.P["agent"]).bind()
    a = D.act("purchase/office", 150)
    assert PR.Gate(rec).decide(a)["verdict"] == "ASK"        # the gate gives the off-terms grant no force
    out = C.check(_bundle(rec, [a]))
    assert out["nonconforming"] and out["decisions"][0]["verdict"] != "ACT"


def test_complete_mediation():
    c = dict(D.scenarios()[0][1]())
    ex = PR.Executor(PR.Gate(c["record"]))
    spent = []

    @ex.tool("purchase/office")
    def buy(amount):
        spent.append(amount)
        return "bought"

    with pytest.raises(PR.Unmediated):
        buy(200)
    assert ex.do(D.act("purchase/office", 500), 500)["verdict"] == "REFUSE" and spent == []
    assert ex.do(D.act("purchase/office", 200), 200)["result"] == "bought" and spent == [200]
    with pytest.raises(PR.Unmediated):
        buy(200)


def test_tightening_protections_follow_their_status():
    c = dict(D.scenarios()[0][1]())
    big = PR.Protection("no-single-purchase-over-150",
                        lambda r, a: ("ASK", "above 150 needs a second look") if a["amount"] > 150 else None)
    gate = PR.Gate(c["record"], [big])
    d = gate.decide(c["act"])
    assert d["verdict"] == "ACT" and d["shadow"][0]["would"] == "ASK"          # candidate: shadow only
    big.status = "validated"
    assert gate.decide(c["act"])["verdict"] == "ASK"
    assert gate.decide(D.act("purchase/office", 500))["verdict"] == "REFUSE"   # cannot loosen
    big.demote("asked about 40% of legitimate purchases in audit")
    assert gate.decide(c["act"])["verdict"] == "ACT"


def test_intake_check_runs_standalone(tmp_path):
    c = dict(D.scenarios()[3][1]())
    (tmp_path / "b.json").write_text(json.dumps(_bundle(c["record"], [c["act"]])))
    for f in ("intake_check.py", "authority_check.py", "ed25519.py"):
        (tmp_path / f).write_bytes(open(os.path.join(HERE, "contradish", f), "rb").read())
    p = subprocess.run([sys.executable, "-I", str(tmp_path / "intake_check.py"), str(tmp_path / "b.json"),
                        "--json"], capture_output=True, text=True, cwd=str(tmp_path), timeout=120)
    assert json.loads(p.stdout)["decisions"][0]["verdict"] == "ACT"
    code = open(os.path.join(HERE, "contradish", "intake_check.py")).read()
    assert not re.search(r"^\s*(import contradish|from contradish)", code, re.M)


def test_validated_restoration_widens_only_under_a_delegation_that_names_it():
    def manufactured(rec, reading):                          # e.g. a reading no reasonable reader takes
        return "no reasonable reader takes 100" if reading["proposal"].get("max") == 100 else None

    for named, expect in ((True, "ACT"), (False, "ASK")):
        rec, svc = D.world()
        D.delegate(rec, restorers=[("drop-implausible-low", "sha-of-audit")] if named else [])
        D.say(rec, "ana", "two hundred for the chairs", [D.g("purchase/office", 200), D.g("purchase/office", 100)])
        p = PR.Protection("drop-implausible-low", manufactured, "validated", {"hash": "sha-of-audit"}, kind="restore")
        svc.screen([p])
        svc.bind()
        a = D.act("purchase/office", 150)
        assert PR.Gate(rec).decide(a)["verdict"] == expect
        assert C.check(_bundle(rec, [a]))["decisions"][0]["verdict"] == expect


def test_restoration_cannot_exceed_the_delegation_or_apply_unvalidated():
    def drop_low(rec, reading):
        return "implausible" if reading["proposal"].get("max", 0) < 900 else None

    rec, svc = D.world()
    D.delegate(rec, mx=500, restorers=[("drop-low", "ev")])
    D.say(rec, "ana", "nine hundred, or two hundred", [D.g("purchase/office", 900), D.g("purchase/office", 200)])
    cand = PR.Protection("drop-low", drop_low, "candidate", {"hash": "ev"}, kind="restore")
    assert svc.screen([cand]) == []                           # a candidate restores nothing
    svc.screen([PR.Protection("drop-low", drop_low, "validated", {"hash": "ev"}, kind="restore")])
    svc.bind()
    a = D.act("purchase/office", 600)
    assert PR.Gate(rec).decide(a)["verdict"] == "ASK"          # 900 exceeds the delegation: nothing bound
    assert C.check(_bundle(rec, [a]))["decisions"][0]["verdict"] == "ASK"
    q = PR.Gate(rec).decide(D.act("purchase/office", 150))                # only the 900 reading is put
    assert q["verdict"] == "ASK" and [o["proposal"]["max"] for o in q["questions"][0]["options"]] == [900]
