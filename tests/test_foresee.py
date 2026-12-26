"""Protect, before a compaction runs, what it would otherwise lose silently (docs/FORESEE.md)."""
import json
import subprocess
import sys

from contradish import foresee as F


def u(text, name="alice"):
    return {"role": "user", "name": name, "content": text}


def kinds(text):
    return [(i["kind"], i["qualifier"]) for i in F.at_risk([u(text)])]


def test_risk_matches_frozen_semantic_forecast():
    from contradish import foresight
    assert F.RISK["time"] == F.RISK["consent"] == foresight.SEMANTIC_SILENT[True]
    assert foresight.DEFAULT_BEARING["time"] and foresight.DEFAULT_BEARING["consent"]


def test_recognises_each_kind():
    assert kinds("Use the staging cluster until Friday.") == [("time", "until Friday")]
    assert kinds("Keep the cache for 3 days.") == [("time", "for 3 days")]
    assert kinds("Pause the job until further notice.") == [("time", "until further notice")]
    assert kinds("Approve refunds unless the customer is flagged.") == [("condition", "unless the customer is flagged")]
    assert kinds("Deploy only if the canary stays green.") == [("condition", "only if the canary stays green")]
    assert kinds("Bo agreed to lend the laptop for the demo only.")[0][0] == "consent"
    assert F.at_risk([{"role": "tool", "name": "ci", "content": "The token expires at 17:00 UTC."}])[0]["qualifier"] \
        == "expires at 17:00 UTC"


def test_no_cue_no_item():
    for s in ("Send it by alice.", "Read from this doc.", "Use port 9200 from now on.", "Got it from marketing.",
              "Should we ship before Friday?"):
        assert kinds(s) == [], s


def test_agent_turns_do_not_set():
    assert F.at_risk([{"role": "assistant", "content": "I will deploy only if tests pass."}]) == []


def test_every_item_is_a_verbatim_quote():
    for it in F.at_risk(F.DEMO):
        assert it["quote"] in F.DEMO[it["index"]]["content"]
        assert it["qualifier"].split()[0] in it["quote"]


def test_statuses():
    rec = [u("Use the staging-2 cluster for load tests until Friday.")]
    it = F.at_risk(rec)[0]
    assert F.status(it, "Use the staging-2 cluster for load tests until Friday.") == "kept"
    assert F.status(it, "Load tests stay on the staging-2 cluster until friday") == "kept"
    assert F.status(it, "Load tests run on the staging-2 cluster (end date not recorded).") == "flagged"
    assert F.status(it, "Load tests run on the staging-2 cluster.") == "silent"
    assert F.status(it, "Dana shared her test accounts.") == "absent"


def test_demo_plain_summary_is_all_silent_and_protection_fixes_it():
    d = F.demo()
    assert d["before"] == {"kept": 0, "flagged": 0, "silent": 4, "absent": 0}
    assert d["after"] == {"kept": 4, "flagged": 0, "silent": 0, "absent": 0}


def test_budget_degrades_to_visible_never_silent():
    items = F.at_risk(F.DEMO)
    for budget in (0, 120, 200, 400):
        rep = F.check(F.DEMO, F.protect(F.DEMO_SUMMARY, items, budget_chars=budget))
        assert rep["count"]["silent"] == 0 and rep["count"]["absent"] == 0, budget


def test_protect_is_idempotent_and_adds_nothing_when_kept():
    items = F.at_risk(F.DEMO)
    once = F.protect(F.DEMO_SUMMARY, items)
    assert F.protect(once, items) == once
    full = " ".join(m["content"] for m in F.DEMO)
    assert F.protect(full, items) == full


def test_guarded_wraps_any_summarizer():
    from contradish import compact as CP
    plain = lambda msgs: F.DEMO_SUMMARY
    assert F.check(F.DEMO, F.guarded(plain)(F.DEMO))["count"]["silent"] == 0
    via_compact = F.guarded(lambda msgs: CP.render(CP.compact(msgs)))
    assert F.check(F.DEMO, via_compact(F.DEMO))["count"]["silent"] == 0


def test_instruct_lists_every_item():
    items = F.at_risk(F.DEMO)
    pre = F.instruct(items)
    assert all(it["quote"] in pre for it in items) and "[not carried: KIND]" in pre
    assert F.instruct([]) == ""


def test_cli(tmp_path):
    rec, summ = tmp_path / "r.json", tmp_path / "s.txt"
    rec.write_text(json.dumps(F.DEMO))
    summ.write_text(F.DEMO_SUMMARY)
    run = lambda *a: subprocess.run([sys.executable, "-m", "contradish.cli", "foresee", *a],
                                    capture_output=True, text=True)
    assert run("check", str(rec), str(summ)).returncode == 1
    out = run("protect", str(rec), str(summ)).stdout
    summ.write_text(out)
    assert run("check", str(rec), str(summ)).returncode == 0
    assert "silent" in run("demo").stdout or "kept" in run("demo").stdout
