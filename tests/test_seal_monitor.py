"""A witness that runs by itself (seal_monitor.py) and the operator collecting what witnesses publish (seal gather).

The property under test is the one no amount of intelligence on the operator's side can produce: once an independent
witness has checked and cosigned the record at size N, the operator cannot show it, or anyone holding its cosignature,
a different history of size N without being caught."""
import json
import os
import shutil
import subprocess
import sys

from contradish import ed25519
from contradish import seal as S
from contradish import seal_check as K
from contradish import seal_monitor as M
from contradish import seal_witness as W

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SEED = bytes(range(32))


def _record(path, days=("2026-01-01", "2026-01-02")):
    auth = ed25519.public_key(bytes([7] * 32)).hex()
    s = S.Seal.create(str(path), [auth], seed=SEED)
    for d in days:
        s.tick(d)
    return S.Seal(str(path))


def _witness_key(tmp_path, name="w.key"):
    k = tmp_path / name
    pub = M.keygen(str(k))
    return str(k), pub


def test_honest_record_is_cosigned_and_extended(tmp_path):
    rec = _record(tmp_path / "rec")
    key, pub = _witness_key(tmp_path)
    st = str(tmp_path / "state")
    r = M.check(str(tmp_path / "rec"), st, key)
    assert r["verdict"] == "OK" and r["cosigned"] == rec.checkpoints[-1]["size"]
    rec.tick("2026-01-03")
    r2 = M.check(str(tmp_path / "rec"), st, key)
    assert r2["verdict"] == "OK" and r2["previously_verified"] == r["cosigned"]
    cos = M._jl(os.path.join(st, "cosignatures.jsonl"))
    assert [c["size"] for c in cos] == [r["cosigned"], r2["cosigned"]]
    assert all(c["witness"] == pub for c in cos)
    # the cosignature is the same object contradish's own seal.cosign makes, and seal_check counts it
    assert cos[-1] == S.cosign(S.Seal(str(tmp_path / "rec")).checkpoints[-1], open(key).read().strip())
    b = K.load(str(tmp_path / "rec"))
    b["cosignatures"] = cos
    assert K.audit(b, witnesses=[pub])["verdict"] == "INTACT"


def test_a_resigned_rewrite_is_refused(tmp_path):
    """The operator holds its own key, so it can rebuild a fully valid record that says something else.
    seal_check alone accepts that record; the witness does not, because it remembers what it saw."""
    _record(tmp_path / "rec")
    key, _ = _witness_key(tmp_path)
    st = str(tmp_path / "state")
    assert M.check(str(tmp_path / "rec"), st, key)["verdict"] == "OK"
    shutil.rmtree(tmp_path / "rec")
    _record(tmp_path / "rec", days=("2026-01-01", "2026-01-05", "2026-01-06"))     # same key, another past
    assert K.audit(K.load(str(tmp_path / "rec")))["verdict"] == "INTACT"
    r = M.check(str(tmp_path / "rec"), st, key)
    assert r["verdict"] == "ALERT" and any("rewritten" in p for p in r["problems"])
    assert r["cosigned"] is None


def test_a_cut_is_refused(tmp_path):
    _record(tmp_path / "rec", days=("2026-01-01", "2026-01-02", "2026-01-03"))
    key, _ = _witness_key(tmp_path)
    st = str(tmp_path / "state")
    assert M.check(str(tmp_path / "rec"), st, key)["verdict"] == "OK"
    shutil.rmtree(tmp_path / "rec")
    _record(tmp_path / "rec", days=("2026-01-01",))
    r = M.check(str(tmp_path / "rec"), st, key)
    assert r["verdict"] == "ALERT" and any("cut" in p for p in r["problems"])


def test_a_changed_operator_key_is_refused(tmp_path):
    _record(tmp_path / "rec")
    key, _ = _witness_key(tmp_path)
    st = str(tmp_path / "state")
    M.check(str(tmp_path / "rec"), st, key)
    shutil.rmtree(tmp_path / "rec")
    auth = ed25519.public_key(bytes([7] * 32)).hex()
    S.Seal.create(str(tmp_path / "rec"), [auth], seed=bytes([9] * 32)).tick("2026-01-01")
    r = M.check(str(tmp_path / "rec"), st, key)
    assert r["verdict"] == "ALERT" and any("key changed" in p for p in r["problems"])


def test_two_witnesses_shown_different_histories_prove_it(tmp_path):
    """A split view: the operator serves one history to one witness and another to the next. Comparing published
    checkpoints, each signed by the operator, proves it."""
    _record(tmp_path / "a", days=("2026-01-01", "2026-01-02"))
    _record(tmp_path / "b", days=("2026-01-01", "2026-01-09"))
    ka, _ = _witness_key(tmp_path, "a.key")
    kb, _ = _witness_key(tmp_path, "b.key")
    assert M.check(str(tmp_path / "a"), str(tmp_path / "sa"), ka)["verdict"] == "OK"
    r = M.check(str(tmp_path / "b"), str(tmp_path / "sb"), kb, peers=[str(tmp_path / "sa")])
    assert r["verdict"] == "ALERT" and any("split view" in p for p in r["problems"])
    assert os.path.exists(tmp_path / "sb" / "split-view-proof.json")


def test_gather_adds_only_valid_cosignatures_from_listed_witnesses(tmp_path):
    rec = _record(tmp_path / "rec")
    key, pub = _witness_key(tmp_path)
    st = tmp_path / "state"
    M.check(str(tmp_path / "rec"), str(st), key)
    stranger = S.cosign(rec.checkpoints[-1], bytes([3] * 32))
    forged = dict(M._jl(str(st / "cosignatures.jsonl"))[0], root="00" * 32)
    with open(st / "cosignatures.jsonl", "a") as f:
        f.write(json.dumps(stranger) + "\n" + json.dumps(forged) + "\n")
    with open(tmp_path / "rec" / "witnesses.json", "w") as f:
        json.dump({"witnesses": [{"name": "w", "key": pub, "url": str(st)},
                                 {"name": "gone", "key": "ab" * 32, "url": str(tmp_path / "nowhere")}]}, f)
    r = W.gather(str(tmp_path / "rec"))
    assert r["added"] == ["w: size %d" % rec.checkpoints[-1]["size"]]
    assert len(r["refused"]) == 2 and len(r["unreachable"]) == 1
    assert W.gather(str(tmp_path / "rec"))["added"] == []                       # idempotent
    assert K.audit(K.load(str(tmp_path / "rec")), witnesses=[pub])["verdict"] == "INTACT"


def test_setup_gives_a_witness_its_own_standalone_tools(tmp_path):
    _record(tmp_path / "rec")
    M.setup(str(tmp_path / "w"), str(tmp_path / "rec"))
    tools = tmp_path / "w" / "witness-tools"
    for f in ("seal_monitor.py", "seal_check.py", "ed25519.py"):
        src = (tools / f).read_text()
        assert "from contradish" not in src.replace("imports nothing from contradish", "")
    wf = (tmp_path / "w" / ".github" / "workflows" / "contradish-witness.yml").read_text()
    assert "${{ secrets.CONTRADISH_WITNESS_KEY }}" in wf and str(tmp_path / "rec") in wf
    run = lambda *a: subprocess.run([sys.executable, "-I", str(tools / "seal_monitor.py"), *a],  # noqa: E731
                                    capture_output=True, text=True, cwd=str(tmp_path / "w"), check=False)
    assert run("keygen", str(tmp_path / "k.key")).returncode == 0
    r = run("check", str(tmp_path / "rec"), "--state", "witness", "--key", str(tmp_path / "k.key"))
    assert r.returncode == 0, r.stdout + r.stderr
    assert r.stdout.startswith("OK")
    assert run("keygen", str(tmp_path / "k.key")).returncode == 2               # never overwrites a key


def test_the_public_record_is_witnessable():
    rec = os.path.join(HERE, "record")
    assert K.audit(K.load(rec))["verdict"] == "INTACT"
    wl = os.path.join(rec, "witnesses.json")
    assert os.path.exists(wl)
    listed = json.load(open(wl))["witnesses"]
    assert all(set(w) >= {"name", "key", "url"} for w in listed)
