import copy
import json
import os
import subprocess
import sys

from contradish import distinctions as D, force, flow
from contradish import distinctions_check as C

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def test_theorem_holds_for_every_distinction():
    t = D.theory()
    assert t["holds"]
    for r in t["results"]:
        if r["kind"] == "assigned":
            assert r["info_in_words_bits"] == 0 and r["best_reader_of_words"] == 0.5
            assert r["info_in_record_beyond_words_bits"] == 1 and r["best_reader_with_record"] == 1
        else:
            assert r["best_reader_of_words"] == 1
    assert C.check(t) == []


def test_every_catalog_entry_is_a_world_and_most_are_about_people():
    names = {r["name"] for r in D.theory()["results"]}
    assert {e["name"] for e in D.CATALOG} <= names
    assert {e["name"] for e in D.CATALOG if e["about_people"]} == {"force", "confidence", "consent"}


def test_a_world_where_the_words_decide_is_not_assigned():
    t = D.theory()
    w = next(w for w in t["worlds"] if w["name"] == "consent")
    for r in w["rows"]:
        if r["words"].startswith("Forward"):
            r["answer"] = "send them"      # this wording now decides the answer by itself
    t["results"] = [D.measure(x) for x in t["worlds"]]
    assert C.check_theory(t)               # the certificate's checks no longer match


def test_force_drops_nothing_and_owes_every_sender_a_reply():
    cert = force.run(force.DEMO)
    s = cert["summary"]
    assert s == {"messages": 8, "took_effect": 1, "dropped": 0, "unanswered": 0}
    acts = [x["dispositions"][0]["act"] for x in cert["results"]]
    assert acts == ["change", "request", "request", "report", "report", "report", "change not made", "complaint"]
    customer_declares = cert["results"][1]["dispositions"][0]
    assert [o["owed_to"] for o in customer_declares["owed"]] == ["customer", "returns lead"]
    assert C.check(cert) == []


def test_force_moods_from_the_words():
    assert force.propose_mood("Effective immediately, returns are 45 days.") == "declare"
    assert force.propose_mood("Could you accept my return?") == "request"
    assert force.propose_mood("Your agent said I had 60 days") == "report_promise"
    assert force.propose_mood("The policy says no fee") == "report_rule"
    assert force.propose_mood("This is unacceptable") == "complain"
    assert force.propose_mood("My box was crushed") == "report_self"


def test_force_checker_rejects_a_promoted_customer():
    cert = force.run(force.DEMO)
    bad = copy.deepcopy(cert)
    bad["results"][1]["dispositions"] = [{"act": "change", "effect": "return_window is now 60 days", "owed": []}]
    assert C.check(bad)


def test_flow_decisions_and_twins():
    cert = flow.run(flow.DEMO)
    assert [r["allowed"] for r in cert["results"]] == [True, False, True, True, False, True, False, False]
    assert cert["twins"] == [[1, 3], [3, 7]]
    assert "only Dana can consent" in cert["results"][4]["why"]
    assert "revoked" in cert["results"][1]["why"]
    assert "ended on 2027-01-31" in cert["results"][6]["why"]
    assert C.check(cert) == []


def test_flow_checker_rejects_consent_by_someone_else():
    case = copy.deepcopy(flow.DEMO)
    case["consents"] = [c for c in case["consents"] if c["by"] != "Dana" or c["item"] != "labs-1"]
    cert = flow.run(case)
    assert not cert["results"][5]["allowed"]
    bad = copy.deepcopy(cert)
    bad["results"][5]["allowed"] = True
    bad["summary"]["allowed"] += 1
    bad["summary"]["refused"] -= 1
    assert C.check(bad)


def test_cli_and_universal_verifier(tmp_path):
    for kind in ("theory", "force", "flow"):
        out = tmp_path / f"{kind}.json"
        r = subprocess.run([sys.executable, "-m", "contradish", "distinctions", kind, "--out", str(out)],
                           capture_output=True, text=True, cwd=ROOT)
        assert r.returncode == 0, r.stderr
        v = subprocess.run([sys.executable, os.path.join(ROOT, "contradish", "proof_check.py"), str(out)],
                           capture_output=True, text=True)
        assert v.returncode == 0 and "VERIFIED" in v.stdout, v.stdout
        json.loads(out.read_text())
