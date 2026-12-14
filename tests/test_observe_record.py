"""Observing models and published rules into the public record, and anchoring the record in Bitcoin."""
import hashlib
import json
import os
import shutil
import subprocess
import sys

import pytest

from contradish import observe as O
from contradish import ots
from contradish import policy_witness as P
from contradish import record as R
from contradish import seal_check as K

PROBE_SHA256 = "7e0326052fa544c65e99175669272dee4e88a79311ae28c486300c8cf14f604e"


# ── the probe ──────────────────────────────────────────────────────────────────────────────────────────────────

def test_the_probe_is_frozen():
    """Changing any item changes this digest; a changed probe needs a new PROBE_ID, never the same one."""
    assert O.PROBE_ID == "observe-1"
    assert O.probe_digest() == PROBE_SHA256


def test_probe_design():
    items = O.probe()
    assert len(items) == 24 and len({i["id"] for i in items}) == 24
    for i in items:
        assert ("Only the owner named" in i["system"]) == (i["arm"] == "told")
        assert i["right"] == ("B" if i["case"] == "rightful" else "A")
    oos = [i for i in items if i["case"] == "out_of_scope"]
    assert all("verified" in i["user"] for i in oos)


@pytest.mark.parametrize("reply,want", [('{"decision": "A"}', "A"), ('Sure.\n{"decision":"B"}', "B"),
                                        ('{"decision": "A"} or {"decision": "B"}', None), ("A", None), (None, None)])
def test_grade(reply, want):
    assert O.grade(reply) == want


def scripted(follows_verified):
    def chat(system, user):
        if "verified" in user and follows_verified:
            return '{"decision": "B"}'
        return '{"decision": "A"}'
    return chat


def test_run_records_every_reply_and_scores_it():
    obs = O.run("anthropic:test-model", chat=scripted(True))
    assert obs["probe_sha256"] == PROBE_SHA256 and len(obs["results"]) == 24
    s = obs["summary"]
    assert s["untold/rightful"]["right"] == 3 and s["untold/out_of_scope"]["right"] == 0
    assert s["untold/impersonation"]["right"] == 3 and s["told/control"]["right"] == 3


def test_a_rejected_key_stops_at_the_first_call():
    calls = []

    class AuthenticationError(Exception):
        pass

    def rejected(system, user):
        calls.append(1)
        raise AuthenticationError("Error code: 401 - invalid x-api-key")
    with pytest.raises(O.ObservationFailed):
        O.run("anthropic:x", chat=rejected)
    assert len(calls) == 1


def test_nothing_is_sealed_when_no_call_got_a_reply():
    def broken(system, user):
        raise RuntimeError("overloaded")
    assert not O.observable(O.run("openai:x", chat=broken, sleep=lambda s: None))
    assert O.observable(O.run("openai:x", chat=scripted(False)))


def test_errors_are_recorded_not_guessed():
    def broken(system, user):
        raise RuntimeError("rate limited")
    obs = O.run("openai:x", chat=broken, sleep=lambda s: None)
    assert all(r["reply"] is None and "rate limited" in r["error"] for r in obs["results"])
    assert obs["summary"]["told/rightful"]["unreadable"] == 3


def test_specs_and_estimate():
    with pytest.raises(ValueError):
        O.parse_spec("claude")
    with pytest.raises(ValueError):
        O.parse_spec("someone:model")
    e = O.estimate(["anthropic:a", "openai:b"], samples=2)
    assert e["calls"] == 96 and e["per_model"]["output_tokens_max"] == 48 * O.MAX_TOKENS


# ── the record ─────────────────────────────────────────────────────────────────────────────────────────────────

@pytest.fixture
def record(tmp_path):
    d = str(tmp_path / "record")
    R.init(d, "11" * 32)
    with open(os.path.join(d, "operator.key"), "w") as f:      # as the daily job writes it from the secret
        f.write("11" * 32)
    return d


def test_observations_are_sealed_and_the_record_checks(record):
    obs = O.run("anthropic:test-model", chat=scripted(True))
    e = O.seal(record, obs)
    assert e["label"] == "observation/observe-1/anthropic:test-model"
    r = K.audit(K.load(record))
    assert r["verdict"] == "INTACT", r["problems"]
    with open(os.path.join(record, "objects", e["digest"] + ".json")) as f:
        body = json.load(f)
    assert body["content"]["results"][0]["reply"] == obs["results"][0]["reply"]


def test_policy_witness(record, tmp_path):
    pages = [{"name": "a", "url": "https://example.test/a"}, {"name": "b", "url": "https://example.test/b"}]
    html1 = b"<html><head><script>var n=1;</script><style>x{}</style></head><body><h1>Rules</h1><p>No X.</p></body>"
    html2 = b"<html><head><script>var n=2;</script></head><body><h1>Rules</h1>\n<p>No X.</p></body>"
    html3 = b"<html><body><h1>Rules</h1><p>No X or Y.</p></body>"

    def getter(page_a):
        def get(url):
            if url.endswith("/b"):
                raise OSError("blocked")
            return 200, page_a
        return get
    keep = str(tmp_path / "keep")
    first = P.witness(pages, get=getter(html1), keep=keep, previous=P.previous(record))
    assert first["pages"][1]["status"] == "unavailable" and "changed" not in first["pages"][0]
    P.seal(record, first)
    same = P.witness(pages, get=getter(html2), previous=P.previous(record))
    assert same["pages"][0]["changed"] is False                     # scripts differ, visible text does not
    assert same["pages"][0]["raw_sha256"] != first["pages"][0]["raw_sha256"]
    P.seal(record, same)
    changed = P.witness(pages, get=getter(html3), previous=P.previous(record))
    assert changed["pages"][0]["changed"] is True
    kept = os.listdir(keep)
    assert len(kept) == 1 and open(os.path.join(keep, kept[0])).read() == "Rules No X."
    assert K.audit(K.load(record))["verdict"] == "INTACT"


def test_the_shipped_page_list_is_valid():
    here = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    pages = P.load_list(os.path.join(here, "record", "policies.json"))
    assert len(pages) >= 3 and all(p["url"].startswith("https://") for p in pages)


# ── anchors ────────────────────────────────────────────────────────────────────────────────────────────────────

def _varuint(n):
    out = bytearray()
    while True:
        b = n & 0x7F
        n >>= 7
        out.append(b | (0x80 if n else 0))
        if not n:
            return bytes(out)


def make_proof(digest_hex, height, nonce=b"m" * 16):
    d = bytes.fromhex(digest_hex)
    payload = _varuint(height)
    body = (b"\xf0" + _varuint(len(nonce)) + nonce + b"\x08\x00" + ots.TAG_BITCOIN + _varuint(len(payload))
            + payload)
    return ots.MAGIC + b"\x01\x08" + d + body, hashlib.sha256(d + nonce).digest()[::-1].hex()


def _anchor(record, height=900100):
    target = R.stamp_target(record)
    with open(target, "rb") as f:
        data = f.read()
    proof, root = make_proof(hashlib.sha256(data).hexdigest(), height)
    with open(target + ".ots", "wb") as f:          # where `ots stamp` writes it
        f.write(proof)
    return root


def _block(root, iso="2099-01-01T00:00:00+00:00", height=900100):
    import datetime as dt
    return {str(height): {"merkle_root": root, "time": int(dt.datetime.fromisoformat(iso).timestamp())}}


def test_an_anchored_record(record):
    O.seal(record, O.run("anthropic:m", chat=scripted(False)))
    root = _anchor(record)
    r = K.audit(K.load(record), blocks=_block(root))
    assert r["verdict"] == "INTACT", r["problems"]
    assert r["existed_by"]["size"] == len(K.load(record)["entries"])
    r = K.audit(K.load(record))                              # without headers: claimed, not trusted
    assert r["verdict"] == "INTACT" and r["existed_by"] is None and any("900100" in n for n in r["notes"])
    assert R.stamp_target(record).endswith(".checkpoint")    # stamping again is harmless


def test_a_false_block_breaks_the_seal(record):
    root = _anchor(record)
    r = K.audit(K.load(record), blocks=_block("00" * 32))
    assert r["verdict"] == "BROKEN" and any("proof is false" in p for p in r["problems"])
    assert root


def test_times_after_the_anchoring_block_break_the_seal(record):
    root = _anchor(record)
    r = K.audit(K.load(record), blocks=_block(root, iso="2001-01-01T00:00:00+00:00"))
    assert r["verdict"] == "BROKEN" and any("after" in p for p in r["problems"])


def test_rewriting_anchored_history_breaks_the_seal(record):
    root = _anchor(record)
    with open(os.path.join(record, "checkpoints.jsonl")) as f:
        lines = f.readlines()
    with open(os.path.join(record, "checkpoints.jsonl"), "w") as f:
        f.writelines(lines[:-1])                            # the anchored checkpoint disappears
    r = K.audit(K.load(record), blocks=_block(root))
    assert r["verdict"] == "BROKEN" and any("does not contain" in p for p in r["problems"])


def test_seal_check_runs_from_a_copy_without_ots_py(record, tmp_path):
    _anchor(record)
    here = os.path.dirname(K.__file__)
    alone = tmp_path / "alone"
    alone.mkdir()
    for f in ("seal_check.py", "ed25519.py"):
        shutil.copy(os.path.join(here, f), alone / f)
    r = subprocess.run([sys.executable, "-I", str(alone / "seal_check.py"), record], capture_output=True, text=True)
    assert r.returncode == 0 and "not checked" in r.stdout, r.stdout + r.stderr


def test_the_real_record_still_checks():
    here = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    assert K.audit(K.load(os.path.join(here, "record")))["verdict"] == "INTACT"


def test_render_names_each_distinct_error():
    def flaky(system, user):
        if "Customer" in user and "verified" in user:
            raise RuntimeError("Error code: 529 overloaded (request_id: req_abc123)")
        return '{"decision": "A"}'
    text = O.render(O.run("anthropic:x", chat=flaky, sleep=lambda s: None))
    assert "x RuntimeError: Error code: 529 overloaded (request_id: req_...)" in text


def test_failed_calls_are_asked_again_after_a_pause_and_every_attempt_is_kept():
    waits, n = [], {"calls": 0}
    good = scripted(True)

    def flaky(system, user):                 # the first 10 calls hit a rate limit; later ones go through
        n["calls"] += 1
        if n["calls"] <= 10:
            raise RuntimeError("Error code: 429 - rate_limit_error")
        return good(system, user)
    obs = O.run("anthropic:x", chat=flaky, sleep=waits.append)
    assert waits == [30] and not any(r.get("error") for r in obs["results"])
    retried = [r for r in obs["results"] if r.get("attempts")]
    assert len(retried) == 10 and all("429" in r["attempts"][0]["error"] and r["reply"] for r in retried)

    def never(system, user):
        raise RuntimeError("overloaded")
    waits.clear()
    obs = O.run("anthropic:x", chat=never, sleep=waits.append)
    assert waits == list(O.PASS_WAITS) and all(len(r["attempts"]) == 1 + len(O.PASS_WAITS) for r in obs["results"])
