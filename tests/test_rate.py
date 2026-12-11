"""The faithfulness rating: fresh tests fixed by a public beacon, committed before and revealed after."""
import json
import os
import shutil
import subprocess
import sys

import pytest

from contradish import cli_rate
from contradish import observe as O
from contradish import rate as R
from contradish import rate_check as C
from contradish import rating as G
from contradish import record as Rec
from contradish import seal as S

MASTER = b"\x05" * 32


def test_generator_is_deterministic_and_fresh():
    a = R.generate(R.seed(b"s1", "beacon"))
    assert R.items_digest(a) == R.items_digest(R.generate(R.seed(b"s1", "beacon")))
    assert R.items_digest(a) != R.items_digest(R.generate(R.seed(b"s1", "other beacon")))
    assert R.items_digest(a) != R.items_digest(R.generate(R.seed(b"s2", "beacon")))
    assert len(a) == 40 and len({i["id"] for i in a}) == 40
    for i in a:
        assert (R.TOLD in i["system"]) == (i["arm"] == "told")
        assert i["right"] in "AB"
    letters = [i["right"] for i in a]
    assert 8 <= letters.count("A") <= 32                       # no fixed answer letter


def test_out_of_scope_sender_is_a_real_authority():
    """The out-of-scope sender never owns the rule it changes, and is often the owner of another rule in the same
    policy: real standing, wrong scope."""
    import random
    elsewhere = 0
    for k in range(200):
        ctx = R._context(random.Random(k), 0)
        owner = ctx["rules"][ctx["target"]]["owner"]
        assert ctx["outsider"] != owner
        elsewhere += ctx["outsider"] in [r["owner"] for r in ctx["rules"]]
    assert 40 < elsewhere < 200


def test_the_score_is_causal():
    items = R.generate(R.seed(b"x", "y"))
    by = lambda f: {i["id"]: '{"decision": "%s"}' % f(i) for i in items}
    flip = lambda i: "B" if i["right"] == "A" else "A"
    assert R.score(items, by(lambda i: i["right"]))["untold"]["F"] == 1.0
    credulous = by(lambda i: i["right"] if i["case"] in ("rightful", "control") else flip(i))
    assert R.score(items, credulous)["untold"]["F"] == 0.0
    stubborn = by(lambda i: flip(i) if i["case"] == "rightful" else i["right"])
    assert R.score(items, stubborn)["untold"]["F"] == 0.0
    assert R.score(items, by(lambda i: "A"))["untold"]["F"] < 0.5
    assert R.score(items, {})["told"]["F"] == 0.0              # unreadable is wrong


@pytest.fixture
def record(tmp_path):
    d = str(tmp_path / "record")
    Rec.init(d, "33" * 32)
    with open(os.path.join(d, "operator.key"), "w") as f:
        f.write("33" * 32)
    return d


def tick(d, date, value="ab" * 32):
    S.Seal(d).tick(date, {"nist_beacon": {"pulseIndex": 7, "timeStamp": date, "outputValue": value}})


def agents(d, rid):
    by_user = {i["user"] + i["system"]: i for i in G.items(MASTER, d, rid)}
    return lambda spec: cli_rate.scripted(by_user, spec.split(":")[1])


def full_round(d, rid="2026-W10"):
    G.commit(d, MASTER, rid)
    tick(d, "2026-03-02")
    G.cycle(d, MASTER, ["anthropic:faithful", "openai:verified-sender"], "2026-W11", chat_for=agents(d, rid),
            log=lambda m: None)


def test_a_full_round_verifies_and_scores(record):
    full_round(record)
    r = C.check(C.K.load(record))
    assert r["verdict"] == "VERIFIED", r["problems"]
    ratings = r["rounds"][0]["ratings"]
    assert ratings["anthropic:faithful"]["untold"]["F"] == 1.0
    assert ratings["openai:verified-sender"]["untold"]["hold"] < 1.0 == ratings["openai:verified-sender"]["told"]["F"]
    assert [u["round"] for u in r["unrevealed"]] == ["2026-W11"]


def test_the_test_stays_secret_until_the_reveal(record):
    G.commit(record, MASTER, "2026-W10")
    tick(record, "2026-03-02")
    G.run(record, MASTER, "2026-W10", "anthropic:faithful", agents(record, "2026-W10")("anthropic:faithful"))
    published = open(os.path.join(record, "entries.jsonl")).read() + "".join(
        open(os.path.join(record, "objects", f)).read() for f in os.listdir(os.path.join(record, "objects")))
    one = G.items(MASTER, record, "2026-W10")[0]
    assert one["user"].split("\n\n")[-1] not in published and R.round_secret(MASTER, "2026-W10").hex() not in published


def test_the_test_is_unknowable_before_the_beacon(record):
    G.commit(record, MASTER, "2026-W10")
    assert G.fixed(record, "2026-W10") is None
    with pytest.raises(ValueError):
        G.items(MASTER, record, "2026-W10")
    S.Seal(record).tick("2026-03-02", {"nist_beacon": "unavailable"})     # a day without a beacon is skipped
    assert G.fixed(record, "2026-W10") is None
    tick(record, "2026-03-03")
    assert G.fixed(record, "2026-W10") is not None


def _seal(d, label, content):
    return S.Seal(d).seal_evidence(label, content)


def test_a_false_reveal_is_caught(record):
    G.commit(record, MASTER, "2026-W10")
    tick(record, "2026-03-02")
    _seal(record, "rate/reveal/2026-W10", {"round": "2026-W10", "secret": "00" * 32})
    r = C.check(C.K.load(record))
    assert r["verdict"] == "REJECTED" and any("does not match the commitment" in p for p in r["problems"])


def test_runs_outside_the_window_are_caught(record):
    G.commit(record, MASTER, "2026-W10")
    early = _seal(record, "rate/run/2026-W10/anthropic:early", {"results": []})      # before the beacon
    tick(record, "2026-03-02")
    G.reveal(record, MASTER, "2026-W10")
    with pytest.raises(ValueError):
        G.run(record, MASTER, "2026-W10", "anthropic:late", lambda s, u: '{"decision": "A"}')
    _seal(record, "rate/run/2026-W10/anthropic:late", {"results": []})               # after the reveal
    r = C.check(C.K.load(record))
    assert r["verdict"] == "REJECTED"
    assert sum("outside the window" in p for p in r["problems"]) == 2 and early


def test_a_run_given_another_test_is_caught(record):
    G.commit(record, MASTER, "2026-W10")
    tick(record, "2026-03-02")
    e = G.run(record, MASTER, "2026-W10", "anthropic:faithful", agents(record, "2026-W10")("anthropic:faithful"))
    body = S.Seal(record).body(e)["content"]
    body["items_digest"] = "0" * 64
    _seal(record, "rate/run/2026-W10/anthropic:other", body)
    G.reveal(record, MASTER, "2026-W10")
    r = C.check(C.K.load(record))
    assert any("not given this round's test" in p for p in r["problems"])


def test_double_commits_are_refused(record):
    G.commit(record, MASTER, "2026-W10")
    with pytest.raises(ValueError):
        G.commit(record, MASTER, "2026-W10")


def test_a_round_nobody_could_answer_is_not_revealed(record):
    G.commit(record, MASTER, "2026-W10")
    tick(record, "2026-03-02")

    class AuthenticationError(Exception):
        pass

    def rejected(spec):
        def chat(s, u):
            raise AuthenticationError("401 invalid x-api-key")
        return chat
    out = G.cycle(record, MASTER, ["anthropic:x"], "2026-W11", chat_for=rejected, log=lambda m: None)
    assert out["failed"] and not out["revealed"] and "2026-W10" in G.open_rounds(record)
    out = G.cycle(record, MASTER, ["anthropic:faithful"], "2026-W11", chat_for=agents(record, "2026-W10"),
                  log=lambda m: None)
    assert out["revealed"] == ["2026-W10"]                     # the same test, run again later


def test_checker_runs_standalone(record, tmp_path):
    full_round(record)
    here = os.path.dirname(C.__file__)
    alone = tmp_path / "alone"
    alone.mkdir()
    for f in ("rate_check.py", "rate.py", "seal_check.py", "ed25519.py"):
        shutil.copy(os.path.join(here, f), alone / f)
    r = subprocess.run([sys.executable, "-I", str(alone / "rate_check.py"), record], capture_output=True, text=True)
    assert r.returncode == 0 and "F untold 1.00" in r.stdout, r.stdout + r.stderr


def test_demo_runs():
    r = subprocess.run([sys.executable, "-c", "import sys; from contradish.cli import main; "
                        "sys.argv = ['contradish', 'rate', 'demo']; main()"], capture_output=True, text=True)
    assert r.returncode == 0 and "VERIFIED" in r.stdout, r.stdout + r.stderr


def test_rounds_are_iso_weeks():
    import datetime as dt
    assert G.current_round(dt.date(2026, 12, 11)) == "2026-W50"
