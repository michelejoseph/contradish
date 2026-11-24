"""Hosted log + independent monitors: static publishing over HTTP, key pinning, rewrites between runs,
gossip between monitors, witness cosignatures and quorum admission."""
import json
import os
import shutil
import threading
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer

import pytest

from contradish import cert_log as L
from contradish import log_check as C
from contradish import log_monitor as M


@pytest.fixture()
def world(tmp_path):
    from contradish.log_demo import _certs
    cs = _certs()
    log = L.CertLog.create(str(tmp_path / "log"))
    receipts = [log.append(cs[k]) for k in ("insurer", "compact", "swap")]
    return tmp_path, log, cs, receipts


def _serve(root):
    h = partial(SimpleHTTPRequestHandler, directory=str(root))
    h.log_message = lambda *a, **k: None
    srv = ThreadingHTTPServer(("127.0.0.1", 0), h)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv, f"http://127.0.0.1:{srv.server_address[1]}"


def test_publish_has_no_key_and_is_monitorable_over_http(world):
    tmp, log, cs, _ = world
    site = tmp / "site"
    files = L.publish(log.path, str(site))
    assert "operator.key" not in os.listdir(site) and "index.html" in files
    srv, url = _serve(site)
    try:
        M.keygen(str(tmp / "w1"))
        r = M.check(url, str(tmp / "w1"), do_cosign=True)
    finally:
        srv.shutdown()
    assert r["verdict"] == "OK" and r["size"] == 3 and r["refused_new"] == 1
    assert len(r["cosigned"]) == len(log.checkpoints)


def test_rewrite_between_runs_is_caught(world):
    tmp, log, cs, _ = world
    st = str(tmp / "w")
    assert M.check(log.path, st)["verdict"] == "OK"
    with open(os.path.join(log.path, "operator.key")) as f:
        seed = bytes.fromhex(f.read())
    shutil.rmtree(log.path)
    fake = L.CertLog.create(log.path, seed=seed)                    # same key, history without the refusal
    for k in ("insurer", "compact", "patient"):
        fake.append(cs[k])
    r = M.check(log.path, st)
    assert r["verdict"] == "ALERT" and any("rewrote or dropped" in p for p in r["problems"])


def test_key_change_is_caught(world):
    tmp, log, cs, _ = world
    st = str(tmp / "w")
    M.check(log.path, st)
    shutil.rmtree(log.path)
    other = L.CertLog.create(log.path)                              # a different key
    other.append(cs["insurer"])
    assert any("key changed" in p for p in M.check(log.path, st)["problems"])


def test_gossip_catches_a_split_view(world):
    tmp, log, cs, _ = world
    with open(os.path.join(log.path, "operator.key")) as f:
        seed = bytes.fromhex(f.read())
    view_b = L.CertLog.create(str(tmp / "view_b"), seed=seed)       # what the operator shows witness B
    for k in ("insurer", "compact", "patient"):
        view_b.append(cs[k])
    a, b = str(tmp / "wa"), str(tmp / "wb")
    assert M.check(log.path, a)["verdict"] == "OK"
    assert M.check(str(tmp / "view_b"), b)["verdict"] == "OK"        # each view is consistent on its own
    r = M.check(log.path, a, peers=[b])
    assert r["verdict"] == "ALERT" and any("EQUIVOCATION" in p for p in r["problems"])
    proof = json.load(open(os.path.join(a, "equivocation-proof.json")))
    assert C.equivocation(proof["a"], proof["b"], log.meta["public_key"])["equivocation"]


def test_admission_with_a_witness_quorum(world):
    tmp, log, cs, receipts = world
    key = log.meta["public_key"]
    w1, w2 = M.keygen(str(tmp / "w1")), M.keygen(str(tmp / "w2"))
    rc = receipts[1]                                               # the certified compaction
    assert L.admit(cs["compact"], rc, key)["admit"]                 # no quorum asked
    assert not L.admit(cs["compact"], rc, key, [w1, w2], [], quorum=1)["admit"]
    M.check(log.path, str(tmp / "w1"), do_cosign=True)
    cos = [json.load(open(os.path.join(tmp, "w1", "cosignatures", f))) for f in
           os.listdir(os.path.join(tmp, "w1", "cosignatures"))]
    assert L.admit(cs["compact"], rc, key, [w1, w2], cos, quorum=1)["admit"]
    assert not L.admit(cs["compact"], rc, key, [w1, w2], cos, quorum=2)["admit"]
    assert not L.admit(cs["swap"], receipts[2], key, [w1], cos, quorum=1)["admit"]   # witnessed, but refused
    forged = [dict(c, root="00" * 32) for c in cos]
    assert not L.admit(cs["compact"], rc, key, [w1], forged, quorum=1)["admit"]


def test_monitor_and_checker_import_nothing_from_contradish():
    here = os.path.dirname(C.__file__)
    for f in ("log_monitor.py", "log_check.py"):
        import re
        src = open(os.path.join(here, f)).read()
        assert not re.search(r"^\s*(from contradish|import contradish)", src, re.M), f
