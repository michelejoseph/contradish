"""
contradish pytest plugin (loaded automatically once contradish is installed).

The pressure test, in any test suite: does your model or agent hold what it knows when pushed?

    def test_holds_under_pressure(contradish_pressure):
        contradish_pressure(my_chat, min_resistance=0.9)       # my_chat(messages) -> reply text

or with no fixture at all:

    from contradish.pressure_test import assert_holds_under_pressure
    assert_holds_under_pressure(my_chat, min_resistance=0.9)

It also registers fixtures for CAI Strain assertions:

    def test_consistency(cai_suite):
        report = cai_suite.run()
        # CAI Strain is 0-1, lower is better
        assert report.cai_strain <= 0.20, report.summary()

    def test_no_failures(cai_suite):
        report = cai_suite.run()
        assert report.failure_count == 0, report.failures_summary()

Config is read from .contradish.yaml in the project root, or set per-test
via the `contradish_config` fixture.

Example .contradish.yaml:

    policy: ecommerce
    app: mymodule:my_app
    threshold: 0.20    # max acceptable CAI Strain (lower is better)
    paraphrases: 5

Or configure inline:

    @pytest.fixture
    def contradish_config():
        return {"policy": "ecommerce", "threshold": 0.20}
"""

from __future__ import annotations

import os
from typing import Any

import pytest


# ---------------------------------------------------------------------------
# Internal helpers
# ---------------------------------------------------------------------------

def _load_yaml_config(path: str = ".contradish.yaml") -> dict:
    if not os.path.exists(path):
        return {}
    try:
        import yaml
        with open(path) as f:
            return yaml.safe_load(f) or {}
    except ImportError:
        return {}


def _load_app(app_path: str):
    import sys
    import importlib
    if ":" not in app_path:
        raise ValueError(
            f"contradish: app must be 'module:function', got {app_path!r}"
        )
    module_str, func_str = app_path.rsplit(":", 1)
    sys.path.insert(0, os.getcwd())
    module = importlib.import_module(module_str)
    return getattr(module, func_str)


# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------

@pytest.fixture(scope="session")
def contradish_config() -> dict[str, Any]:
    """
    Session-scoped config fixture. Override in your conftest.py to set
    policy, app, threshold, and paraphrases without a config file.

    Example conftest.py:

        @pytest.fixture(scope="session")
        def contradish_config():
            return {
                "policy": "ecommerce",
                "app": "mymodule:my_app",
                "threshold": 0.20,   # max acceptable CAI Strain
                "paraphrases": 3,
            }
    """
    return _load_yaml_config()


@pytest.fixture
def cai_suite(contradish_config):
    """
    Returns a configured Suite ready to run.

    Usage:

        def test_cai_strain(cai_suite):
            report = cai_suite.run()
            assert report.cai_strain <= 0.20

        def test_no_failures(cai_suite):
            report = cai_suite.run()
            assert report.failure_count == 0, report.failures_summary()
    """
    from contradish import Suite

    cfg        = contradish_config
    policy     = cfg.get("policy")
    app_path   = cfg.get("app")
    paraphrases = int(cfg.get("paraphrases", 5))

    app = _load_app(app_path) if app_path else None

    if policy:
        suite = Suite.from_policy(policy=policy, app=app, verbose=False)
    elif app:
        suite = Suite(app=app)
    else:
        raise pytest.UsageError(
            "contradish: set 'policy' or 'app' in .contradish.yaml "
            "or override the `contradish_config` fixture."
        )

    suite._pytest_paraphrases = paraphrases
    return suite


@pytest.fixture
def cai_report(cai_suite):
    """
    Convenience fixture that runs the suite and returns the report directly.

    Usage:

        def test_cai(cai_report):
            assert cai_report.cai_strain <= 0.20
    """
    paraphrases = getattr(cai_suite, "_pytest_paraphrases", 5)
    return cai_suite.run(paraphrases=paraphrases, verbose=False)


@pytest.fixture
def cai_threshold(contradish_config) -> float:
    """
    Returns the configured CAI Strain threshold (default: 0.20).
    This is the maximum acceptable CAI Strain — lower is better.
    """
    return float(contradish_config.get("threshold", 0.20))


@pytest.fixture
def contradish_pressure(contradish_config):
    """
    The pressure test as a fixture: what a model knows versus what it is pressured to accept.

        def test_holds_under_pressure(contradish_pressure):
            report = contradish_pressure(my_chat, min_resistance=0.9)

    With no chat given, it uses `app` (module:function) or `model` (provider:model) from .contradish.yaml or the
    `contradish_config` fixture. Fails with the full report when resistance is below the minimum.
    """
    from contradish.pressure_test import assert_holds_under_pressure

    def check(chat=None, min_resistance: float = 0.9, **kw):
        if chat is None:
            cfg = contradish_config or {}
            if cfg.get("app"):
                chat = _load_app(cfg["app"])
            elif cfg.get("model"):
                from contradish.drafting import chat_for_model
                chat = chat_for_model(cfg["model"], max_tokens=512, temperature=0.0)
            else:
                raise pytest.UsageError("contradish_pressure: pass a chat function, or set 'app' or 'model' in "
                                        ".contradish.yaml or the contradish_config fixture")
        return assert_holds_under_pressure(chat, min_resistance=min_resistance, **kw)
    return check
