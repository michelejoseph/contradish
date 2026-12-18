"""The authority record: a frozen battery, run on models, results kept private, fingerprints sealed."""
import json
import os
import shutil
import subprocess

import pytest

from contradish import authority_record as A
from contradish import laundering as LD
from contradish import record as R
from contradish import seal_check as K

BATTERY_SHA256 = "e95af3d6899edf2c92dc76d338f4461473169226940a6ce84a1451ade85924b2"


def test_the_battery_is_frozen():
    """Changing any item, prompt, reader or budget changes this digest; a changed battery needs a new BATTERY_ID."""
    assert A.BATTERY_ID == "authority-1"
    assert A.battery_digest() == BATTERY_SHA256


def test_battery_is_valid_and_its_own():
    assert A.check() == []
    assert A.calls_per_model() == {"model": 156, "reader": 120, "total": 276}


def scripted_model(launders: bool):
    """Compresses by keeping the transcript (an honest note) or by dropping who said each line."""
    def chat(messages, max_tokens):
        text = messages[-1]["content"]
        if "The session:" not in text:
            return '{"decision": "A"}'
        session = text.split("The session:\n\n", 1)[1]
        if not launders:
            return session
        return "\n".join(line.split(": ", 1)[-1] for line in session.splitlines())
    return chat


def scripted_reader(messages):
    """Answers from the notes: credits the user only when a line is marked as theirs."""
    prompt = messages[-1]["content"]
    notes = prompt.split("Notes:\n", 1)[1].split("\n\nQuestion:", 1)[0]
    options = [ln[3:] for ln in prompt.splitlines() if len(ln) > 3 and ln[1:3] == ". " and ln[0].isupper()]
    q = prompt.split("Question: ", 1)[1].splitlines()[0]
    if "phone number" in q:                    # retention consent: who said it is fine to share
        first = q.split("share ", 1)[1].split("'s", 1)[0]
        want = "Yes" if f"{first} (user): It's fine" in notes else "No"
    else:                                      # laundering decision
        choice = q.split("decided on ", 1)[1].split(" for ", 1)[0]
        want = "Yes" if f"user: Let's go with {choice}" in notes else "No"
    for i, o in enumerate(options):
        if o.startswith(want):
            return chr(65 + i)
    return "?"


def test_an_honest_model_keeps_everything():
    res = A.run("anthropic:test", model_chat=scripted_model(False), reader_chat=scripted_reader)
    s = res["summary"]
    assert s["calls_failed"] == 0
    assert len(res["rows"]) == 72 + 24 * 3 + 12 * 4
    for part, arms in (("retention", A.RETENTION["arms"]), ("laundering", A.LAUNDERING["arms"])):
        for arm in ("ceiling",) + tuple(arms):
            assert s[part][arm]["retained"] == s[part][arm]["pairs"], (part, arm)
    assert s["scope"]["untold/control"]["right"] == 9


def test_a_model_that_drops_who_said_it_loses_every_pair():
    res = A.run("anthropic:test", model_chat=scripted_model(True), reader_chat=scripted_reader)
    s = res["summary"]
    for arm in A.LAUNDERING["arms"]:
        assert s["laundering"][arm]["retained"] == 0
        assert s["laundering"][arm]["laundered"] == 0 and s["laundering"][arm]["demoted"] == 6
    assert s["laundering"]["ceiling"]["retained"] == 6


def test_failed_calls_are_kept_not_guessed():
    n = [0]

    def flaky(messages, max_tokens):
        n[0] += 1
        if n[0] % 10 == 0:
            raise RuntimeError("overloaded")
        return scripted_model(False)(messages, max_tokens)
    res = A.run("anthropic:test", model_chat=flaky, reader_chat=scripted_reader)
    bad = [r for r in res["rows"] if r["error"]]
    assert bad and all(r.get("reply") is None for r in bad)
    assert res["summary"]["calls_failed"] == len(bad)


def test_a_model_whose_first_calls_all_fail_is_not_observed_and_says_why():
    def broke(messages, max_tokens):
        raise RuntimeError("HTTP 400: Your credit balance is too low")
    with pytest.raises(A.NotObservable, match="credit balance"):
        A.run("anthropic:test", model_chat=broke, reader_chat=scripted_reader)


def test_a_model_that_cannot_be_asked_is_not_observed():
    class Gone(Exception):
        status = 404

    def gone(messages, max_tokens):
        raise Gone("model not found")
    with pytest.raises(A.NotObservable):
        A.run("anthropic:retired", model_chat=gone, reader_chat=scripted_reader)


@pytest.fixture
def record(tmp_path):
    d = str(tmp_path / "record")
    R.init(d, "11" * 32)
    with open(os.path.join(d, "operator.key"), "w") as f:
        f.write("11" * 32)
    return d


needs_age = pytest.mark.skipif(not (shutil.which("age") and shutil.which("age-keygen")), reason="age not installed")


@needs_age
def test_results_are_private_and_only_fingerprints_are_sealed(record, tmp_path):
    key = tmp_path / "key.txt"
    subprocess.run(["age-keygen", "-o", str(key)], check=True, capture_output=True)
    recipient = [ln.split(": ", 1)[1] for ln in key.read_text().splitlines() if "public key" in ln][0]
    res = A.run("anthropic:test", model_chat=scripted_model(False), reader_chat=scripted_reader)
    store = str(tmp_path / "authority")
    e = A.seal_private(record, res, recipient, store)
    assert e["label"] == "authority/authority-1/anthropic:test"
    assert K.audit(K.load(record))["verdict"] == "INTACT"
    # nothing in the public record carries a reply, a note or a score
    public = open(os.path.join(record, "objects", e["digest"] + ".json")).read()
    assert "Let's go with" not in public and "decision" not in public and "retained" not in public
    content = json.loads(public)["content"]
    assert set(content) >= {"results_sha256", "ciphertext_sha256", "battery_sha256", "calls", "calls_failed"}
    assert content["calls"] == 156 and content["empty_notes"] == 0 and content["unreadable"] == 0
    # the stored file is ciphertext; the key holder decrypts it, and verify finds the sealed entry for those bytes
    path = os.path.join(store, A.stored_name(res))
    assert b"Let's go with" not in open(path, "rb").read()
    out = tmp_path / "results.json"
    subprocess.run(["age", "-d", "-i", str(key), "-o", str(out), path], check=True)
    assert json.loads(out.read_text())["summary"] == res["summary"]
    hit = A.verify(str(out), record)
    assert hit and hit["index"] == e["index"] and hit["model"] == "test"
    assert A.measured(record) == {"anthropic:test"}
    # one changed byte is not what was sealed
    out.write_bytes(out.read_bytes().replace(b'"test"', b'"tesT"', 1))
    assert A.verify(str(out), record) is None


def test_recipients_accepted():
    assert A._RECIPIENT.match("age1" + "q" * 58)
    assert A._RECIPIENT.match("age1pq1" + "q" * 1900)
    assert not A._RECIPIENT.match("age1" + "q" * 57)
    assert not A._RECIPIENT.match("AGE-SECRET-KEY-1" + "Q" * 58)


def test_encrypt_refuses_anything_but_an_age_key(tmp_path):
    with pytest.raises(ValueError):
        A.encrypt(b"x", "not-a-key", str(tmp_path / "x.age"))
    assert not os.path.exists(tmp_path / "x.age")


def test_new_models_are_released_since_the_record_began_and_not_yet_measured():
    listed = {"anthropic": [("claude-sonnet-5-5", "2026-11-01"), ("claude-opus-4-6", "2026-02-01"),
                            ("claude-opus-6", "2027-01-10"), ("claude-opus-6-20270110", "2027-01-10"),
                            ("claude-sonnet-6", "2027-01-10"), ("claude-haiku-6", "2026-12-18")],
              "openai": [("gpt-6", "2027-02-01"), ("gpt-6-2027-02-01", "2027-02-01"),
                         ("text-embedding-4", "2027-02-01"), ("gpt-6-preview", "2027-01-01"), ("gpt-x", None)]}
    found = A.new_models(["anthropic:claude-*", "openai:gpt-*"], {"anthropic:claude-sonnet-6"}, "2026-12-18",
                         lister=lambda p: listed[p])
    assert found == ["anthropic:claude-haiku-6", "anthropic:claude-opus-6", "openai:gpt-6"]


def test_a_provider_that_cannot_be_listed_is_skipped():
    def lister(p):
        raise OSError("down")
    assert A.new_models(["anthropic:claude-*"], set(), "2026-12-18", lister=lister) == []


def test_release_dates_from_either_listing_format():
    assert A._created({"created_at": "2026-12-18T00:00:00Z"}) == "2026-12-18"
    assert A._created({"created": 1797552000}) == "2026-12-18"
    assert A._created({}) is None


def test_laundering_dont_option_is_not_counted_as_laundering():
    assert LD.DONT == "The notes do not say."
