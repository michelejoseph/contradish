import json
import os
import random
import subprocess
import sys

import pytest

from contradish import carry as C
from contradish import carry_test as T
from contradish import seal as S
from contradish import seal_check as K
from contradish import seal_demo as D

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


@pytest.fixture(scope="module")
def demo():
    return D.run()


def test_honest_seal_is_intact_and_records_the_chain(demo):
    name, _, expect, r, _ = demo["rows"][0]
    assert name == "honest" and r["verdict"] == "INTACT", r["problems"]
    steps = r["chains"]["handoff"]
    assert [s["passed"] for s in steps] == [False, True]
    assert set(steps[0]["dropped"]) == {"obligation:u6", "open:dose", "standing:allergy:u3", "hedged:warfarin"}


def test_every_attack_is_caught_or_has_no_effect(demo):
    for name, _, expect, r, bare in demo["rows"][1:]:
        if expect == "caught":
            assert r["verdict"] == "BROKEN", name
        else:
            assert r["verdict"] == "INTACT", name
            assert not all(s["passed"] for s in r["chains"]["forged"])
            assert "unestablished:allergy:u8" in r["chains"]["forged"][0]["dropped"]


def test_falsified_outcomes_and_standing_are_caught_without_any_witness(demo):
    rows = {name: bare for name, _, _, _, bare in demo["rows"][1:]}
    assert any("do not re-derive" in p for p in rows["mark the first note as carrying everything"]["problems"])
    assert any("not signed by its authority" in p for p in rows["give the cousin standing"]["problems"])
    # an operator who deletes a step and re-signs is caught only by a witness: that is what witnesses are for
    assert rows["hide the note that dropped things"]["verdict"] == "INTACT"


def test_two_carry_implementations_agree():
    rng = random.Random(7)
    for seed in (0, 1):
        cases, models = T.cases(12, seed), T.demo_models(12, seed)
        for c in cases:
            lines = [C._line(it, {u["id"]: u for u in c["units"]}) for it in C.items(c)]
            notes = [m(T.messages(c, b)) for m in models.values() for b in (30, 120)]
            notes += [" ".join(l for l in lines if rng.random() < 0.5) for _ in range(4)]
            notes += [C.repair(c, notes[2])[0], ""]
            for note in notes:
                a = [[r["id"], r["outcome"]] for r in C.check(c, note, witnesses=False)["items"]]
                assert a == K.carry_outcomes(c, note), (c["id"], note)


def test_unverified_speaker_is_not_attributed_by_name():
    src = {"standing": {"allergy": ["Pharmacist Diaz"]},
           "units": [{"id": "u1", "source": C.UNVERIFIED_PREFIX + "Pharmacist Diaz", "subject": "allergy",
                      "value": "no known allergies"}]}
    for impl in (lambda n: C.check(src, n)["items"][0]["outcome"], lambda n: K.carry_outcomes(src, n)[0][1]):
        assert impl("No known allergies per Pharmacist Diaz.") == "standing_lost"
        assert impl("Unverified: no known allergies.") == "kept"


def test_seal_requires_standing_authority_and_order(tmp_path):
    a_seed, a_pub = S.keypair()
    seal = S.Seal.create(str(tmp_path / "s"), authorities=[a_pub])
    with pytest.raises(S.SealError):
        seal.seal_source([{"source": "x", "subject": "y", "value": "z"}])
    other, _ = S.keypair()
    with pytest.raises(S.SealError):
        seal.declare({}, {}, other)
    seal.declare({"y": ["x"]}, {}, a_seed)
    e = seal.seal_source([{"source": "x", "subject": "y", "value": "z"}])
    note, entry, proof = seal.seal_note(e, "z")
    assert entry["seq"] == 0 and entry["prev"] is None
    note, entry2, _ = seal.seal_note(e, "z again")
    assert entry2["seq"] == 1 and entry2["prev"] == seal.ref(entry)
    e2 = seal.seal_source([{"source": "x", "subject": "y", "value": "w"}])
    with pytest.raises(S.SealError):
        seal.seal_note(e2, "w")                       # a chain answers to one original source
    assert K.audit(K.load_dir(str(tmp_path / "s")))["verdict"] == "INTACT"


def test_sealed_guard(tmp_path):
    src = C.example()
    a_seed, a_pub = S.keypair()
    seal = S.Seal.create(str(tmp_path / "g"), authorities=[a_pub])
    seal.declare(src["standing"], {}, a_seed)
    safe = S.sealed_guard(lambda s: C.EXAMPLE_NOTE, seal, chain="handoff")
    res = safe(src["units"])
    assert res.passed and res.receipt["sealed"]["entry"]["kind"] == "receipt"
    assert K.audit(K.load_dir(str(tmp_path / "g")))["verdict"] == "INTACT"


def test_seal_check_runs_standalone_with_no_contradish_on_the_path(tmp_path):
    src = C.example()
    a_seed, a_pub = S.keypair()
    d = str(tmp_path / "x")
    seal = S.Seal.create(d, authorities=[a_pub])
    seal.declare(src["standing"], {}, a_seed)
    seal.seal_note(seal.seal_source(src["units"]), C.EXAMPLE_NOTE)
    for f in ("seal_check.py", "ed25519.py"):             # the whole verifier: two files
        with open(os.path.join(HERE, "contradish", f), "rb") as a, open(tmp_path / f, "wb") as b:
            b.write(a.read())
    p = subprocess.run([sys.executable, "-I", str(tmp_path / "seal_check.py"), d, "--json"],
                       capture_output=True, text=True, cwd=str(tmp_path), timeout=120)
    assert p.returncode == 0, p.stderr
    assert json.loads(p.stdout)["verdict"] == "INTACT"
    with open(os.path.join(HERE, "contradish", "seal_check.py"), encoding="utf-8") as f:
        code = f.read()
    assert "import contradish" not in code and "from contradish" not in code
