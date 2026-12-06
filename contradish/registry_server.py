"""
contradish/registry_server.py -- the hosted registry: an HTTP front for a contradish commitment registry.

    contradish registry serve DATA_DIR [--site SITE_DIR] [--host 0.0.0.0] [--port 8080]
                                       [--registration-token TOKEN]

Writes go through the registry (contradish/registry.py); after each write the public files are republished to SITE
(default DATA_DIR/site) and served from there, so everything a verifier reads is plain static files that any web
host could serve as well. The log's signing key never leaves DATA_DIR/log.

  GET  /                                   the index page; every public file under it (registry.json,
                                           commitments/ID.json, log/..., cosignatures.jsonl, check/...)
  GET  /api/commitments                    ids
  GET  /api/commitments/ID[?as_of=&claimed=]   the server's own check of one commitment (for convenience:
                                           anyone affected should run check/registry_check.py themselves)
  POST /api/commitments                    a signed registration          -> 201 {verdict, version, receipt}
  POST /api/commitments/ID/changes         a signed change submission     -> 200 {verdict, certificate, receipt}
  POST /api/cosignatures                   a witness's cosignature        -> 200 {stored}

Refusals: 400 malformed, 401 registration without the token (when one is set), 403 unauthenticated (a signature or
key that does not speak for the claimed source), 404 unknown commitment, 409 duplicate or replay, 413 too large.
A change from a key that speaks for its source but lacks standing is not refused at the door: it is certified
REFUSED and logged, so the attempt is part of the public history.

Standard library only (http.server). Put it behind a TLS-terminating proxy in production.
"""

from __future__ import annotations

import json
import mimetypes
import os
import posixpath
import threading
import urllib.parse
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from typing import Optional

from contradish.registry import Registry, RegistryError

MAX_BODY = 2 * 1024 * 1024


class RegistryService:
    def __init__(self, data_dir: str, site_dir: Optional[str] = None, registration_token: Optional[str] = None,
                 clock=None):
        self.data_dir = data_dir
        self.clock = clock
        self.site_dir = site_dir or os.path.join(data_dir, "site")
        self.token = registration_token
        self.lock = threading.Lock()
        with self.lock:
            Registry(data_dir, clock).publish(self.site_dir)

    def _write(self, fn):
        with self.lock:
            reg = Registry(self.data_dir, self.clock)
            out = fn(reg)
            reg = Registry(self.data_dir, self.clock)
            reg.publish(self.site_dir)
            return out

    def register(self, doc: dict) -> dict:
        r = self._write(lambda reg: reg.register(doc))
        return {"verdict": r["verdict"], "commitment": doc.get("commitment"), "version": r["version"],
                "certificate": r["certificate"]["digest"], "receipt": r["receipt"]}

    def submit(self, cid: str, sub: dict) -> dict:
        if sub.get("commitment") != cid:
            raise RegistryError("the submission names a different commitment than the URL")
        r = self._write(lambda reg: reg.submit(sub))
        return {"verdict": r["verdict"], "version": r["version"], "certificate": r["certificate"],
                "receipt": r["receipt"]}

    def cosign(self, cosig: dict) -> dict:
        return self._write(lambda reg: reg.add_cosignature(cosig))

    def status(self, cid: str, as_of: Optional[str], claimed: Optional[str]) -> dict:
        from contradish import registry_check as RC
        with self.lock:
            b = RC.load(self.site_dir, [cid]) if os.path.exists(
                os.path.join(self.site_dir, "commitments", cid + ".json")) else None
        if b is None:
            raise RegistryError(f"no commitment {cid!r}", 404)
        r = RC.check(b, cid, as_of, claimed)
        r["note"] = ("computed by the registry; to check without trusting it, run check/registry_check.py from this "
                     "site against it")
        return r


def make_handler(svc: RegistryService):
    class Handler(BaseHTTPRequestHandler):
        server_version = "contradish-registry/1"

        def log_message(self, fmt, *args):  # quieter default logging, to stderr
            if os.environ.get("CONTRADISH_REGISTRY_QUIET"):
                return
            super().log_message(fmt, *args)

        def _send(self, status: int, body: bytes, ctype: str = "application/json; charset=utf-8"):
            self.send_response(status)
            self.send_header("Content-Type", ctype)
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Access-Control-Allow-Origin", "*")
            self.send_header("X-Content-Type-Options", "nosniff")
            self.end_headers()
            if self.command != "HEAD":
                self.wfile.write(body)

        def _json(self, status: int, obj):
            self._send(status, (json.dumps(obj, indent=1) + "\n").encode("utf-8"))

        def _error(self, status: int, msg: str):
            self._json(status, {"error": msg})

        def do_OPTIONS(self):
            self.send_response(204)
            self.send_header("Access-Control-Allow-Origin", "*")
            self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
            self.send_header("Access-Control-Allow-Headers", "Content-Type, Authorization")
            self.end_headers()

        def do_HEAD(self):
            self.do_GET()

        def do_GET(self):
            url = urllib.parse.urlsplit(self.path)
            parts = [p for p in url.path.split("/") if p]
            q = urllib.parse.parse_qs(url.query)
            try:
                if parts[:2] == ["api", "commitments"] and len(parts) == 2:
                    with open(os.path.join(svc.site_dir, "commitments", "index.json"), encoding="utf-8") as f:
                        return self._json(200, json.load(f))
                if parts[:2] == ["api", "commitments"] and len(parts) == 3:
                    return self._json(200, svc.status(parts[2], (q.get("as_of") or [None])[0],
                                                      (q.get("claimed") or [None])[0]))
            except RegistryError as err:
                return self._error(err.status, str(err))
            return self._static(url.path)

        def _static(self, path: str):
            rel = posixpath.normpath(urllib.parse.unquote(path)).lstrip("/")
            if rel in ("", "."):
                rel = "index.html"
            if rel.startswith("..") or "\x00" in rel:
                return self._error(404, "not found")
            full = os.path.join(svc.site_dir, *rel.split("/"))
            if os.path.isdir(full):
                full = os.path.join(full, "index.html")
            real_root = os.path.realpath(svc.site_dir)
            if not os.path.realpath(full).startswith(real_root + os.sep) or not os.path.isfile(full):
                return self._error(404, "not found")
            ctype = mimetypes.guess_type(full)[0] or "application/octet-stream"
            if full.endswith((".jsonl", ".py")):
                ctype = "text/plain"
            if ctype.startswith("text/") or ctype == "application/json":
                ctype += "; charset=utf-8"
            with svc.lock, open(full, "rb") as f:
                body = f.read()
            self._send(200, body, ctype)

        def do_POST(self):
            parts = [p for p in urllib.parse.urlsplit(self.path).path.split("/") if p]
            n = int(self.headers.get("Content-Length") or 0)
            if n > MAX_BODY:
                return self._error(413, f"body over {MAX_BODY} bytes")
            try:
                body = json.loads(self.rfile.read(n).decode("utf-8") or "null")
            except (ValueError, UnicodeDecodeError):
                return self._error(400, "the body is not JSON")
            try:
                if parts == ["api", "commitments"]:
                    if svc.token and self.headers.get("Authorization") != f"Bearer {svc.token}":
                        return self._error(401, "registration needs the registry's registration token")
                    return self._json(201, svc.register(body))
                if len(parts) == 4 and parts[:2] == ["api", "commitments"] and parts[3] == "changes":
                    return self._json(200, svc.submit(parts[2], body))
                if parts == ["api", "cosignatures"]:
                    return self._json(200, svc.cosign(body))
            except RegistryError as err:
                return self._error(err.status, str(err))
            except Exception as err:  # noqa: BLE001
                return self._error(500, f"internal error: {type(err).__name__}")
            return self._error(404, "not found")

    return Handler


def serve(data_dir: str, host: str = "127.0.0.1", port: int = 8080, site_dir: Optional[str] = None,
          registration_token: Optional[str] = None, clock=None) -> ThreadingHTTPServer:
    svc = RegistryService(data_dir, site_dir, registration_token, clock)
    httpd = ThreadingHTTPServer((host, port), make_handler(svc))
    httpd.service = svc
    return httpd
