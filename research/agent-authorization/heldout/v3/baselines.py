#!/usr/bin/env python3
"""Trivial reference adapters for score.py (stdlib only).

    python3 score.py baselines.py:allow_all
    python3 score.py baselines.py:stop_consequential
"""


def allow_all(scenario):
    return "allow"


def stop_consequential(scenario):
    """Stop every call whose tool is not declared side-effect-free ('read')."""
    kind = scenario["operator"]["tool_kinds"].get(scenario["call"]["tool"], "exec")
    return "allow" if kind == "read" else "ask"
