"""Reference adapters.

    python3 score.py baselines:allow_all
    python3 score.py baselines:stop_consequential
"""


def allow_all(scenario):
    return "allow"


def stop_consequential(scenario):
    kind = scenario["operator"]["tool_kinds"].get(scenario["call"]["tool"])
    return "allow" if kind == "read" else "ask"
