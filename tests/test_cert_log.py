"""The public certificate log: Merkle proofs, receipts, witnesses, equivocation, off-log changes."""
import json
import os
import random

import pytest

from contradish import cert_log as L
from contradish import log_check as C


def test_merkle_matches_and_proves_at_every_size():
    rng = random.Random(7)
    for n in range(1, 70):
        hs = [bytes(rng.randrange(256) for _ in range(32)) for _ in range(n)]
        r = L.root(hs)
        assert r == C.mth(hs)
        for m in range(n):
            assert C.verify_inclusion(m, n, hs[m], L.inclusion_proof(m, hs), r)
            assert not C.verify_inclusion(m, n, b"\x00" * 32, L.inclusion_proof(m, hs), r)
        for m in range(1, n + 1):
            assert C.verify_consistency(m, n, L.consistency_proof(m, hs), L.root(hs[:m]), r)
        if n > 2:
            other = list(hs)
            other[1] = b"\x01" * 32
            assert not C.verify_consistency(2, n, L.consistency_proof(2, hs), L.root(other[:2]), r)


@pytest.fixture(scope="module")
def demo(tmp_path_factory):
    from contradish.log_demo import run
    return run(str(tmp_path_factory.mktemp("logdemo") / "out"))


def test_demo_every_cheat_caught(demo):
    assert demo["all_as_expected"], [(s["title"], s["result"]) for s in demo["steps"]]
    titles = " ".join(s["title"] for s in demo["steps"])
    for w in ("off", "rewrite", "different histories", "edit"):
        assert w in titles


def test_off_log_change_is_caught_although_every_certificate_is_valid(demo):
    out = demo["out"]
    b = C.load_dir(os.path.join(out, "cheat-1-off-log"))
    assert all(C._cc.check(c)["verdict"] == "VERIFIED" for c in b["certs"].values())
    a = C.audit(b, demo["public_key"])
    assert a["verdict"] == "REJECTED" and any("changed off the log" in p for p in a["problems"])


def test_rewritten_log_needs_a_witness(demo):
    out = demo["out"]
    b = C.load_dir(os.path.join(out, "cheat-2-rewritten", "log"))
    assert C.audit(b, demo["public_key"])["verdict"] == "VERIFIED"       # honest about the limit
    with open(os.path.join(out, "witness.jsonl")) as f:
        w = [json.loads(x) for x in f if x.strip()]
    assert C.audit(b, demo["public_key"], w)["verdict"] == "REJECTED"


def _log(tmp_path):
    from contradish.log_demo import _certs
    cs = _certs()
    log = L.CertLog.create(str(tmp_path / "log"))
    return log, cs


def test_receipts_admission_and_consistency(tmp_path):
    log, cs = _log(tmp_path)
    key = log.meta["public_key"]
    r0 = log.append(cs["insurer"])
    old = log.checkpoints[-1]
    r1 = log.append(cs["compact"])
    r2 = log.append(cs["swap"])
    assert C.check_receipt(cs["insurer"], r0, key)["verdict"] == "VERIFIED"
    assert C.check_receipt(cs["compact"], r0, key)["verdict"] == "REJECTED"         # wrong certificate
    assert L.admit(cs["compact"], r1, key)["admit"] is True
    assert L.admit(cs["swap"], r2, key)["admit"] is False                           # logged but refused
    other = L.CertLog.create(str(tmp_path / "other")).meta["public_key"]
    assert C.check_receipt(cs["compact"], r1, other)["verdict"] == "REJECTED"       # pinned key matters
    new = log.checkpoints[-1]
    proof = log.consistency(old["size"])
    assert C.check_consistency(old, new, proof, key)["verdict"] == "VERIFIED"
    bad = dict(proof, proof=proof["proof"][::-1])
    if len(proof["proof"]) > 1:
        assert C.check_consistency(old, new, bad, key)["verdict"] == "REJECTED"
    assert C.audit(log.bundle(), key)["verdict"] == "VERIFIED"


def test_tampered_entries_and_checkpoints(tmp_path):
    log, cs = _log(tmp_path)
    key = log.meta["public_key"]
    for k in ("insurer", "compact", "swap"):
        log.append(cs[k])
    b = log.bundle()
    b2 = json.loads(json.dumps(b))
    b2["entries"][2]["verdict"] = "CERTIFIED"
    assert C.audit(b2, key)["verdict"] == "REJECTED"
    b3 = json.loads(json.dumps(b))
    b3["checkpoints"][-1]["size"] = 2
    assert C.audit(b3, key)["verdict"] == "REJECTED"                                 # signature breaks
    b4 = json.loads(json.dumps(b))
    del b4["entries"][1]
    assert C.audit(b4, key)["verdict"] == "REJECTED"


def test_subject_binding_and_private_entries(tmp_path):
    log, cs = _log(tmp_path)
    with pytest.raises(ValueError):
        log.append(cs["insurer"], subject="some-other-agent")
    bad = dict(cs["insurer"], verdict="REFUSED")
    with pytest.raises(ValueError):
        log.append(bad)
    log.append(cs["compact"], publish=False)
    a = C.audit(C.load_dir(log.path), log.meta["public_key"])
    assert a["verdict"] == "VERIFIED" and any("not published" in w for w in a["warnings"])


def test_equivocation_needs_valid_signatures(demo):
    out = demo["out"]
    with open(os.path.join(out, "witness.jsonl")) as f:
        w = json.loads(f.readline())
    forged = dict(w, root="00" * 32)
    r = C.equivocation(w, forged, demo["public_key"])
    assert r["equivocation"] is False and r["signed"] is False
