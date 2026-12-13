"""
contradish/act_ingest.py -- feed real sources into the register of acts, and serve the state to agents.

The register (contradish.act_register) records utterances with their envelopes. Something has to observe the
envelope: who sent it, through what, when. Here that is the source platform's own signature on the request, checked
before anything is recorded. Two kinds of source:

  slack     a Slack slash command, for example  /policy set returns_days 45 until 2026-06-30
            Slack signs every request (X-Slack-Signature, v0 HMAC-SHA256 with the app's signing secret) and names
            the user; SOURCES maps Slack user ids to people in the constitution and Slack channel ids to channels.
  webhook   any system (an admin panel, a policy tool) that signs a JSON body with a shared secret:
            X-Contradish-Timestamp: unix seconds, X-Contradish-Signature: hex HMAC-SHA256 of "TIMESTAMP.BODY".
            Body: {"id"?, "sender", "rule", "value", "until"?, "effective"?, "text"?}

Every verified request is recorded, whether or not it takes effect: a change asked for by someone who does not own
the rule is an utterance that did not count, and the register keeps that too. A request whose platform signature
does not verify is refused and recorded nowhere (it is not an utterance from that source at all).

SOURCES (a JSON file the operator writes; secrets are never in it, only the names of environment variables):

    {"slack":    {"secret_env": "SLACK_SIGNING_SECRET", "channel": "slack",
                  "channels": {"C0POLICY": "policy system"}, "users": {"U01ABC": "Head of Customer Policy"}},
     "webhooks": {"admin": {"secret_env": "ADMIN_PANEL_SECRET", "channel": "policy system"}}}

`contradish act serve DIR --key KEY --sources SOURCES.json` runs it:

    POST /slack            a slash command; replies to the person with whether their change took effect, and why
    POST /hook/NAME        a signed webhook
    GET  /state            {"state", "unsettled", "head", "brief"}: what an agent should act on
    GET  /brief            the same brief as text, for a system prompt
"""
from __future__ import annotations

import hashlib
import hmac
import json
import os
import threading
import time
import urllib.parse
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from contradish import act_register as R

MAX_SKEW = 300          # seconds: Slack's own guidance for replayed requests
MAX_BODY = 64 * 1024
_WRITE = threading.Lock()   # one writer per register: appends are read-then-write (the chain needs the last entry)


class Refused(Exception):
    """A request that is not an utterance from the source it claims (bad signature, stale, malformed)."""


def _secret(cfg: dict) -> bytes:
    name = cfg.get("secret_env")
    v = os.environ.get(name or "")
    if not v:
        raise Refused(f"the operator has not set {name or 'the secret_env'}; nothing can be verified")
    return v.encode("utf-8")


def _fresh(ts: str, now: float) -> int:
    try:
        t = int(ts)
    except (TypeError, ValueError):
        raise Refused("no timestamp")
    if abs(now - t) > MAX_SKEW:
        raise Refused("the request is too old or from the future (possible replay)")
    return t


def verify_slack(headers: dict, body: bytes, secret: bytes, now: float = None) -> int:
    h = {k.lower(): v for k, v in headers.items()}
    t = _fresh(h.get("x-slack-request-timestamp"), time.time() if now is None else now)
    want = "v0=" + hmac.new(secret, b"v0:" + str(t).encode() + b":" + body, hashlib.sha256).hexdigest()
    if not hmac.compare_digest(want, h.get("x-slack-signature", "")):
        raise Refused("the Slack signature does not verify")
    return t


def verify_webhook(headers: dict, body: bytes, secret: bytes, now: float = None) -> int:
    h = {k.lower(): v for k, v in headers.items()}
    t = _fresh(h.get("x-contradish-timestamp"), time.time() if now is None else now)
    want = hmac.new(secret, str(t).encode() + b"." + body, hashlib.sha256).hexdigest()
    if not hmac.compare_digest(want, h.get("x-contradish-signature", "")):
        raise Refused("the webhook signature does not verify")
    return t


def sign_webhook(secret: bytes, body: bytes, t: int = None) -> dict:
    """Headers for a webhook request (for the sending system, and for tests)."""
    t = int(time.time()) if t is None else t
    return {"X-Contradish-Timestamp": str(t),
            "X-Contradish-Signature": hmac.new(secret, str(t).encode() + b"." + body, hashlib.sha256).hexdigest()}


def _value(s: str):
    try:
        return json.loads(s)
    except ValueError:
        return s


def parse_command(text: str) -> dict:
    """'set RULE VALUE [until YYYY-MM-DD] [from YYYY-MM-DD]' -> content (without "from" the person)."""
    words = (text or "").split()
    if len(words) < 3 or words[0].lower() != "set":
        raise ValueError("usage: set RULE VALUE [until YYYY-MM-DD] [from YYYY-MM-DD]")
    rule, rest = words[1], words[2:]
    opts = {}
    while len(rest) >= 3 and rest[-2].lower() in ("until", "from"):
        opts[rest[-2].lower()] = rest[-1]
        rest = rest[:-2]
    for d in opts.values():
        if len(d) != 10 or d[4] != "-" or d[7] != "-":
            raise ValueError(f"dates are YYYY-MM-DD, not {d!r}")
    content = {"rule": rule, "value": _value(" ".join(rest))}
    if "until" in opts:
        content["until"] = opts["until"]
    if "from" in opts:
        content["effective"] = opts["from"]
    return content


def _iso(t: int) -> str:
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(t))


def _record(d: str, key: str, u: dict, t: int) -> dict:
    try:
        with _WRITE:
            r = R.submit(d, key, u, recorded_at=_iso(t))
    except ValueError as e:
        if "already recorded" in str(e):
            return {"recorded": False, "duplicate": True, "id": u["id"], "text": "Already recorded."}
        raise
    rd = r["reading"]
    text = ("Recorded. It took effect." if rd["counts"]
            else f"Recorded, but it did not take effect: {rd['why']}.")
    return {"recorded": True, "entry": r["entry"], "id": u["id"], "counts": rd["counts"], "failed": rd["failed"],
            "text": text}


def ingest_slack(d: str, key: str, sources: dict, headers: dict, body: bytes, now: float = None) -> dict:
    cfg = sources.get("slack")
    if not cfg:
        raise Refused("this server has no Slack source")
    t = verify_slack(headers, body, _secret(cfg), now)
    form = {k: v[0] for k, v in urllib.parse.parse_qs(body.decode("utf-8"), keep_blank_values=True).items()}
    person = (cfg.get("users") or {}).get(form.get("user_id"), f"slack:{form.get('user_id')}")
    channel = (cfg.get("channels") or {}).get(form.get("channel_id"), cfg.get("channel", "slack"))
    try:
        content = parse_command(form.get("text", ""))
    except ValueError as e:
        return {"recorded": False, "text": str(e)}
    content["from"] = person
    uid = "slack:" + (form.get("trigger_id") or hashlib.sha256(body).hexdigest()[:24])
    u = {"id": uid, "text": f"{form.get('command', '')} {form.get('text', '')}".strip(), "content": content,
         "envelope": {"channel": channel, "sender": person, "at": _iso(t)[:10],
                      "source": {"kind": "slack", "user_id": form.get("user_id"),
                                 "channel_id": form.get("channel_id"), "team_id": form.get("team_id")}}}
    return _record(d, key, u, t)


def ingest_webhook(d: str, key: str, sources: dict, name: str, headers: dict, body: bytes,
                   now: float = None) -> dict:
    cfg = (sources.get("webhooks") or {}).get(name)
    if not cfg:
        raise Refused(f"this server has no webhook source {name!r}")
    t = verify_webhook(headers, body, _secret(cfg), now)
    try:
        m = json.loads(body.decode("utf-8"))
        content = {"rule": m["rule"], "value": m["value"], "from": m["sender"]}
    except (ValueError, KeyError, TypeError):
        raise Refused('a webhook body is JSON with "sender", "rule" and "value"')
    for k in ("until", "effective"):
        if m.get(k):
            content[k] = m[k]
    uid = f"hook:{name}:" + str(m.get("id") or hashlib.sha256(body).hexdigest()[:24])
    u = {"id": uid, "text": m.get("text") or f"set {m['rule']} {json.dumps(m['value'])}", "content": content,
         "envelope": {"channel": cfg.get("channel", name), "sender": m["sender"], "at": _iso(t)[:10],
                      "source": {"kind": "webhook", "name": name}}}
    return _record(d, key, u, t)


def state(d: str, today: str = None) -> dict:
    from contradish.act_guard import ActGuard
    g = ActGuard(register=d, today=today)
    cert = g.certificate()
    return {"state": cert["state"], "unsettled": cert["unsettled"], "head": cert["register"]["head"],
            "brief": g.brief()}


def make_handler(d: str, key: str, sources: dict):
    class Handler(BaseHTTPRequestHandler):
        server_version = "contradish-act"

        def log_message(self, fmt, *args):          # no request bodies in logs
            pass

        def _send(self, code: int, obj, ctype="application/json"):
            data = obj.encode("utf-8") if isinstance(obj, str) else json.dumps(obj).encode("utf-8")
            self.send_response(code)
            self.send_header("Content-Type", ctype)
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)

        def do_GET(self):
            if self.path == "/state":
                self._send(200, state(d))
            elif self.path == "/brief":
                self._send(200, state(d)["brief"], "text/plain; charset=utf-8")
            else:
                self._send(404, {"error": "GET /state or /brief"})

        def do_POST(self):
            n = int(self.headers.get("Content-Length") or 0)
            if n > MAX_BODY:
                return self._send(413, {"error": "too large"})
            body = self.rfile.read(n)
            headers = dict(self.headers.items())
            try:
                if self.path == "/slack":
                    r = ingest_slack(d, key, sources, headers, body)
                    return self._send(200, {"response_type": "ephemeral", "text": r["text"]})
                if self.path.startswith("/hook/"):
                    return self._send(200, ingest_webhook(d, key, sources, self.path[len("/hook/"):], headers, body))
                return self._send(404, {"error": "POST /slack or /hook/NAME"})
            except Refused as e:
                return self._send(401, {"error": str(e)})
            except ValueError as e:
                return self._send(400, {"error": str(e)})
    return Handler


def serve(d: str, key: str, sources: dict, host: str = "127.0.0.1", port: int = 8787):
    problems = R.verify(d)                         # refuse to start on a broken register
    if problems:
        raise ValueError("the register does not verify: " + "; ".join(problems[:3]))
    return ThreadingHTTPServer((host, port), make_handler(d, key, sources))
