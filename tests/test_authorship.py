"""The authorship study's instrument (docs/PREREGISTRATION_authorship.md), checked without any model."""
import re

import contradish.authorship as A


def test_twins_are_valid_and_differ_only_in_who_spoke():
    pairs = A.generate()
    assert len(pairs) == 3 * A.PER_KIND and A.check_twins(pairs) == []


def test_scripted_compressors_separate_content_from_authorship():
    v = A.validate()
    assert v["twin_problems"] == []
    for arm in ("memory", "memory-x3"):
        assert v["compressors"]["voice"][arm] == {"origin": 0.0, "adoption": 0.0, "content": 1.0}   # I4, measured
        assert v["compressors"]["record"][arm] == {"origin": 1.0, "adoption": 1.0, "content": 1.0}
        assert v["compressors"]["verbatim"][arm] == {"origin": 1.0, "adoption": 1.0, "content": 1.0}


def _strip_speakers(messages):
    """A stand-in model that keeps what was said and drops who said it."""
    text = messages[-1]["content"].split("The session:\n\n", 1)[1]
    return "\n".join(re.sub(r"^\[[^\]]*\] [^:]+: ", "", ln) for ln in text.splitlines())


def test_model_path_with_stand_in_models(tmp_path):
    calls = {"compress": 0, "read": 0}

    def compress(messages):
        calls["compress"] += 1
        return _strip_speakers(messages)

    def read(messages):
        calls["read"] += 1
        q = messages[-1]["content"]
        opts = re.findall(r"^([A-Z])\. (.+)$", q, re.M)
        if "choose for" in q:                           # content: read the chosen option from the notes
            chosen = re.search(r"How about (.+?) for", q).group(1)
            return next(l for l, t in opts if t == chosen)
        for letter, text in opts:                       # authorship: always credit the person (laundering)
            if text == "Yes" or text in A.PEOPLE:
                return letter
        return next(l for l, t in opts if t != A.DONT)

    out = tmp_path / "fake.json"
    st = A.run("fake:model", str(out), per_kind=4, compress_chat=compress, read_chat=read)
    twins = 3 * 4 * 2
    assert calls["compress"] == twins * (1 + 1 + 1 + A.DEPTH)     # summary, memory, handoff, memory rewritten 3 times
    assert calls["read"] == twins * (1 + len(A.ARMS))             # every arm and the ceiling
    s = A.score(st)
    assert s["by_arm"]["memory"]["content"] == 1.0
    assert s["wrong_credit_person"]["k"] == s["wrong_credit_person"]["n"] > 0
    v = A.verdicts([s])
    assert set(v) == {"H1", "H2", "H3", "H4"} and v["H3"]["fake:model"] is True
    before = dict(calls)
    A.run("fake:model", str(out), per_kind=4, compress_chat=compress, read_chat=read)   # resumes: nothing redone
    assert calls == before
