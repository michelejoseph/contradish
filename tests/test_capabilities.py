import importlib
import json
import os
import subprocess
import sys

import pytest

from contradish import capabilities as C

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def _strip_version(d):
    d = dict(d)
    d.pop("version", None)
    return d


def test_manifest_file_is_regenerated():
    on_disk = json.load(open(os.path.join(ROOT, "capabilities.json"), encoding="utf-8"))
    assert _strip_version(on_disk) == _strip_version(json.loads(C.dumps())), \
        "regenerate: contradish capabilities --json > capabilities.json"


def test_everything_named_exists():
    from contradish import mcp_server as M
    tools = {t["name"] for t in M.TOOLS}
    for c in C.CAPABILITIES:
        for t in c["mcp_tools"]:
            assert t in tools, t
        for dotted in c["python"]:
            mod, attr = dotted.rsplit(".", 1)
            assert hasattr(importlib.import_module(mod), attr), dotted
        for p in c["docs"] + [c["input_schema"], c["example"]]:
            if p:
                assert os.path.exists(os.path.join(ROOT, p)), p
        for cmd in c["cli"]:
            if cmd.startswith("contradish "):
                sub = cmd.split()[1]
                r = subprocess.run([sys.executable, "-m", "contradish.cli", sub, "--help"], capture_output=True,
                                   cwd=ROOT, env=dict(os.environ, PYTHONPATH=ROOT))
                assert r.returncode == 0, cmd
    ids = {r["id"] for r in json.load(open(os.path.join(ROOT, "results", "index.json")))["results"]}
    from contradish.trial import run  # noqa: F401  (the trial claims are named below)
    claims = {"carry-vs-baselines", "seal-tamper", "authority-objects", "theory", "register-compression",
              "real-model-results-rederive"}
    for c in C.CAPABILITIES:
        assert set(c["evidence"]["results"]) <= ids
        assert set(c["evidence"]["trial"]) <= claims


def test_results_index_hashes_and_paths():
    import hashlib
    idx = json.load(open(os.path.join(ROOT, "results", "index.json"), encoding="utf-8"))
    for r in idx["results"]:
        data = open(os.path.join(ROOT, r["report"]), "rb").read()
        assert hashlib.sha256(data).hexdigest() == r["report_sha256"], r["id"]


def test_schemas_valid_and_match_examples():
    js = pytest.importorskip("jsonschema")
    from contradish import corroboration, survival
    sch = lambda n: json.load(open(os.path.join(ROOT, "schemas", n), encoding="utf-8"))  # noqa: E731
    for n in os.listdir(os.path.join(ROOT, "schemas")):
        js.Draft202012Validator.check_schema(sch(n))
    js.validate(json.loads(C.dumps()), sch("capabilities-1.schema.json"))
    js.validate(json.load(open(os.path.join(ROOT, "results", "index.json"))), sch("results-1.schema.json"))
    for _, g, _ in corroboration.demo():
        js.validate(g, sch("provenance-1.schema.json"))
    from contradish import certainty
    for _, h in certainty.demo():
        js.validate(h, sch("certainty-1.schema.json"))
    for _, s in survival.demo():
        js.validate(s, sch("survival-1.schema.json"))
    from contradish import carry_test
    js.validate(carry_test.cases(2)[0], sch("carry-source-1.schema.json"))


@pytest.mark.parametrize("name", sorted(f for f in os.listdir(os.path.join(ROOT, "examples", "verify"))
                                        if f.endswith(".py")))
def test_examples_run(name):
    r = subprocess.run([sys.executable, os.path.join(ROOT, "examples", "verify", name)], capture_output=True,
                       text=True, cwd=ROOT, env=dict(os.environ, PYTHONPATH=ROOT), timeout=300)
    assert r.returncode == 0, r.stdout[-2000:] + r.stderr[-2000:]


def test_trial_passes():
    from contradish import trial
    t = trial.run()
    assert t["passed"], [c for c in t["claims"] if not c["passed"]]
    js = pytest.importorskip("jsonschema")
    js.validate(t, json.load(open(os.path.join(ROOT, "schemas", "trial-1.schema.json"))))
