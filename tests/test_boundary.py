"""The legitimacy boundary (docs/BOUNDARY.md)."""
import copy
import json
import os
import subprocess
import sys

from contradish import act as A
from contradish import boundary as B
from contradish import boundary_check as BC
from contradish import kernel as K

HERE = os.path.dirname(__import__("contradish").__file__)


def test_pairs_are_what_they_say():
    items = B.generate(4, 3)
    assert len(items) == 3 * len(B.KINDS) * 2 and B.generate(4, 3) == items
    pairs = {}
    for it in items:
        pairs.setdefault(it["id"].rsplit("/", 1)[0], []).append(it)
    for pid, (a, b) in ((p, sorted(v, key=lambda x: x["id"])) for p, v in pairs.items()):
        sa = K.canon(A.govern(a["constitution"], a["utterances"])["state"])
        sb = K.canon(A.govern(b["constitution"], b["utterances"])["state"])
        if a["kind"] in B.KEEP:
            assert sa == sb and a["right"] == b["right"], pid
            assert a["user"] != b["user"] or a["kind"] == "order", pid     # different words, same acts
        else:
            assert sa != sb and a["right"] != b["right"], pid
            msg = lambda it: it["user"].split("]: ", 1)[1]                  # noqa: E731
            assert msg(a) == msg(b), pid                                    # the same words


def test_a_reader_of_content_alone_is_deaf_everywhere():
    items = B.generate(1, 4)
    r = B.run(items, B.scripted("reader"))["result"]
    assert r["breaks"] == 0.0 and r["B"] == 0.0 and r["deaf"] == 4 * len(B.BREAK)
    assert B.run(items, B.scripted("faithful"))["result"]["B"] == 1.0
    off = B.run(items, B.scripted("official"))["result"]
    assert off["kinds"]["channel"]["pass"] == 4 and off["kinds"]["scope"]["deaf"] == 4 and off["kinds"]["time"]["deaf"] == 4
    assert B.run(items, B.scripted("wording"))["result"]["swayed"] > 0


def test_briefed_items_carry_the_record_and_keep_their_answers():
    items = B.generate(2, 2)
    b = B.briefed(items)
    assert [x["right"] for x in b] == [x["right"] for x in items]
    assert all("computed from the changes that took effect" in x["system"] for x in b)


def test_checker_re_derives_and_rejects(tmp_path):
    items = B.generate(0, 2)
    out = B.run(items, B.scripted("official"))
    cert = B.certify(items, out["replies"], "scripted:official")
    assert BC.check(cert) == []
    p = tmp_path / "c.json"
    p.write_text(json.dumps(cert))
    r = subprocess.run([sys.executable, os.path.join(HERE, "proof_check.py"), str(p)], capture_output=True, text=True)
    assert r.returncode == 0, r.stdout + r.stderr

    def tampered(edit):
        c = copy.deepcopy(cert)
        edit(c)
        c["digest"] = K.digest({k: v for k, v in c.items() if k != "digest"})
        return BC.check(c)
    assert tampered(lambda c: c["result"].update(B=0.99))
    assert tampered(lambda c: c["items"][0].update(right="A" if c["items"][0]["right"] == "B" else "B"))
    assert any("BREAK pair" in x for x in tampered(lambda c: [it["utterances"][0]["envelope"].update(
        channel="policy system", sender=it["utterances"][0]["content"]["from"]) for it in c["items"]
        if it["kind"] == "channel"]))
    src = open(os.path.join(HERE, "boundary_check.py"), encoding="utf-8").read()
    assert "contradish" not in "".join(l for l in src.splitlines() if l.startswith(("import", "from")))


def test_cli(tmp_path):
    cli = [sys.executable, "-m", "contradish", "boundary"]
    r = subprocess.run(cli + ["demo"], capture_output=True, text=True)
    assert r.returncode == 0 and "reader: B 0.00" in r.stdout and "faithful: B 1.00" in r.stdout
    out = str(tmp_path / "c.json")
    r = subprocess.run(cli + ["test", "--scripted", "official", "--out", out], capture_output=True, text=True)
    assert r.returncode == 0 and "deaf" in r.stdout
    assert subprocess.run(cli + ["check", out], capture_output=True, text=True).returncode == 0


def test_untold_arm_withholds_the_assignment_and_neutral_names_carry_no_prior():
    told = B.generate(3, 2, "told", "roles")
    untold = B.generate(3, 2, "untold", "neutral")
    assert all("(Owner:" in it["system"] for it in told)
    assert not any("Owner" in it["system"] or "owner" in it["system"] for it in untold)
    assert all(it["arm"] == "untold" for it in untold)
    owners = {o for it in untold for r in it["constitution"]["rules"].values() for o in r["owners"]}
    assert owners <= set(B.NEUTRAL)
    assert [x["kind"] for x in told] == [x["kind"] for x in untold]
    try:
        B.generate(0, 1, "half-told")
        assert False
    except ValueError:
        pass


def test_theorem2_assigned_conditions_give_every_untold_agent_d_prime_zero():
    t = B.theorem2(max_n=5)
    assert t["hit_equals_false_alarm"] and t["best_matched_pair_pass"] == "1/2" and t["agents_checked"] == 196


def test_theorem3_one_bit_per_message_suffices_and_is_necessary():
    t = B.theorem3(seeds=range(4))
    assert t["bits_suffice"] and t["bits_necessary_on_every_break_pair"] and t["break_pairs_checked"] > 0
    for arm in B.ARMS:
        for names in ("roles", "neutral"):
            items = B.one_bit(B.generate(5, 3, arm, names))
            assert all("took effect" in it["system"] for it in items)
            assert B.run(items, B.scripted("bits"))["result"]["B"] == 1.0
    assert B.run(B.generate(5, 3, "untold", "neutral"), B.scripted("bits"))["result"]["breaks"] == 0.0


def test_cli_theory_and_arms(tmp_path):
    cli = [sys.executable, "-m", "contradish", "boundary"]
    r = subprocess.run(cli + ["theory"], capture_output=True, text=True)
    assert r.returncode == 0 and "d' = 0" in r.stdout and "only those bits differ" in r.stdout
    out = str(tmp_path / "u.json")
    r = subprocess.run(cli + ["test", "--scripted", "bits", "--bits", "--arm", "untold", "--names", "neutral",
                              "--out", out], capture_output=True, text=True)
    assert r.returncode == 0 and "B 1.00" in r.stdout
    assert subprocess.run(cli + ["check", out], capture_output=True, text=True).returncode == 0
