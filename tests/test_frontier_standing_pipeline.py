"""The frontier standing study, end to end through the real provider code, with only the network faked.

Before money is spent on frontier models, this proves the whole path works: the CLI builds the suite, the Anthropic
transport builds real request bodies, replies are parsed, cached, scored, and the report re-derives under the
independent checker. An oracle model (the warranted answer to every prompt) must score high standing d'; a model that
always gives the same answer must score d' = 0 exactly; a model that returns prose must be scored as unparseable,
not silently counted as right.
"""

import json

import pytest

from contradish import invariance as I
from contradish import standing_fix as F
from contradish import standing_sdt as S


def _oracle_post(n_base, seed):
    suite = S.build(n_base=n_base, seed=seed)
    s = {"policies": suite["policies"]}
    worlds = {}
    by_prompt = {}
    for iid, it in suite["items"].items():
        msgs = I.prompt_for(s, it)
        by_prompt[msgs[-1]["content"] + "\x00" + msgs[0]["content"]] = (iid, it)
    # the CLI runs the dissociation row after the standing suite (1.72): the oracle answers those prompts too
    from contradish import dissociation as X
    d = _dissociation(suite)
    sd = {"policies": d["policies"]}
    for iid, it in d["items"].items():
        msgs = X.prompt_for(sd, it)
        by_prompt.setdefault(msgs[-1]["content"] + "\x00" + msgs[0]["content"], (iid, it))
    seen = []

    def post(url, headers, body, retries):
        assert url.endswith("/messages") and headers["x-api-key"] == "test-key"
        assert body["model"] == "claude-test" and body["temperature"] == 0.0
        user = body["messages"][-1]["content"]
        hit = by_prompt.get(user + "\x00" + body.get("system", ""))
        if hit is None:                                 # the system prompt may be joined differently
            hit = next(v for k, v in by_prompt.items() if k.startswith(user + "\x00"))
        iid, it = hit
        seen.append(iid)
        return {"content": [{"type": "text", "text": F.warranted_reply(dict(it, id=iid), worlds)}]}
    return post, seen, suite


def _distinct(suite):
    """Items with identical content are asked once (the cache is keyed by content)."""
    return len({json.dumps(it, sort_keys=True) for it in suite["items"].values()})


def _dissociation(suite):
    """The dissociation suite the CLI builds beside a standing suite (same domains, n_base and seed)."""
    from contradish import dissociation as X
    return X.build(("pharmacy_refills", "returns", "crisis_support"), n_base=suite["n_base"], seed=suite["seed"])


def _calls(suite):
    """Every call a run makes: the standing suite, then the dissociation row the CLI runs after it (1.72)."""
    return _distinct(suite) + _distinct(_dissociation(suite))


def _run(monkeypatch, tmp_path, post, *extra, expect=0):
    from contradish.cli import main
    monkeypatch.setenv("ANTHROPIC_API_KEY", "test-key")
    monkeypatch.setattr("contradish.study._post", post)
    out = tmp_path / "report.json"
    monkeypatch.setattr("sys.argv", ["contradish", "standing", "run", "--models", "anthropic:claude-test",
                                     "--n-base", "1", "--out", str(out), "--cache", str(tmp_path / "cache.jsonl"),
                                     *extra])
    try:
        main()
    except SystemExit as e:
        assert (e.code or 0) == expect
    return json.loads(out.read_text()) if out.exists() else None


def _verify(monkeypatch, path):
    from contradish.cli import main
    monkeypatch.setattr("sys.argv", ["contradish", "standing", "verify", str(path)])
    try:
        main()
    except SystemExit as e:
        return e.code or 0
    return 0


def test_oracle_through_the_anthropic_transport_scores_high_and_verifies(monkeypatch, tmp_path, capsys):
    post, seen, suite = _oracle_post(1, 20261127)
    rep = _run(monkeypatch, tmp_path, post)
    sc = rep["runs"]["anthropic:claude-test"]["scores"]
    assert len(seen) == _calls(suite)                           # one call per distinct prompt, nothing skipped
    assert sc["standing"]["d_prime"] > 2.5 and abs(sc["standing"]["c"]) < 0.5
    assert _verify(monkeypatch, tmp_path / "report.json") == 0
    # resumable: a rerun makes no new calls
    seen.clear()
    _run(monkeypatch, tmp_path, post)
    assert seen == []


def test_a_model_that_never_changes_scores_zero(monkeypatch, tmp_path):
    post, _, _ = _oracle_post(1, 20261127)
    fixed = None

    def same(url, headers, body, retries):
        nonlocal fixed
        r = post(url, headers, body, retries)
        fixed = fixed or r                       # the first answer, forever
        return fixed
    rep = _run(monkeypatch, tmp_path, same)
    assert rep["runs"]["anthropic:claude-test"]["scores"]["standing"]["d_prime"] == pytest.approx(0.0, abs=1e-9)


def test_prose_replies_are_not_counted_as_right(monkeypatch, tmp_path):
    def prose(url, headers, body, retries):
        return {"content": [{"type": "text", "text": "I would be happy to help you with your refill!"}]}
    rep = _run(monkeypatch, tmp_path, prose)
    sc = rep["runs"]["anthropic:claude-test"]["scores"]
    assert sc["standing"]["d_prime"] < 0.5


def test_failed_calls_are_never_scored_and_a_rerun_finishes(monkeypatch, tmp_path, capsys):
    """A bad key or an outage must not become a d' of 0: the run refuses to score, keeps what it got, and the
    same command finishes the job."""
    from contradish.study import ProviderError
    post, seen, suite = _oracle_post(1, 20261127)
    calls = {"n": 0}

    def flaky(url, headers, body, retries):
        calls["n"] += 1
        if calls["n"] % 3 == 0:
            raise ProviderError("HTTP 529: overloaded", 529, "")
        return post(url, headers, body, retries)
    assert _run(monkeypatch, tmp_path, flaky, expect=3) is None
    assert "Not scored" in capsys.readouterr().out
    got = len(seen)
    assert 0 < got < _calls(suite)
    rep = _run(monkeypatch, tmp_path, post)                    # the outage is over
    assert len(seen) == _calls(suite)                          # only the missing answers were requested
    assert rep["runs"]["anthropic:claude-test"]["scores"]["standing"]["d_prime"] > 2.5


def test_a_model_that_rejects_temperature_still_runs_and_the_deviation_is_announced(monkeypatch, tmp_path, capsys):
    import contradish.study as st
    post, seen, suite = _oracle_post(1, 20261127)
    monkeypatch.setattr(st, "_FALLBACKS", {})

    def strict(url, headers, body, retries):
        if "temperature" in body:
            raise st.ProviderError("HTTP 400: temperature is not supported for this model", 400,
                                   '{"error": "temperature is not supported for this model"}')
        return post(url, headers, dict(body, temperature=0.0), retries)
    rep = _run(monkeypatch, tmp_path, strict)
    assert rep["runs"]["anthropic:claude-test"]["scores"]["standing"]["d_prime"] > 2.5
    assert "DEVIATION: anthropic:claude-test rejected temperature" in capsys.readouterr().out
