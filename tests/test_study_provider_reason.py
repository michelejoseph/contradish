"""A rate limit that persists must say why: the provider's own reason and retry-after are kept in the error."""
import io
import json
import urllib.error

import pytest

from contradish import study


def _http_error(code, body, retry_after=None):
    headers = {"retry-after": retry_after} if retry_after else {}

    class H(dict):
        def get(self, k, d=None):
            return dict.get(self, k.lower(), d)

    return urllib.error.HTTPError("https://example.invalid", code, "err", H(headers), io.BytesIO(body.encode()))


def test_429_keeps_provider_reason_and_retry_after(monkeypatch):
    body = json.dumps({"type": "error", "error": {"type": "rate_limit_error",
                                                  "message": "This request would exceed your rate limit for this model."}})

    def fail(req, timeout=None):
        raise _http_error(429, body, "30")

    monkeypatch.setattr(study.urllib.request, "urlopen", fail)
    monkeypatch.setattr(study.time, "sleep", lambda s: None)
    with pytest.raises(study.ProviderError) as e:
        study._post("https://example.invalid", {}, {"x": 1}, retries=1)
    msg = str(e.value)
    assert msg.startswith("HTTP 429: rate_limit_error This request would exceed your rate limit for this model.")
    assert "(retry-after 30)" in msg
    assert e.value.status == 429


def test_reason_falls_back_to_body_and_never_empty():
    assert study._reason("<html> upstream   overloaded </html>") == "<html> upstream overloaded </html>"
    assert study._reason("") == "no reason given"
    assert study._reason(json.dumps({"error": "overloaded"})) == "overloaded"
