"""The determinism contract (docs/DETERMINISM.md), enforced.

  D1  byte-identical    the deterministic commands write the same bytes under any hash seed, time zone and locale
  D2  pinned            those bytes match the digests in conformance/golden.json: a change to any output is a
                        deliberate, reviewed change to that file (CONTRADISH_UPDATE_GOLDEN=1 rewrites it)
  D3  no clock, no network, no entropy
                        no module the deterministic commands load calls the wall clock, opens a socket or URL,
                        or draws unseeded randomness (checked on the syntax of every module they actually load)
  D4  no dependencies   the package installs nothing else
"""
import hashlib
import json
import os
import subprocess
import sys

import pytest

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GOLDEN = os.path.join(HERE, "conformance", "golden.json")
FIXTURE = os.path.join(HERE, "tests", "fixtures", "ci_repo")
ENVS = [{"PYTHONHASHSEED": "0", "TZ": "UTC", "LC_ALL": "C.UTF-8"},
        {"PYTHONHASHSEED": "4242", "TZ": "Asia/Tokyo", "LC_ALL": "C"},
        {"PYTHONHASHSEED": "random", "TZ": "America/Denver", "LC_ALL": "POSIX"}]
WRITTEN = os.path.join(HERE, "contradish", "templates", "example_policy.policy.md")
COMMANDS = [["check"], ["lint", "example"], ["lint", WRITTEN], ["ci", FIXTURE, "--json", "ci/r.json", "--sarif", "ci/r.sarif",
                                             "--junit", "ci/r.xml", "--summary", "ci/s.md"]]


def _run(tmp, env):
    """Every deterministic command in a fresh directory; sha256 of every file written, and of stdout."""
    out = {}
    for argv in COMMANDS:
        e = dict(os.environ, PYTHONPATH=HERE, **env)
        for k in ("GITHUB_STEP_SUMMARY", "GITHUB_ACTIONS", "GITHUB_WORKSPACE"):
            e.pop(k, None)      # on GitHub, ci also prints annotations to stdout, on purpose (DETERMINISM.md)
        p = subprocess.run([sys.executable, "-m", "contradish"] + argv, cwd=tmp, env=e, capture_output=True,
                           timeout=600)
        out["stdout: contradish " + " ".join(os.path.basename(x) for x in argv[:2])] = hashlib.sha256(p.stdout.replace(HERE.encode(), b"<repo>")).hexdigest()
    for d, _, files in os.walk(tmp):
        for f in files:
            p = os.path.join(d, f)
            data = open(p, "rb").read()
            if p.endswith(".sarif"):                  # the tool version is the only field allowed to move
                from contradish import __version__
                data = data.replace(f'"{__version__}"'.encode(), b'"<version>"')
            out[os.path.relpath(p, tmp).replace(os.sep, "/")] = hashlib.sha256(data).hexdigest()
    return dict(sorted(out.items()))


@pytest.fixture(scope="module")
def runs(tmp_path_factory):
    return [_run(str(tmp_path_factory.mktemp(f"env{i}")), env) for i, env in enumerate(ENVS)]


def test_d1_byte_identical_under_any_seed_zone_and_locale(runs):
    assert len(runs[0]) >= 9
    for r in runs[1:]:
        assert r == runs[0], {k: (runs[0].get(k), r.get(k)) for k in set(r) | set(runs[0]) if runs[0].get(k) != r.get(k)}


def test_d2_outputs_match_the_pinned_digests(runs):
    if os.environ.get("CONTRADISH_UPDATE_GOLDEN") == "1":
        with open(GOLDEN, "w", encoding="utf-8") as f:
            json.dump({"$comment": "sha256 of every output of the deterministic commands on fixed inputs "
                                   "(tests/test_determinism.py). A change here is a change to what contradish "
                                   "outputs: review it, and say why in the changelog.",
                       "python_independent": True, "digests": runs[0]}, f, indent=1, sort_keys=True)
            f.write("\n")
    with open(GOLDEN, encoding="utf-8") as f:
        want = json.load(f)["digests"]
    assert runs[0] == want, sorted(k for k in set(want) | set(runs[0]) if want.get(k) != runs[0].get(k))


TRACER = r"""
import sys, json, os, tempfile, random
PKG = os.path.dirname(os.path.abspath(sys.argv[1])) + os.sep + "contradish" + os.sep
BANNED = {("time", "time"), ("time", "time_ns"), ("posix", "urandom"), ("nt", "urandom"),
          ("datetime", "datetime.now"), ("datetime", "datetime.utcnow"), ("datetime", "datetime.today"),
          ("datetime", "date.today"), ("_socket", "socket.connect"), ("_socket", "getaddrinfo"),
          ("_socket", "socket.connect_ex"), ("_ssl", "_SSLContext._wrap_socket")}
seen = []

def caller_in_pkg(frame):
    f = frame
    while f is not None:
        fn = f.f_code.co_filename
        if fn.startswith(PKG):
            return fn[len(PKG):] + ":" + str(f.f_lineno)
        f = f.f_back
    return None

def prof(frame, event, arg):
    if event != "c_call":
        return
    owner = getattr(arg, "__self__", None)
    mod = getattr(arg, "__module__", None) or (owner.__module__ if isinstance(owner, type)
                                                else type(owner).__module__)
    name = getattr(arg, "__qualname__", getattr(arg, "__name__", ""))
    unseeded = getattr(arg, "__self__", None) is random._inst
    if (mod, name) in BANNED or unseeded:
        where = caller_in_pkg(frame)
        if where and not frame.f_code.co_filename.startswith(sys.prefix):
            seen.append(f"{where} {mod}.{name}" + (" (unseeded global random)" if unseeded else ""))

os.chdir(tempfile.mkdtemp())
from contradish.cli import main
cmds = json.loads(sys.argv[2])
planted = sys.argv[3] if len(sys.argv) > 3 else None
sys.setprofile(prof)
if planted:                                  # the tracer's own test: code attributed to the package
    exec(compile(planted, PKG + "planted.py", "exec"), {})
for argv in cmds:
    sys.argv = ["contradish"] + argv
    try:
        main()
    except SystemExit:
        pass
sys.setprofile(None)
print(json.dumps(sorted(set(seen))))
"""


def test_d3_no_clock_no_network_no_entropy_while_the_commands_run(tmp_path):
    """Every call the commands make into the wall clock, the OS entropy pool, the unseeded global random generator,
    or the network, from contradish code, is recorded by a profiler; there must be none."""
    script = tmp_path / "trace.py"
    script.write_text(TRACER)
    cmds = [c if c[0] != "ci" else ["ci", FIXTURE] for c in COMMANDS] + [["verify", os.path.join(
        FIXTURE, "certs", "good.json")]]
    p = subprocess.run([sys.executable, str(script), os.path.join(HERE, "x"), json.dumps(cmds)],
                       env=dict(os.environ, PYTHONPATH=HERE), capture_output=True, text=True, timeout=900)
    seen = json.loads(p.stdout.strip().splitlines()[-1])
    assert seen == [], seen


def test_d3_the_tracer_catches_what_it_must():
    planted = ("import time, os, random, datetime\n"
               "time.time()\nos.urandom(4)\nrandom.random()\ndatetime.datetime.now()\n"
               "random.Random(7).random()\n")                       # a seeded generator is fine
    import tempfile
    d = tempfile.mkdtemp()
    script = os.path.join(d, "trace.py")
    open(script, "w").write(TRACER)
    p = subprocess.run([sys.executable, script, os.path.join(HERE, "x"), "[]", planted],
                       env=dict(os.environ, PYTHONPATH=HERE), capture_output=True, text=True, timeout=300)
    seen = " ".join(json.loads(p.stdout.strip().splitlines()[-1]))
    for what in ("time.time", "urandom", "unseeded global random", "datetime.now"):
        assert what in seen, (what, seen)
    assert seen.count("planted.py") == 4


def test_d4_no_dependencies():
    txt = open(os.path.join(HERE, "pyproject.toml"), encoding="utf-8").read()
    assert "\ndependencies = []\n" in txt
