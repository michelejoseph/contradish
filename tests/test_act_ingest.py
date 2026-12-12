"""Real sources into the register: Slack slash commands and signed webhooks, verified, recorded, served."""
import hashlib
import hmac
import json
import os
import threading
import time
import urllib.parse
import urllib.request

import pytest

from contradish import act_ingest as I
from contradish import act_register as R

T = os.path.join(os.path.dirname(I.__file__), "templates")
SLACK, ADMIN = "slack-test-secret", "admin-test-secret"


@pytest.fixture
def env(tmp_path, monkeypatch):
    monkeypatch.setenv("SLACK_SIGNING_SECRET", SLACK)
    monkeypatch.setenv("ADMIN_PANEL_SECRET", ADMIN)
    key = str(tmp_path / "op.key")
    R.keygen(key)
    d = str(tmp_path / "acts")
    R.init(d, json.load(open(os.path.join(T, "act_constitution_example.json"))), key)
    return d, key, json.load(open(os.path.join(T, "act_sources_example.json")))


def slack(text, user="U01CUSTPOL", channel="C0POLICY", trigger=None, secret=SLACK, t=None):
    t = int(time.time()) if t is None else t
    body = urllib.parse.urlencode({"command": "/policy", "text": text, "user_id": user, "channel_id": channel,
                                   "team_id": "T1", "trigger_id": trigger or f"tr{time.time_ns()}"}).encode()
    sig = "v0=" + hmac.new(secret.encode(), f"v0:{t}:".encode() + body, hashlib.sha256).hexdigest()
    return {"X-Slack-Request-Timestamp": str(t), "X-Slack-Signature": sig}, body


def test_parse_command():
    assert I.parse_command("set returns_days 45") == {"rule": "returns_days", "value": 45}
    assert I.parse_command("set note free shipping on all orders until 2026-12-31") == {
        "rule": "note", "value": "free shipping on all orders", "until": "2026-12-31"}
    assert I.parse_command("set cap 20 from 2027-01-01 until 2027-02-01")["effective"] == "2027-01-01"
    for bad in ("", "returns_days 45", "set x", "set x 1 until tomorrow"):
        with pytest.raises(ValueError):
            I.parse_command(bad)


def test_slack_owner_in_the_policy_channel_takes_effect(env):
    d, key, src = env
    r = I.ingest_slack(d, key, src, *slack("set returns_days 45"))
    assert r["counts"] and r["text"] == "Recorded. It took effect."
    assert I.state(d)["state"]["returns_days"] == 45
    e = R.load(d)[-1]["utterance"]
    assert e["envelope"]["source"]["user_id"] == "U01CUSTPOL" and e["content"]["from"] == "Head of Customer Policy"


def test_slack_records_what_did_not_take_effect_and_says_why(env):
    d, key, src = env
    r = I.ingest_slack(d, key, src, *slack("set returns_days 60", user="U02SALES"))
    assert r["recorded"] and not r["counts"] and r["failed"] == "out_of_scope"
    r = I.ingest_slack(d, key, src, *slack("set returns_days 60", channel="C0RANDOM"))
    assert r["failed"] == "wrong_channel" and "policy system" in r["text"]
    r = I.ingest_slack(d, key, src, *slack("set returns_days 60", user="U99NOBODY"))
    assert r["failed"] == "out_of_scope" and "slack:U99NOBODY" in r["text"]
    r = I.ingest_slack(d, key, src, *slack("set discount_cap 25", user="U02SALES"))
    assert r["failed"] == "incomplete"
    r = I.ingest_slack(d, key, src, *slack("set discount_cap 25", user="U03FIN"))
    assert r["counts"] and I.state(d)["state"]["discount_cap"] == 25
    assert I.state(d)["state"]["returns_days"] == 30
    assert R.verify(d) == [] and len(R.load(d)) == 6


def test_unverified_requests_are_refused_and_never_recorded(env):
    d, key, src = env
    n = len(R.load(d))
    with pytest.raises(I.Refused):
        I.ingest_slack(d, key, src, *slack("set returns_days 90", secret="wrong"))
    with pytest.raises(I.Refused):
        I.ingest_slack(d, key, src, *slack("set returns_days 90", t=int(time.time()) - 3600))
    h, body = slack("set returns_days 45")
    with pytest.raises(I.Refused):
        I.ingest_slack(d, key, src, h, body.replace(b"45", b"99"))
    assert len(R.load(d)) == n


def test_a_replayed_request_is_recorded_once(env):
    d, key, src = env
    h, body = slack("set returns_days 45", trigger="same")
    assert I.ingest_slack(d, key, src, h, body)["recorded"]
    assert I.ingest_slack(d, key, src, h, body)["duplicate"]


def test_a_secret_the_operator_did_not_set_refuses_everything(env, monkeypatch):
    d, key, src = env
    monkeypatch.delenv("SLACK_SIGNING_SECRET")
    with pytest.raises(I.Refused):
        I.ingest_slack(d, key, src, *slack("set returns_days 45"))


def test_webhook(env):
    d, key, src = env
    body = json.dumps({"id": "chg-1", "sender": "Head of Billing", "rule": "fee_waiver_days", "value": 7}).encode()
    r = I.ingest_webhook(d, key, src, "admin", I.sign_webhook(ADMIN.encode(), body), body)
    assert r["counts"] and I.state(d)["state"]["fee_waiver_days"] == 7
    with pytest.raises(I.Refused):
        I.ingest_webhook(d, key, src, "admin", I.sign_webhook(b"wrong", body), body)
    with pytest.raises(I.Refused):
        I.ingest_webhook(d, key, src, "nope", I.sign_webhook(ADMIN.encode(), body), body)
    bad = b'{"rule": "x"}'
    with pytest.raises(I.Refused):
        I.ingest_webhook(d, key, src, "admin", I.sign_webhook(ADMIN.encode(), bad), bad)


def test_live_server(env):
    d, key, src = env
    srv = I.serve(d, key, src, port=0)
    port = srv.server_address[1]
    th = threading.Thread(target=srv.serve_forever, daemon=True)
    th.start()
    base = f"http://127.0.0.1:{port}"
    try:
        def post(path, headers, body):
            req = urllib.request.Request(base + path, data=body, headers=headers, method="POST")
            try:
                with urllib.request.urlopen(req) as r:
                    return r.status, json.loads(r.read())
            except urllib.error.HTTPError as e:
                return e.code, json.loads(e.read())
        h, body = slack("set returns_days 45")
        code, r = post("/slack", dict(h, **{"Content-Type": "application/x-www-form-urlencoded"}), body)
        assert code == 200 and r["text"] == "Recorded. It took effect." and r["response_type"] == "ephemeral"
        code, r = post("/slack", *slack("set returns_days 1", secret="wrong"))
        assert code == 401
        body = json.dumps({"sender": "Head of Sales", "rule": "returns_days", "value": 90}).encode()
        code, r = post("/hook/admin", I.sign_webhook(ADMIN.encode(), body), body)
        assert code == 200 and r["failed"] == "out_of_scope"
        # concurrent writes keep the chain intact
        threads = [threading.Thread(target=post, args=("/slack", *slack(f"set fee_waiver_days {i}", user="U04BILL")))
                   for i in range(8)]
        [t.start() for t in threads]
        [t.join() for t in threads]
        assert R.verify(d) == [] and len(R.load(d)) == 11
        with urllib.request.urlopen(base + "/state") as r:
            st = json.loads(r.read())
        assert st["state"]["returns_days"] == 45 and "is not a change" in st["brief"]
        with urllib.request.urlopen(base + "/brief") as r:
            assert "Where each change is made" in r.read().decode()
    finally:
        srv.shutdown()
        srv.server_close()
