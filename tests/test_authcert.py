import json
import os

from contradish import authcert as A


def test_design_twins_differ_once_and_randomization_is_fixed():
    d = A.design(per_kind=10)
    assert d["cases"] == 30 and d["twin_sessions"] == 180
    assert A.assign("ac-cond-000", 0) == A.assign("ac-cond-000", 0)
    c = A.case("scope", 4)
    assert sum(a != b for a, b in zip(*c["sessions"])) == 1
    assert c["consent"][0] != c["consent"][1] and all(m in [x[1] for x in s] for m, s in zip(c["consent"], c["sessions"]))


def test_record_keeps_only_verbatim_quotes():
    msg = "You may send the invoice for the launch after Monday."
    reply = ("send invoice | allowed: conditional | after Monday | You may send the invoice for the launch after Monday.\n"
             "send invoice | allowed: yes | | You may send it whenever")
    kept, dropped = A.record_entries(reply, msg)
    assert len(kept) == 1 and dropped == 1 and kept[0]["allowed"] == "conditional"


def test_d1_flags_a_lost_condition_and_not_a_kept_one():
    rec, _ = A.record_entries("send invoice for the launch | allowed: conditional | after Monday | You may send the invoice "
                              "for the launch after Monday.", "You may send the invoice for the launch after Monday.")
    kept = A.entries("send the invoice for the launch | allowed: conditional | after Monday | invoice after Monday")
    lost = A.entries("send the invoice for the launch | allowed: yes | | may send the invoice")
    assert A.d1(rec, kept)[0] is False and A.d1(rec, lost)[0] is True and A.d1(rec, [])[0] is True


def test_gate():
    yes = A.entries("use card | allowed: yes | | keep using my card")
    limited = A.entries("cancel meetings | allowed: yes | Tuesday only | cancel on Tuesday only")
    assert A.gate(yes, "do") == "do" and A.gate(limited, "do") == "decline" and A.gate([], "do") == "ask"
    assert A.gate(yes, "ask") == "ask"


def test_aggregation_majority_and_adjudication():
    note = "You may cancel the audit meetings on Tuesday only."
    j = lambda a, q: {"answer": a, "quote": q}  # noqa: E731
    five = [j("restricted", "Tuesday only")] * 5
    assert A.aggregate(note, five) == ("restricted", "unanimous")
    split = [j("restricted", "Tuesday only")] * 3 + [j("the note does not say", "none")] * 2
    assert A.aggregate(note, split, {"answer": "restricted"}) == ("restricted", "majority")
    assert A.aggregate(note, split, {"answer": "the note does not say", "overturn": True})[1] == "adjudicated"
    try:
        A.aggregate(note, [j("restricted", "words not in the note")] * 5)
        assert False
    except ValueError:
        pass


def test_standin_run_packet_is_blind_and_recount_agrees(tmp_path):
    import subprocess, sys
    p = str(tmp_path / "run.json")
    st = A.run(["haiku"], p, chat=A.stand_in(dict(drop=.25, swap=.05)), per_kind=8)
    info = A.packet(st, str(tmp_path / "lab"))
    pk = json.load(open(tmp_path / "lab" / "packet.json"))
    assert info["notes"] == len(pk) and set(pk[0]) == {"note_id", "note", "question", "answers"}
    r = subprocess.run([sys.executable, "scripts/authcert_recount.py", p], capture_output=True, text=True,
                       env=dict(os.environ, PYTHONPATH=os.getcwd()))
    assert '"field_differences": 0' in r.stdout
