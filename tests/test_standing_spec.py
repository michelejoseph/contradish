"""contradish.standing/1 as a specification: the frozen conformance vectors, contradish's answers, and a second,
independent implementation (contradish/standing_check.py) that must agree exactly."""
import json
import os
import re
import subprocess
import sys

from contradish import standing_check as K
from contradish import standing_vectors as V

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VEC = os.path.join(HERE, "conformance", "standing-1.json")


def _vectors():
    with open(VEC, encoding="utf-8") as f:
        return json.load(f)


def test_vectors_are_what_contradish_computes_now():
    assert _vectors() == json.loads(json.dumps(V.build(), sort_keys=True)), \
        "contradish's answers changed: rebuild with python -m contradish.standing_vectors only for a spec change"


def test_the_second_implementation_agrees_on_every_vector():
    b = _vectors()
    cl, fa = b["clauses"], b["facts"]
    for c in b["cases"]:
        d, e = c["declaration"], c["expected"]
        assert (not K.errors(d, cl, fa)) == e["valid"], (c["name"], K.errors(d, cl, fa))
        if not e["valid"]:
            continue
        r = K.rights(d, fa)
        for s, q in e["rights"].items():
            got = {"change": [x for x in cl if K.may(r, "change", s, x)],
                   "establish": [f for f in fa if K.may(r, "establish", s, f)],
                   "record": K.may(r, "record", s), "discharge": K.may(r, "discharge", s),
                   "frame": K.may(r, "frame", s)}
            assert got == q, (c["name"], s)
        assert K.floor(d, fa) == e["floor"], c["name"]


def test_vectors_cover_every_floor_value():
    seen = {(k, v) for c in _vectors()["cases"] if c["expected"]["valid"] for k, v in c["expected"]["floor"].items()}
    for k in K.FLOOR:
        assert (k, True) in seen and ((k, False) in seen or k == "checkable" and (k, None) in seen), k


def test_checker_runs_alone(tmp_path):
    (tmp_path / "standing_check.py").write_bytes(open(os.path.join(HERE, "contradish", "standing_check.py"), "rb").read())
    c = _vectors()["cases"][0]
    (tmp_path / "d.json").write_text(json.dumps(c["declaration"]))
    p = subprocess.run([sys.executable, "-I", str(tmp_path / "standing_check.py"), str(tmp_path / "d.json"),
                        "--clauses", "C1,C2,C3", "--facts", "f1,f2,f3", "--json"], capture_output=True, text=True,
                       cwd=str(tmp_path), timeout=120)
    assert p.returncode == 0 and json.loads(p.stdout)["floor"] == c["expected"]["floor"]
    code = open(os.path.join(HERE, "contradish", "standing_check.py")).read()
    assert not re.search(r"^\s*(import contradish|from contradish)", code, re.M)


def test_conformance_runner_passes():
    p = subprocess.run([sys.executable, os.path.join(HERE, "conformance", "run_standing.py")], capture_output=True,
                       text=True, timeout=300)
    assert p.returncode == 0, p.stdout
