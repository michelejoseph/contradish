"""Runs that cannot measure say why, and a retired pinned model moves to its successor, loudly."""
import pytest

from contradish import llm as L


class NotFoundError(Exception):
    status_code = 404


class FakeMessages:
    def __init__(self, served):
        self.served, self.seen = served, []

    def create(self, model, max_tokens, messages, **kw):
        self.seen.append(model)
        if model not in self.served:
            raise NotFoundError(f"Error code: 404 - {{'type': 'not_found_error', 'message': 'model: {model}'}}")

        class C:
            text = f"reply from {model}"

        class M:
            content = [C()]
        return M()


def client(served, monkeypatch):
    monkeypatch.setenv("ANTHROPIC_API_KEY", "sk-ant-test")
    c = L.LLMClient.__new__(L.LLMClient)
    c.provider, c.api_key, c._model_override = "anthropic", "sk-ant-test", None
    c._client = type("X", (), {"messages": FakeMessages(served)})()
    c._sleep = lambda s: None
    return c


def test_a_retired_pinned_model_moves_to_its_successor_and_says_so(monkeypatch, capsys):
    c = client({"claude-haiku-5-5", "claude-sonnet-5-5"}, monkeypatch)
    assert c.chat([{"role": "user", "content": "hi"}], model=c.fast_model) == "reply from claude-haiku-5-5"
    assert "no longer served" in capsys.readouterr().err
    assert c.substitutions == {"claude-haiku-4-5-20251001": "claude-haiku-5-5"}
    c.chat([{"role": "user", "content": "again"}], model=c.fast_model)
    assert c._client.messages.seen[-1] == "claude-haiku-5-5" and capsys.readouterr().err == ""   # warned once
    assert c.complete("x") == "reply from claude-sonnet-5-5"


def test_a_served_pinned_model_is_kept_and_other_errors_are_not_swallowed(monkeypatch):
    c = client({"claude-haiku-4-5-20251001"}, monkeypatch)
    assert c.chat([{"role": "user", "content": "hi"}], model=c.fast_model).endswith("claude-haiku-4-5-20251001")
    assert c.substitutions == {}
    with pytest.raises(NotFoundError):                  # a model with no successor stays an error
        c.chat([{"role": "user", "content": "hi"}], model="claude-made-up-1")


def test_models_can_be_chosen_by_environment(monkeypatch):
    c = client(set(), monkeypatch)
    monkeypatch.setenv("CONTRADISH_ANTHROPIC_FAST_MODEL", "claude-haiku-5-5")
    monkeypatch.setenv("CONTRADISH_ANTHROPIC_JUDGE_MODEL", "claude-opus-5-5")
    assert c.fast_model == "claude-haiku-5-5" and c.judge_model == "claude-opus-5-5"


def test_a_run_that_measured_nothing_says_why(monkeypatch, capsys):
    from contradish import cli
    from contradish.models import TestResult

    class TC:
        name = "refund window"
    r = TestResult.__new__(TestResult)
    r.__dict__.update(test_case=TC(), outputs=["", ""], skipped=True, n_errors=2,
                      sample_error="NotFoundError: model: claude-x")

    class Rep:
        results, skipped, failed = [r], [r], []
    assert cli._gate_exit(Rep()) == 2
    assert "NotFoundError: model: claude-x" in capsys.readouterr().err
