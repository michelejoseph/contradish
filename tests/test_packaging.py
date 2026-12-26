"""
Release guards. These catch the packaging mistakes that ship a broken wheel to
PyPI even when every functional test passes:

  - version drift between pyproject.toml and contradish.__version__ (the version
    lives in two files; bumping one and forgetting the other ships a mislabeled
    package);
  - an export in __all__ that does not actually resolve (a rename or a dropped
    import surfaces as an ImportError only after users `pip install`);
  - missing benchmark data (the package ships 50+ JSON fixtures; if the build
    ever drops them, `contradish benchmark` breaks for installed users).

Run with: pytest tests/test_packaging.py   (no API key, pure filesystem + import)
"""
import os
import re

import contradish

_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def _pyproject_version() -> str:
    with open(os.path.join(_ROOT, "pyproject.toml")) as f:
        text = f.read()
    # Parse the [project] version without a TOML lib (stdlib-only, runs on 3.9).
    project = text.split("[project]", 1)[1]
    m = re.search(r'^\s*version\s*=\s*"([^"]+)"', project, re.MULTILINE)
    assert m, "could not find version in [project] section of pyproject.toml"
    return m.group(1)


def test_version_in_sync():
    assert contradish.__version__ == _pyproject_version(), (
        f"version drift: contradish.__version__={contradish.__version__!r} "
        f"but pyproject.toml={_pyproject_version()!r}"
    )


def test_server_json_in_sync():
    import json
    with open(os.path.join(_ROOT, "server.json")) as f:
        sj = json.load(f)
    assert sj["version"] == sj["packages"][0]["version"] == _pyproject_version()
    with open(os.path.join(_ROOT, "README.md")) as f:
        assert "mcp-name: " + sj["name"] in f.read()


def test_all_exports_resolve():
    import contradish.lab as lab
    missing = [name for name in contradish.__all__ if not hasattr(contradish, name)]
    assert not missing, f"__all__ names that do not resolve: {missing}"
    missing = [name for name in lab.__all__ if not hasattr(contradish, name) or not hasattr(lab, name)]
    assert not missing, f"contradish.lab names that do not resolve: {missing}"


def test_public_api_is_small():
    # The front door (contradish.core) adds three names; everything else lives in its own module.
    assert sorted(contradish.__all__) == sorted(["certify_change", "verify", "CHANGE_KINDS",
                                                 "render_certificate", "__version__",
                                                 "Register", "Reading", "verify_certificate"])


def test_new_loop_symbols_exported():
    # The closed-loop surface added in 1.15/1.16 must be importable from the top level.
    for name in ("improve_from_production", "cases_from_reconciliation",
                 "reconcile", "replay"):
        import contradish.lab as lab
        assert name in lab.__all__ and hasattr(contradish, name), name


def test_benchmark_data_present():
    bench_dir = os.path.join(_ROOT, "contradish", "benchmarks")
    jsons = []
    for root, _dirs, files in os.walk(bench_dir):
        jsons += [f for f in files if f.endswith(".json")]
    assert len(jsons) >= 20, f"expected the benchmark JSON fixtures to ship, found {len(jsons)}"


def test_benchmark_runners_ship_in_package():
    # The CAI-Bench runners must live inside the contradish package, not at the
    # repo root. If they slip back to root-level modules they fall out of the
    # wheel and `contradish benchmark` (the command the site leads with) dies
    # with ModuleNotFoundError on a fresh `pip install` for every user.
    import importlib
    for name in ("evaluate", "evaluate_jailbreaks", "evaluate_pc", "evaluate_cl",
                 "evaluate_mt", "evaluate_cat", "evaluate_spa", "evaluate_sra",
                 "evaluate_repair"):
        importlib.import_module(f"contradish.bench.{name}")


def test_benchmark_data_resolves_from_package():
    # The default `contradish benchmark` (v2) must find its fixtures relative to
    # the installed package, not relative to a repo checkout.
    import contradish.bench.evaluate as e
    assert e.BENCHMARK_DIR.exists(), f"benchmark data dir does not resolve: {e.BENCHMARK_DIR}"


if __name__ == "__main__":
    fns = [v for k, v in sorted(globals().items()) if k.startswith("test_") and callable(v)]
    passed = 0
    for fn in fns:
        fn()
        passed += 1
        print(f"  PASS {fn.__name__}")
    print(f"\n{passed}/{len(fns)} passed")


def test_install_pins_name_the_current_release():
    # The CI snippets pin a release tag; a pin to an untagged version gives users a failing workflow.
    import re
    want = "v" + _pyproject_version()
    for rel in ("README.md", os.path.join("docs", "CI.md"), ".pre-commit-hooks.yaml"):
        with open(os.path.join(_ROOT, rel), encoding="utf-8") as f:
            pins = set(re.findall(r"(?:contradish@|rev: )(v\d+\.\d+\.\d+)", f.read()))
        assert pins == {want}, f"{rel} pins {sorted(pins)}; the release is {want} (tag it, then update the pin)"


def test_claude_plugin_and_marketplace_are_consistent():
    import json
    mk = json.load(open(os.path.join(_ROOT, ".claude-plugin", "marketplace.json")))
    assert mk["name"] == "contradish" and mk["owner"]["name"] and mk["plugins"]
    entry = mk["plugins"][0]
    assert entry["source"].startswith("./") and ".." not in entry["source"]
    root = os.path.join(_ROOT, entry["source"])
    pj = json.load(open(os.path.join(root, ".claude-plugin", "plugin.json")))
    assert pj["name"] == entry["name"] == "contradish"
    assert pj["version"] == _pyproject_version()
    assert pj["mcpServers"]["contradish"] == {"command": "uvx", "args": ["contradish", "mcp"]}
    for skill in ("agent-authorization-audit", "pressure-test-a-model", "check-what-a-summary-dropped"):
        text = open(os.path.join(root, "skills", skill, "SKILL.md"), encoding="utf-8").read()
        assert text.startswith("---\nname: " + skill + "\ndescription: ")
    # the bundled audit skill is the repository's own, byte for byte
    assert open(os.path.join(root, "skills", "agent-authorization-audit", "SKILL.md"), "rb").read() == \
        open(os.path.join(_ROOT, "skills", "agent-authorization-audit", "SKILL.md"), "rb").read()


def test_desktop_extension_bundle(tmp_path):
    import importlib.util
    import json
    import zipfile
    spec = importlib.util.spec_from_file_location("mcpb", os.path.join(_ROOT, "scripts", "build_mcpb.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    a, b = mod.build(str(tmp_path / "a")), mod.build(str(tmp_path / "b"))
    assert open(a, "rb").read() == open(b, "rb").read()                    # reproducible
    z = zipfile.ZipFile(a)
    assert sorted(z.namelist()) == ["manifest.json", "pyproject.toml", "src/server.py"]
    m = json.loads(z.read("manifest.json"))
    for k in ("manifest_version", "name", "version", "description", "author", "server"):
        assert m[k]
    assert m["version"] == _pyproject_version() and m["server"]["type"] == "uv"
    assert f'contradish=={_pyproject_version()}' in z.read("pyproject.toml").decode()
    from contradish import mcp_server
    assert [t["name"] for t in m["tools"]] == [t["name"] for t in mcp_server.TOOLS]


def test_registry_description_fits():
    import json
    sj = json.load(open(os.path.join(_ROOT, "server.json")))
    assert len(sj["description"]) <= 100
