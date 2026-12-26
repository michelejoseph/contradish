"""Time proofs: contradish stamp writes and finishes OpenTimestamps proofs, time_check.py and contradish verify
check them. No network: calendars and the explorer are replaced by a fake. The real proof of hello-world.txt
(tests/data/ots, from the OpenTimestamps client) and the real merkle root of Bitcoin block 358391 anchor the
checks to Bitcoin itself."""

import hashlib
import json
import os
import shutil
import subprocess
import sys

import pytest

from contradish import ots
from contradish import stamp as S
from contradish import time_check as T
from contradish import verify_any as V

DATA = os.path.join(os.path.dirname(__file__), "data", "ots")
BLOCK_358391 = {"merkle_root": "8a1b66ecb7cbd07d8139a7e7d7f2c41aab1f5009b8364aaf61d03ad245e47e00",
                "time": 1432827678}                     # 2015-05-28 15:41 UTC


def hello(tmp_path, body=b"Hello World!\n", name="hello-world.txt"):
    f = tmp_path / name
    f.write_bytes(body)
    shutil.copy(os.path.join(DATA, "hello-world.txt.ots"), str(f) + ".ots")
    return str(f)


class FakeCalendars:
    """Calendars that hand back a pending attestation on submit, and a Bitcoin attestation once 'mined'."""

    def __init__(self, mined=False, height=900000):
        self.mined, self.height, self.seen, self.urls = mined, height, {}, []

    def __call__(self, url, data):
        self.urls.append(url)
        if url.endswith("/digest"):
            cal = url[:-len("/digest")]
            uri = cal.replace("a.pool.opentimestamps.org", "alice.btc.calendar.opentimestamps.org")
            self.seen[data.hex()] = uri
            return 200, b"\x00" + ots.TAG_PENDING + S._varbytes(S._varbytes(uri.encode()))
        if "/timestamp/" in url:
            if not self.mined:
                return 404, b""
            # one more hash, then a Bitcoin attestation at that message
            return 200, b"\x08" + b"\x00" + ots.TAG_BITCOIN + S._varbytes(S._varuint(self.height))
        return 404, b""


def test_reads_and_writes_real_proofs_byte_for_byte():
    for name in sorted(os.listdir(DATA)):
        if not name.endswith(".ots"):
            continue
        with open(os.path.join(DATA, name), "rb") as f:
            data = f.read()
        digest, root = S.read_file(data)
        assert S.write_file(digest, root) == data, name


def test_a_real_proof_dates_its_file_against_the_real_block(tmp_path):
    f = hello(tmp_path)
    r = T.check(f, blocks={"358391": BLOCK_358391})
    assert r["status"] == "ANCHORED" and r["height"] == 358391 and not r["problems"]
    assert "2015-05-28" in " ".join(r["notes"])
    # without block headers, it names the block to look up and passes nothing off as proven
    r = T.check(f)
    assert r["status"] == "CLAIMED" and r["claims"][0]["height"] == 358391 and not r["problems"]


def test_a_proof_for_another_file_is_rejected(tmp_path):
    f = hello(tmp_path, body=b"Hello World?\n")
    r = T.check(f, blocks={"358391": BLOCK_358391})
    assert r["status"] == "REJECTED" and "another file" in r["problems"][0]


def test_a_false_block_is_rejected(tmp_path):
    f = hello(tmp_path)
    r = T.check(f, blocks={"358391": dict(BLOCK_358391, merkle_root="00" * 32)})
    assert r["status"] == "REJECTED" and "false" in r["problems"][0]


def test_a_date_later_than_the_block_is_caught_and_an_earlier_one_is_confirmed(tmp_path):
    # A receipt whose bytes the real proof covers cannot be made here, so the claimed date is checked through a
    # JSON file whose own proof is built the same way the calendars build theirs, ending in a known block.
    body = json.dumps({"schema": "x", "issued_at": "2015-05-20"}).encode()
    f = tmp_path / "r.json"
    f.write_bytes(body)
    digest = hashlib.sha256(body).digest()
    root = S.Node(digest)
    tip = S.Node(hashlib.sha256(digest).digest())
    tip.atts.append((ots.TAG_BITCOIN, S._varuint(358391)))
    root.ops.append((b"\x08", tip))
    (tmp_path / "r.json.ots").write_bytes(S.write_file(digest, root))
    root_hex = hashlib.sha256(digest).digest()[::-1].hex()
    blocks = {"358391": {"merkle_root": root_hex, "time": BLOCK_358391["time"]}}
    r = T.check(str(f), blocks=blocks)
    assert r["status"] == "ANCHORED" and not r["problems"]
    assert "not written more than 9 days after" in " ".join(r["notes"])
    # the same proof shape for a file that claims to be from after the block: the date is false
    body = json.dumps({"schema": "x", "issued_at": "2015-06-30"}).encode()
    f.write_bytes(body)
    digest = hashlib.sha256(body).digest()
    root = S.Node(digest)
    tip = S.Node(hashlib.sha256(digest).digest())
    tip.atts.append((ots.TAG_BITCOIN, S._varuint(358391)))
    root.ops.append((b"\x08", tip))
    (tmp_path / "r.json.ots").write_bytes(S.write_file(digest, root))
    blocks = {"358391": {"merkle_root": hashlib.sha256(digest).digest()[::-1].hex(), "time": BLOCK_358391["time"]}}
    r = T.check(str(f), blocks=blocks)
    assert r["status"] == "REJECTED" and "the date in it is false" in r["problems"][0]


def test_stamp_then_upgrade_with_calendars(tmp_path):
    f = tmp_path / "receipt.json"
    f.write_text('{"issued_at": "2026-12-11"}')
    cal = FakeCalendars()
    assert S.main([str(f)], fetch=cal) == 0
    proof = str(f) + ".ots"
    p = ots.parse(open(proof, "rb").read())
    assert p["digest"] == hashlib.sha256(f.read_bytes()).hexdigest()
    assert {a["kind"] for a in p["attestations"]} == {"pending"} and len(p["attestations"]) == len(S.CALENDARS)
    # the calendars got a salted fingerprint, never the file's own hash
    assert hashlib.sha256(f.read_bytes()).hexdigest() not in cal.seen
    assert T.check(str(f))["status"] == "PENDING"
    # not mined yet: nothing changes
    assert S.upgrade(proof, fetch=cal)["changed"] is False
    cal.mined = True
    r = S.upgrade(proof, fetch=cal)
    assert r["changed"] is True
    v = T.check(str(f))
    assert v["status"] == "CLAIMED" and v["claims"][0]["height"] == 900000
    # stamping again leaves the proof alone
    assert S.stamp(str(f), fetch=cal)["status"] == "exists"


def test_upgrade_asks_only_well_known_calendars(tmp_path):
    f = tmp_path / "a.txt"
    f.write_text("a")
    digest = hashlib.sha256(b"a").digest()
    root = S.Node(digest)
    uri = b"https://evil.example.com"
    root.atts.append((ots.TAG_PENDING, S._varbytes(uri)))
    (tmp_path / "a.txt.ots").write_bytes(S.write_file(digest, root))
    cal = FakeCalendars(mined=True)
    r = S.upgrade(str(f) + ".ots", fetch=cal)
    assert r["changed"] is False and cal.urls == [] and "not a well-known calendar" in r["notes"][0]


def test_no_calendar_reachable_writes_nothing(tmp_path):
    f = tmp_path / "a.txt"
    f.write_text("a")
    assert S.main([str(f)], fetch=lambda url, data: (503, b"")) == 1
    assert not os.path.exists(str(f) + ".ots")


def test_blocks_are_looked_up_from_the_explorer(tmp_path):
    f = hello(tmp_path)
    bhash = "00000000000000000a" + "0" * 46

    def explorer(url, data):
        if url.endswith("/block-height/358391"):
            return 200, bhash.encode()
        if url.endswith("/block/" + bhash):
            return 200, json.dumps({"height": 358391, "merkle_root": BLOCK_358391["merkle_root"],
                                    "timestamp": BLOCK_358391["time"]}).encode()
        return 404, b""
    out = tmp_path / "blocks.json"
    assert S.main(["blocks", f + ".ots", "--out", str(out)], fetch=explorer) == 0
    b = json.loads(out.read_text())
    assert b["358391"]["merkle_root"] == BLOCK_358391["merkle_root"]
    assert T.main([f, "--blocks", str(out)]) == 0


def test_verify_reports_the_time_proof_beside_a_receipt(tmp_path):
    src = os.path.join(os.path.dirname(__import__("contradish").__file__), "..", "receipts")
    names = sorted(n for n in os.listdir(src) if n.endswith(".json")) if os.path.isdir(src) else []
    receipt = next((n for n in names if "receipt" in n and "opening" not in n), None)
    if receipt is None:
        pytest.skip("no sample receipt in this checkout")
    f = tmp_path / receipt
    shutil.copy(os.path.join(src, receipt), str(f))
    before = V.check_file(str(f))
    # a proof for some other file beside it turns a verified receipt into a rejected one
    shutil.copy(os.path.join(DATA, "hello-world.txt.ots"), str(f) + ".ots")
    r = V.with_time(dict(before), str(f))
    assert r["verdict"] == "REJECTED" and any("another file" in p for p in r["problems"])
    # no proof beside it: nothing changes
    os.remove(str(f) + ".ots")
    assert V.with_time(dict(before), str(f)) == before


def test_time_check_is_standalone(tmp_path):
    dest = tmp_path / "checkers"
    V.export(str(dest))
    assert (dest / "time_check.py").exists()
    f = hello(tmp_path)
    blocks = tmp_path / "b.json"
    blocks.write_text(json.dumps({"358391": BLOCK_358391}))
    out = subprocess.run([sys.executable, "-I", str(dest / "time_check.py"), f, "--blocks", str(blocks)],
                         capture_output=True, text=True, cwd=str(tmp_path))
    assert out.returncode == 0 and out.stdout.startswith("ANCHORED"), out.stdout + out.stderr
