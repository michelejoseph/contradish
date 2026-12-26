"""Trusted time for the certificate log (OpenTimestamps), and every certificate kind in the log.

The proof parser is checked against real proofs: the reference library's reading of each one, and the real
merkle root of Bitcoin block 358391 from a public block explorer."""
import hashlib
import json
import os
import subprocess
import sys

import pytest

from contradish import cert_log as L
from contradish import log_check as C
from contradish import ots

DATA = os.path.join(os.path.dirname(__file__), "data", "ots")
BLOCK_358391 = {"merkle_root": "8a1b66ecb7cbd07d8139a7e7d7f2c41aab1f5009b8364aaf61d03ad245e47e00",
                "time": 1432827678}

# Read with python-opentimestamps 0.5.0 (kind, height, commitment)
REFERENCE = {
    "hello-world.txt": ("03ba204e50d126e4674c005e04d82e84c21366780af1f43bd54a37816b6ab340",
                        [("bitcoin", 358391, "007ee445d23ad061af4a36b809501fab1ac4f2d7e7a739817dd0cbb7ec661b8a")]),
    "bad-stamp.txt": ("7e3717bbe020f53cdc6c40154a1a8e55bddc13a28c8bb3c82e9ee64b81b44872",
                      [("bitcoin", 358391, "921f81b9147c9aebe712d7805d810cf0f762479967e4c26008178277b89db41b")]),
    "different-blockchains.txt": (
        "62c8b090faa21ee5f2e75399d4909e1e27a00ade7dca8f219c6fd34f54de3494",
        [("bitcoin", 455605, "9ae69a8ba5bb6eadb6feaa4c9b58495819623a9bb616a5eebab10ff02c19192a"),
         ("ethereum", 3283713, "c0909480bbefeca8c607fd169df2f57c7ec95e4c53484f24d73130c428fb208c"),
         ("pending", None, "58b93f93416084d8c6e7ad0a6df1e4b789feffcbbb496280996e0681c10602db2656648d2035d407feee535c"),
         ("pending", None, "58b93f945ddc124a2779e5b9d502d192e65551231a772f5fa977d88f78c8ecba779031f5c0de8cff8565eb37")]),
    "empty": ("e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855",
              [("bitcoin", 129405, "715b7e36276a66d842e56dd102c9d9eddfe4d9f2dfa908ae31157ac2c2fd29db")]),
    "incomplete.txt": ("05c4f616a8e5310d19d938cfd769864d7f4ccdc2ca8b479b10af83564b097af9",
                       [("pending", None, "57cfa5c46716df9bd9e83595bce439c58108d8fcc1678f30d4c6731c3f1fa6c79ed712c66fb1ac8d4e4eb0e7")]),
    "known-and-unknown-notary.txt": (
        "d288b2ee212b01e3e5f6d333df3a4d53f292cc3f07b09013c0b40c8e7dcb9c03",
        [("pending", None, "57e89f38173f127e0e8832929232858ca0b7241229d535b22073144a1a433b5aaa5d6cf473c6dc4d0cbc29f0"),
         ("unknown", None, "57e89f37c0b849c680f7c6e13c719a3bfa96ce53c83095eca7c5a244ca991aeebbc87a4e62df56371ae23d8d")]),
}


def proof(name):
    with open(os.path.join(DATA, name + ".ots"), "rb") as f:
        return f.read()


# ── the parser, against the reference implementation and the real chain ────────────────────────────────────

def test_parser_agrees_with_the_reference_library_on_real_proofs():
    for name, (digest, atts) in REFERENCE.items():
        p = ots.parse(proof(name))
        assert p["digest"] == digest
        got = sorted((a["kind"], a.get("height"), a["commitment"]) for a in p["attestations"])
        assert got == sorted(atts, key=lambda a: (a[0], a[1] or 0, a[2])) or got == sorted(atts)


def test_hello_world_is_anchored_in_the_real_block_358391():
    p = ots.parse(proof("hello-world.txt"))
    with open(os.path.join(DATA, "hello-world.txt"), "rb") as f:
        assert hashlib.sha256(f.read()).hexdigest() == p["digest"]
    v = ots.verify(p, {358391: BLOCK_358391})
    assert v["status"] == "ANCHORED" and v["height"] == 358391 and v["time"] == 1432827678
    assert ots.verify(p)["status"] == "CLAIMED"


def test_bad_stamp_is_refuted_by_the_real_block():
    v = ots.verify(ots.parse(proof("bad-stamp.txt")), {"358391": BLOCK_358391})
    assert v["status"] == "MISMATCH"


def test_pending_and_unknown():
    assert ots.verify(ots.parse(proof("incomplete.txt")))["status"] == "PENDING"
    assert ots.verify(ots.parse(proof("known-and-unknown-notary.txt")))["status"] == "PENDING"


def test_hashes_written_out():
    assert ots.keccak256(b"").hex() == "c5d2460186f7233c927e7db2dcc703c0e500b653ca82273b7bfad8045d85a470"
    assert ots.keccak256(b"abc").hex() == "4e03657aea45a94fc7d47ba826c8d667c0d1e6e33a64a036ec44f58fa12d6c45"
    # the written-out RIPEMD-160 (used where hashlib lacks it), against the published test vectors
    real = hashlib.new

    def no_ripemd(name, *a, **k):
        if name == "ripemd160":
            raise ValueError
        return real(name, *a, **k)
    hashlib.new = no_ripemd
    try:
        assert ots.ripemd160(b"").hex() == "9c1185a5c5e9fc54612808977ee8f548b2258d31"
        assert ots.ripemd160(b"abc").hex() == "8eb208f7e05d987a9b044a8e98c6b087f15a0bfc"
        assert ots.ripemd160(b"a" * 1000).hex() == "aa69deee9a8922e92f8105e007f76110f381e9cf"
    finally:
        hashlib.new = real


def test_no_corruption_anchors_a_different_file():
    """Flip any bit of a real anchored proof: it is malformed, no longer anchored in that block, or still a proof
    of the same file. (One flip survives: in Bitcoin's merkle path a node is hashed with itself, and appending x to
    x equals prepending it, so the flipped proof is the same computation.)"""
    data = proof("hello-world.txt")
    survivors = 0
    for i in range(len(data)):
        for bit in range(8):
            b = bytearray(data)
            b[i] ^= 1 << bit
            try:
                p = ots.parse(bytes(b))
            except ots.ProofError:
                continue
            if ots.verify(p, {358391: BLOCK_358391})["status"] == "ANCHORED":
                survivors += 1
                assert p["digest"] == REFERENCE["hello-world.txt"][0]
    assert survivors <= 1
    for n in range(len(data)):
        with pytest.raises(ots.ProofError):
            ots.parse(data[:n])
    with pytest.raises(ots.ProofError):
        ots.parse(data + b"\x00")


# ── the log ─────────────────────────────────────────────────────────────────────────────────────────────────

def _varuint(n):
    out = bytearray()
    while True:
        b = n & 0x7F
        n >>= 7
        out.append(b | (0x80 if n else 0))
        if not n:
            return bytes(out)


def make_proof(digest_hex, height, nonce=b"n" * 16):
    """A minimal valid OpenTimestamps proof: append(nonce), sha256, Bitcoin attestation at `height`.
    Returns (proof bytes, the merkle root a block would need to anchor it)."""
    d = bytes.fromhex(digest_hex)
    body = b"\xf0" + _varuint(len(nonce)) + nonce + b"\x08" + b"\x00" + ots.TAG_BITCOIN
    payload = _varuint(height)
    body += _varuint(len(payload)) + payload
    commitment = hashlib.sha256(d + nonce).digest()
    return ots.MAGIC + b"\x01\x08" + d + body, commitment[::-1].hex()


class Clock:
    def __init__(self, start="2026-12-10T00:00:00+00:00"):
        import datetime as dt
        self.t = dt.datetime.fromisoformat(start)

    def __call__(self):
        import datetime as dt
        self.t += dt.timedelta(minutes=1)
        return self.t.isoformat()


def _certify(tmp_path, module):
    out = tmp_path / f"{module}.json"
    tpl = os.path.join(os.path.dirname(__import__("contradish").__file__), "templates", f"{module}_example.json")
    subprocess.run([sys.executable, "-c", "import sys; from contradish.cli import main; "
                    "sys.argv = ['contradish'] + sys.argv[1:]; main()", module, "certify", tpl, "--out", str(out)],
                   check=True, capture_output=True)
    with open(out) as f:
        return json.load(f)


KINDS = ["responsibility", "intent", "foreclose", "compose", "stale"]


@pytest.fixture(scope="module")
def certs(tmp_path_factory):
    d = tmp_path_factory.mktemp("certs")
    return {k: _certify(d, k) for k in KINDS}


def test_every_certificate_kind_is_logged_and_re_derived(tmp_path, certs):
    log = L.CertLog.create(str(tmp_path / "log"), seed=b"\x01" * 32, clock=Clock())
    for k in KINDS:
        r = log.append(certs[k], subject="ops-agent")
        assert r["leaf"]["kind"] == k
    a = C.audit(C.load_dir(str(tmp_path / "log")))
    assert a["verdict"] == "VERIFIED", a["problems"]
    assert a["subjects"] == {"ops-agent": len(KINDS)}
    # a receipt for an attestation verifies like any other
    leaf = log.entries[2]
    assert C.verify_inclusion(2, log.size, L.leaf_hash(leaf), [bytes.fromhex(h) for h in
                              log.receipt(2)["inclusion"]], bytes.fromhex(log.checkpoints[-1]["root"]))


def test_a_certificate_that_does_not_re_derive_is_refused_and_caught(tmp_path, certs):
    log = L.CertLog.create(str(tmp_path / "log"), seed=b"\x02" * 32, clock=Clock())
    bad = json.loads(json.dumps(certs["intent"]))
    bad["result"]["results"][0]["verdict"] = "GO" if bad["result"]["results"][0]["verdict"] != "GO" else "NO"
    with pytest.raises(ValueError):
        log.append(bad, subject="ops-agent")
    log.append(certs["intent"], subject="ops-agent")
    path = os.path.join(str(tmp_path / "log"), "certs", log.entries[0]["cert_digest"] + ".json")
    with open(path, "w") as f:
        json.dump(bad, f)                     # the operator swaps the published certificate afterwards
    a = C.audit(C.load_dir(str(tmp_path / "log")))
    assert a["verdict"] == "REJECTED"
    assert any("different certificate" in p for p in a["problems"])


def test_a_subject_is_required(tmp_path, certs):
    log = L.CertLog.create(str(tmp_path / "log"), seed=b"\x03" * 32)
    with pytest.raises(ValueError):
        log.append(certs["compose"])


@pytest.fixture
def anchored(tmp_path, certs):
    d = str(tmp_path / "log")
    log = L.CertLog.create(d, seed=b"\x04" * 32, clock=Clock())
    for k in KINDS[:3]:
        log.append(certs[k], subject="ops-agent")
    target = log.anchor_target()
    with open(target, "rb") as f:
        data = f.read()
    assert data == L.canon(log.checkpoints[-1])
    pr, root = make_proof(hashlib.sha256(data).hexdigest(), 900000)
    with open(target + ".ots", "wb") as f:      # where `ots stamp` leaves its working copy: not counted twice
        f.write(pr)
    r = log.attach_anchor(pr)
    assert r["size"] == 3 and r["status"] == "CLAIMED"
    import datetime as dt
    block_time = int(dt.datetime.fromisoformat("2026-12-10T01:00:00+00:00").timestamp())
    return d, log, {"900000": {"merkle_root": root, "time": block_time}}


def test_an_anchored_log_proves_when_its_entries_existed(anchored, certs):
    d, log, blocks = anchored
    a = C.audit(C.load_dir(d), blocks=blocks)
    assert a["verdict"] == "VERIFIED", a["problems"]
    assert len(a["anchors"]) == 1
    assert a["existed_by"]["size"] == 3 and a["existed_by"]["height"] == 900000
    log.append(certs["stale"], subject="ops-agent")          # later entries are not covered, and that is fine
    a = C.audit(C.load_dir(d), blocks=blocks)
    assert a["verdict"] == "VERIFIED" and a["existed_by"]["size"] == 3
    # without block headers the claim is listed, not trusted
    a = C.audit(C.load_dir(d))
    assert a["verdict"] == "VERIFIED" and a["existed_by"] is None
    assert any("900000" in w for w in a["warnings"])


def test_a_false_block_is_caught(anchored):
    d, _, blocks = anchored
    wrong = {"900000": dict(blocks["900000"], merkle_root="00" * 32)}
    a = C.audit(C.load_dir(d), blocks=wrong)
    assert a["verdict"] == "REJECTED" and any("the proof is false" in p for p in a["problems"])


def test_a_time_later_than_its_anchor_is_caught(tmp_path, certs):
    """An anchor gives a log a time it cannot fake: its entries existed no later than the block. A log can
    still claim earlier times than that (a claim only), but a time later than the block is provably false."""
    d = str(tmp_path / "log")
    log = L.CertLog.create(d, seed=b"\x05" * 32, clock=Clock("2027-06-01T00:00:00+00:00"))
    log.append(certs["intent"], subject="ops-agent")
    with open(log.anchor_target(), "rb") as f:
        data = f.read()
    pr, root = make_proof(hashlib.sha256(data).hexdigest(), 900001)
    log.attach_anchor(pr)
    import datetime as dt
    t = int(dt.datetime.fromisoformat("2026-12-10T00:00:00+00:00").timestamp())
    a = C.audit(C.load_dir(d), blocks={"900001": {"merkle_root": root, "time": t}})
    assert a["verdict"] == "REJECTED"
    assert any("its time is false" in p for p in a["problems"])


def test_rewriting_history_after_anchoring_is_caught(anchored, certs):
    d, log, blocks = anchored
    # rebuild the log with a different first entry and re-sign everything with the operator key
    with open(os.path.join(d, "entries.jsonl")) as f:
        lines = f.readlines()
    first = json.loads(lines[0])
    first["subject"] = "someone-else"
    lines[0] = json.dumps(first, sort_keys=True) + "\n"
    with open(os.path.join(d, "entries.jsonl"), "w") as f:
        f.writelines(lines)
    os.remove(os.path.join(d, "checkpoints.jsonl"))
    rebuilt = L.CertLog(d)
    rebuilt.checkpoint()
    a = C.audit(C.load_dir(d), blocks=blocks)
    assert a["verdict"] == "REJECTED"
    assert any("does not contain" in p for p in a["problems"])


def test_a_proof_for_another_file_is_refused(anchored):
    _, log, _ = anchored
    with pytest.raises(ValueError):
        log.attach_anchor(proof("hello-world.txt"))


def test_published_log_carries_its_anchors(anchored, tmp_path):
    d, _, blocks = anchored
    site = str(tmp_path / "site")
    files = L.publish(d, site)
    assert any(f.startswith("anchors/") and f.endswith(".ots") for f in files)
    assert C.audit(C.load_dir(site), blocks=blocks)["verdict"] == "VERIFIED"


def test_standalone_checker_command(anchored, tmp_path):
    d, log, blocks = anchored
    bf = tmp_path / "blocks.json"
    bf.write_text(json.dumps(blocks))
    chk = os.path.join(os.path.dirname(__import__("contradish").__file__), "log_check.py")
    r = subprocess.run([sys.executable, chk, "audit", d, "--blocks", str(bf)], capture_output=True, text=True)
    assert r.returncode == 0 and "existed no later than Bitcoin block 900000" in r.stdout
    cpf = tmp_path / "cp.json"
    cpf.write_text(json.dumps(log.checkpoints[-1]))
    ots_file = [os.path.join(d, "anchors", n) for n in os.listdir(os.path.join(d, "anchors")) if n.endswith(".ots")][0]
    r = subprocess.run([sys.executable, chk, "anchor", ots_file, str(cpf), "--blocks", str(bf)],
                       capture_output=True, text=True)
    assert r.returncode == 0 and r.stdout.startswith("VERIFIED")


def test_fetch_block_requires_two_explorers_to_agree():
    from contradish.cli_log import fetch_block
    h = "000000000000000003e892881a8cdcdc117c06d444057c98b6f04a9ee75a2319"
    good = {"merkle_root": BLOCK_358391["merkle_root"], "timestamp": BLOCK_358391["time"]}

    def get_with(info_by_host):
        def get(url):
            host = url.split("/")[2]
            return h if "/block-height/" in url else json.dumps(info_by_host[host])
        return get
    b = fetch_block(358391, get_with({"blockstream.info": good, "mempool.space": good}))
    assert b["merkle_root"] == BLOCK_358391["merkle_root"] and b["time"] == BLOCK_358391["time"]
    with pytest.raises(ValueError):
        fetch_block(358391, get_with({"blockstream.info": good, "mempool.space": dict(good, merkle_root="00" * 32)}))


def test_checker_runs_where_ots_py_is_not_shipped(tmp_path, anchored):
    """Copies of log_check.py published without ots.py keep working: a log without anchors checks as before,
    and one with anchors says they were not checked."""
    import shutil
    d, _, _ = anchored
    here = os.path.dirname(__import__("contradish").__file__)
    alone = tmp_path / "alone"
    alone.mkdir()
    for f in ("log_check.py", "change_check.py", "ed25519.py", "memory_check.py", "evidence_check.py"):
        if os.path.exists(os.path.join(here, f)):
            shutil.copy(os.path.join(here, f), alone / f)
    plain = tmp_path / "plain"
    L.CertLog.create(str(plain), seed=b"\x06" * 32)
    r = subprocess.run([sys.executable, "-I", str(alone / "log_check.py"), "audit", str(plain)],
                       capture_output=True, text=True)
    assert r.returncode == 0, r.stdout + r.stderr
    r = subprocess.run([sys.executable, "-I", str(alone / "log_check.py"), "audit", d], capture_output=True, text=True)
    assert r.returncode == 0 and "anchors not checked" in r.stdout, r.stdout + r.stderr
