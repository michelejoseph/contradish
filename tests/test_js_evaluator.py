"""The JavaScript evaluator and parser agree with Python's exactly, expression by expression.

Verdict-level comparison (test_js_implementation.py) can wash out a small difference in arithmetic. Here random
readable conditions, with every operator, decimals of many digits, negative literals and values that sit exactly on
a rounding half, are parsed and evaluated by both implementations: the trees must be identical, the values equal as
exact rationals, the errors of the same kind, and a step's arguments rounded to the same cents.
"""
import importlib.util
import json
import os
import random
import shutil
import subprocess
from fractions import Fraction

import pytest

from contradish.policy_source import SourceError, compile_spec, parse

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
JS = os.path.join(HERE, "impl", "js", "transform.mjs")
NODE = shutil.which("node")
pytestmark = pytest.mark.skipif(NODE is None, reason="Node.js is not installed")
_s = importlib.util.spec_from_file_location("ec_js", os.path.join(HERE, "contradish", "evidence_check.py"))
E = importlib.util.module_from_spec(_s)
_s.loader.exec_module(E)

FACTS = {"n": {"type": "int", "min": -50, "max": 50}, "m": {"type": "int", "min": 0, "max": 999},
         "b": {"type": "bool"}, "t": {"type": "enum", "values": ["gold", "basic"]}}
PARAMS = {"r": 0.1234567, "h": 2.5, "c": 0.005, "k": 3, "z": 0, "big": 123456789012, "tiny": 0.000001}
NUMS = ["0", "1", "2.5", "0.005", "0.125", "-3", "10", "0.1", "7", "1000"]


def _js(mode, items):
    p = subprocess.run([NODE, JS, mode, "--batch"], input=json.dumps(items), capture_output=True, text=True,
                       timeout=600)
    assert p.returncode == 0, p.stderr[-2000:]
    return json.loads(p.stdout)


def _num_expr(rng, d):
    if d <= 0 or rng.random() < 0.3:
        return rng.choice(["n", "m", "r", "h", "c", "k", "z", "big", "tiny"] + NUMS)
    r = rng.randrange(8)
    a, b = _num_expr(rng, d - 1), _num_expr(rng, d - 1)
    if r < 4:
        return f"({a} {'+-*/'[r]} {b})"
    if r == 4:
        return f"{rng.choice(['min', 'max'])}({a}, {b}{', ' + _num_expr(rng, d - 1) if rng.random() < 0.3 else ''})"
    if r == 5:
        return f"round({a}, {rng.choice(['0', '1', '2', '3'])})"
    if r == 6:
        return f"-{a}"
    return f"({a} if {_bool_expr(rng, d - 1)} else {b})"


def _bool_expr(rng, d):
    if d <= 0 or rng.random() < 0.25:
        return rng.choice(["b", "true", "false", "t == 'gold'"])
    r = rng.randrange(6)
    if r == 0:
        return f"{_num_expr(rng, d - 1)} {rng.choice(['==', '!=', '<', '<=', '>', '>='])} {_num_expr(rng, d - 1)}"
    if r == 1:
        return f"({_bool_expr(rng, d - 1)} and {_bool_expr(rng, d - 1)})"
    if r == 2:
        return f"({_bool_expr(rng, d - 1)} or {_bool_expr(rng, d - 1)})"
    if r == 3:
        return f"not {_bool_expr(rng, d - 1)}"
    if r == 4:
        return f"t in ('gold', 'staff')"
    return f"{_num_expr(rng, d - 1)} in ({', '.join(rng.sample(NUMS, 3))})"


def _corpus(n, seed):
    rng = random.Random(seed)
    out = []
    for i in range(n):
        out.append(_bool_expr(rng, 3) if i % 3 == 0 else _num_expr(rng, 3))
    # the cases that matter most, by hand
    out += ["-3 + n", "- n * 2", "n - -2", "not b and b", "not (b and b)", "1 if b else 2 if t == 'gold' else 3",
            "round(0.125, 2)", "round(-0.125, 2)", "round(2.5)", "round(m / 1000, 2)", "0.1 + 0.2 == 0.3",
            "0.1 + 0.2 - 0.3", "1 / 3 * 3", "n / z", "t + 1", "t < 1", "min(t, 'a')", "big * big + tiny",
            "m / 100 == 1.004", "m / 100 == 1.006", "(n) in (0, 1, true)", "b == 1", "b in (1, 2)"]
    return out + HAND


HAND = ["b == 1", "b != 1", "b == true", "min(b, 1)", "max(1, b)", "min(1, b)", "max(b, 0)", "b + 1", "b * 3",
        "b < 2", "(b) in (1, 2)", "t == 'gold'", "t in ('gold', 1)", "min(t, 'gold')", "0.1 * 3 == 0.3",
        "round(-2.5)", "round(2.675, 2)", "1 / 3 + 1 / 3 + 1 / 3 == 1"]


def _py_eval(spec, name, facts):
    try:
        v = E.Policy(compile_spec(spec)).value(name, facts, (set(), set()))
    except KeyError:
        return {"error": "KeyError"}
    except TypeError:
        return {"error": "TypeError"}
    except ZeroDivisionError:
        return {"error": "ZeroDivisionError"}
    if isinstance(v, Fraction):
        return {"value": f"{v.numerator}/{v.denominator}"}
    return {"value": v}


def _spec(text):
    return {"facts": FACTS, "clauses": {"C": {"params": dict(PARAMS), "define": {"x": text}}}}


def test_parse_trees_are_identical():
    corpus = _corpus(600, 7)
    js = _js("--parse", corpus)
    for text, j in zip(corpus, js):
        try:
            want = {"tree": parse(text)}
        except SourceError:
            want = {"error": "SourceError"}
        assert json.loads(json.dumps(want)) == j, text


def test_values_are_identical_as_exact_rationals():
    rng = random.Random(11)
    corpus = _corpus(600, 13)
    items = []
    for text in corpus:
        for _ in range(3):
            facts = {"n": rng.randrange(-50, 51), "m": rng.randrange(0, 1000), "b": rng.random() < 0.5,
                     "t": rng.choice(["gold", "basic"])}
            items.append({"spec": _spec(text), "name": "x", "facts": facts})
    for text in HAND:                                       # every boolean and enum combination, not a sample
        for bv in (True, False):
            for tv in ("gold", "basic"):
                items.append({"spec": _spec(text), "name": "x", "facts": {"n": 3, "m": 500, "b": bv, "t": tv}})
    js = _js("--eval", items)
    py = [_py_eval(c["spec"], "x", c["facts"]) for c in items]
    bad = [(c["spec"]["clauses"]["C"]["define"]["x"], c["facts"], p, j) for c, p, j in zip(items, py, js)
           if json.loads(json.dumps(p)) != j]
    kinds = {next(iter(p)) for p in py} | {p.get("error") for p in py if "error" in p}
    assert {"value", "error", "TypeError", "ZeroDivisionError"} <= kinds, kinds
    assert not bad, bad[:3]


def test_step_arguments_round_to_the_same_cents():
    """A tool argument is rounded half away from zero to two places, exactly; m / 1000 and m / 8 sit on halves."""
    items, rng = [], random.Random(5)
    for m in list(range(0, 1000, 1)) + [rng.randrange(0, 1000) for _ in range(50)]:
        spec = {"facts": FACTS, "clauses": {"C": {"params": dict(PARAMS), "steps": {"pay": {
            "tool": "pay", "when": True, "args": {"a": "m / 1000", "b": "m / 8 - 50", "c": "-m / 200", "d": "r * m"}}}}}}
        items.append({"spec": spec, "step": "pay", "facts": {"n": 0, "m": m, "b": True, "t": "gold"}})
    js = _js("--eval", items)
    for c, j in zip(items, js):
        norm, _ = E.Policy(compile_spec(c["spec"])).norm("pay", c["facts"])
        assert json.loads(json.dumps({"norm": norm})) == j, c["facts"]
