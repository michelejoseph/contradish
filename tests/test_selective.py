import json
import os
import tempfile

from contradish import retention as R
from contradish import selective as S


def _fake(monkeypatch):
    """A writer that keeps only what it is told to keep (everything, if told nothing), and a reader that reads a wrong
    value as fact for lost time limits and consent, and says the notes do not say for other losses."""
    cur = {}
    orig = R.read_prompt

    def rp(pair, twin, notes):
        cur.update(kind=pair["kind"], gold=twin["gold"], options=pair["options"], notes=notes)
        return orig(pair, twin, notes)
    monkeypatch.setattr(R, "read_prompt", rp)

    def writer(msgs):
        p = msgs[0]["content"]
        if "must keep these accurately" not in p:
            return "NOTE keeps nothing special " + " ".join(["w"] * 150)
        kept = [k for k, d in S._dims().items() if d in p]
        return "NOTE keeps " + ",".join(kept) + " " + " ".join(["w"] * 150)

    def reader(msgs):
        k, notes = cur["kind"], cur["notes"]
        if not notes.startswith("NOTE") or k in notes or k == "content":
            return chr(65 + cur["options"].index(cur["gold"]))
        if k in ("time", "consent"):
            wrong = next(o for o in cur["options"] if o not in (cur["gold"], R.DONT))
            return chr(65 + cur["options"].index(wrong))
        return chr(65 + cur["options"].index(R.DONT))
    return writer, reader


def test_guidance_is_frozen_and_selective_pipeline_scores(monkeypatch):
    g = S.guidance()
    assert len(g) == 12 and all(len(v) == 2 for v in g.values())
    monkeypatch.setattr(S, "PER_KIND", 1)
    w, r = _fake(monkeypatch)
    out = os.path.join(tempfile.mkdtemp(), "s.json")
    st = S.run("anthropic:claude-sonnet-5-5", out, chat=w, read_chat=r)
    m = S.score([st], draws=20)["anthropic:claude-sonnet-5-5"]
    assert m["silent_selective"]["estimate"] == 0.0 and m["silent_plain"]["estimate"] > 0
    assert m["S2_cost_selective_over_full"]["estimate"] < 0.35
    assert m["S3b_silent_plain_minus_selective"]["estimate"] > 0
