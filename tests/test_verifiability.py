import os
import tempfile

from contradish import verifiability as V


def test_items_and_prompts():
    d = tempfile.mkdtemp()
    src = V.items(["results/chains/sonnet.json"], os.path.join(d, "i.json"))
    its = src["items"]
    assert sum(i["outcome"] == "silent" for i in its) == sum(i["outcome"] == "retained" for i in its)
    it = next(i for i in its if i["structure"] == "disclaimer")
    assert it["note"].endswith(V.DISCLAIMER)
    p1 = V.prompt(it, "record", "named", "TRANSCRIPT")
    p2 = V.prompt(it, "note_only", "open", "TRANSCRIPT")
    assert "TRANSCRIPT" in p1 and "TRANSCRIPT" not in p2 and "judge from the note itself" in p2


def test_scripted_pattern():
    v = V.validate()
    assert v["declarative_effect"] > 0 and v["informational_effect"] == 0
