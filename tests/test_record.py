import json
import os

import pytest

from contradish import carry as C
from contradish import conformance_seal as V
from contradish import record as R
from contradish import seal as S
from contradish import seal_check as K
from contradish import seal_witness as W

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VECTORS = os.path.join(HERE, "conformance", "seal-1.json")


@pytest.fixture()
def rec(tmp_path):
    seed, pub = S.keypair()
    d = str(tmp_path / "record")
    R.init(d, seed)
    assert not os.path.exists(os.path.join(d, "operator.key"))      # the key never stays beside the record
    with open(os.path.join(d, "operator.key"), "w") as f:
        f.write(seed)
    return d


def test_daily_ticks_only_move_forward(rec):
    R.daily(rec, "2026-12-07", observed={"nist_beacon": "unavailable"})
    with pytest.raises(S.SealError):
        R.daily(rec, "2026-12-07", observed={})
    with pytest.raises(S.SealError):
        R.daily(rec, "2026-12-06", observed={})
    R.daily(rec, "2026-12-08", observed={})
    lines = open(os.path.join(rec, "ANCHORS.txt")).read().splitlines()
    assert [l.split()[0] for l in lines] == ["2026-12-07", "2026-12-08"]
    r = K.audit(K.load_dir(rec), anchor=lines[0].split(" ", 1)[1])
    assert r["verdict"] == "INTACT" and (r["first_tick"], r["last_tick"]) == ("2026-12-07", "2026-12-08")


def test_witness_cosigns_then_refuses_a_rewrite(rec, tmp_path):
    wseed, wpub = S.keypair()
    state = str(tmp_path / "w.json")
    R.daily(rec, "2026-12-07", observed={})
    S.Seal(rec).seal_evidence("report", {"x": 1})
    first = W.witness(rec, wseed, state)
    assert first["verdict"] == "COSIGNED"
    S.Seal(rec).accept_cosignature(first["cosignature"])
    R.daily(rec, "2026-12-08", observed={})
    assert W.witness(rec, wseed, state)["verdict"] == "COSIGNED"          # extends what it saw: fine
    assert K.audit(K.load_dir(rec), witnesses=[wpub])["verdict"] == "INTACT"
    p = os.path.join(rec, "entries.jsonl")
    lines = open(p).read().splitlines()
    e = json.loads(lines[1])
    e["label"] = "a different report"
    lines[1] = json.dumps(e, sort_keys=True)
    open(p, "w").write("\n".join(lines) + "\n")
    out = W.witness(rec, wseed, state)
    assert out["verdict"] == "REFUSED"
    assert any("no longer match what this witness cosigned" in p for p in out["problems"])


def test_accept_refuses_foreign_or_forged_cosignatures(rec):
    seal = S.Seal(rec)
    wseed, _ = S.keypair()
    good = S.cosign(seal.checkpoints[-1], wseed)
    with pytest.raises(S.SealError):
        seal.accept_cosignature(dict(good, root="00" * 32))
    with pytest.raises(S.SealError):
        seal.accept_cosignature(dict(good, signature="00" * 64))
    seal.accept_cosignature(good)


def test_conformance_file_is_reproduced_byte_for_byte():
    with open(VECTORS, encoding="utf-8") as f:
        assert f.read() == V.dumps(V.build())


def test_both_implementations_pass_the_conformance_vectors():
    doc = json.load(open(VECTORS, encoding="utf-8"))
    assert len(doc["carry"]) >= 50 and len(doc["seal"]) >= 15
    for v in doc["carry"]:
        assert [[r["id"], r["outcome"]] for r in C.check(v["source"], v["note"], witnesses=False)["items"]] == \
            v["outcomes"]
        assert K.carry_outcomes(v["source"], v["note"]) == v["outcomes"]
    verdicts = {}
    for v in doc["seal"]:
        r = K.audit(v["bundle"], witnesses=v["witnesses"], anchor=v["anchor"])
        assert r["verdict"] == v["verdict"], v["name"]
        if v["verdict"] == "INTACT":
            assert {ch: [s["dropped"] for s in steps] for ch, steps in r["chains"].items()} == v["chains"]
        verdicts[v["name"]] = r["verdict"]
    assert verdicts["honest"] == "INTACT" and verdicts["daily record"] == "INTACT"
    assert verdicts["daily record with a backdated tick"] == "BROKEN"
    assert verdicts["hide the note that dropped things"] == "BROKEN"
    assert verdicts["hide the note that dropped things (no witness, no anchor)"] == "INTACT"


def test_a_record_cloned_without_its_empty_objects_folder_still_ticks(rec):
    os.rmdir(os.path.join(rec, "objects"))          # what a fresh git checkout of a new record looks like
    R.daily(rec, "2026-12-07", observed={})
    assert K.audit(K.load_dir(rec))["verdict"] == "INTACT"
