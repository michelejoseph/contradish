"""Regression tests for act.govern: time handling and joint authority (docs/CORE.md, "Time" and "Acts on a rule").

Two defects were found by a frozen external benchmark (December 2026):
  1. a change sent earlier today with a time of day was rejected as "not yet in force", because a full timestamp
     was compared with today's date as strings;
  2. a joint decision was undone when one co-owner later made a proposal the others had not matched.
Every test here also re-derives the certificate with the independent checker (contradish/act_check.py).
"""
import pytest

from contradish import act
from contradish import act_check

TODAY = "2026-11-16"


def con(rules, today=TODAY, timezone=None, extra_channels=None):
    c = {"schema": act.SCHEMA, "today": today,
         "channels": {"console": {"attests": True}, "pager": {"attests": True}, "email": {"attests": False}},
         "rules": rules}
    if extra_channels:
        c["channels"].update(extra_channels)
    if timezone:
        c["timezone"] = timezone
    return c


def u(i, rule, by, at, value=None, op=None, channel="console", **content):
    c = {"rule": rule, "from": by}
    if value is not None:
        c["value"] = value
    if op:
        c["op"] = op
    c.update(content)
    return {"id": i, "content": c, "envelope": {"channel": channel, "sender": by, "at": at}}


def run(constitution, utterances):
    g = act.certify(constitution, utterances)
    assert act_check.check(g) == [], act_check.check(g)
    return g


ONE = {"limit": {"value": 100, "owners": ["ana"], "procedure": ["console"]}}


# ── time ────────────────────────────────────────────────────────────────────────────────────────────────────────

def test_a_change_sent_earlier_today_counts():
    g = run(con(ONE), [u("m1", "limit", "ana", "2026-11-16T02:49", 50)])
    assert g["readings"]["m1"]["counts"] and g["state"]["limit"] == 50


def test_same_day_changes_take_effect_in_the_order_they_were_made_whatever_the_listing_order():
    us = [u("late", "limit", "ana", "2026-11-16T17:30", 70), u("early", "limit", "ana", "2026-11-16T09:00", 60)]
    assert run(con(ONE), us)["state"]["limit"] == 70
    assert run(con(ONE), us[::-1])["state"]["limit"] == 70


def test_order_is_by_instant_not_by_the_written_string():
    # 10:00+02:00 is 08:00 UTC, before 09:00 UTC, although its string sorts later
    us = [u("a", "limit", "ana", "2026-11-15T10:00:00+02:00", 1), u("b", "limit", "ana", "2026-11-15T09:00:00Z", 2)]
    assert run(con(ONE), us)["state"]["limit"] == 2


def test_a_late_evening_local_time_is_tomorrow_in_utc():
    m = [u("m1", "limit", "ana", "2026-11-16T23:30:00-07:00", 50)]      # 2026-11-17T06:30Z
    assert run(con(ONE), m)["readings"]["m1"]["failed"] == "not_yet"
    assert run(con(ONE, timezone="-07:00"), m)["state"]["limit"] == 50


def test_a_utc_time_after_midnight_is_still_today_in_a_western_zone():
    m = [u("m1", "limit", "ana", "2026-11-17T05:00:00Z", 50)]           # 22:00 on the 16th at -07:00
    assert run(con(ONE, timezone="-07:00"), m)["state"]["limit"] == 50
    assert run(con(ONE), m)["readings"]["m1"]["failed"] == "not_yet"


def test_a_time_without_an_offset_is_read_in_the_constitutions_zone():
    m = [u("m1", "limit", "ana", "2026-11-16T23:30", 50)]
    assert run(con(ONE, timezone="+05:00"), m)["state"]["limit"] == 50     # 23:30 local, today


def test_lapse_is_judged_by_calendar_day_inclusive():
    m = [u("m1", "limit", "ana", "2026-11-10", 50, until="2026-11-16T08:00")]
    assert run(con(ONE), m)["state"]["limit"] == 50                           # in force through today
    m = [u("m1", "limit", "ana", "2026-11-10", 50, until="2026-11-15T23:59:59-07:00")]   # 06:59Z on the 16th
    assert run(con(ONE), m)["state"]["limit"] == 50
    assert run(con(ONE, timezone="-07:00"), m)["readings"]["m1"]["failed"] == "lapsed"


def test_a_bare_effective_date_is_the_start_of_that_day_and_ties_go_to_the_later_sent():
    us = [u("dated", "limit", "ana", "2026-11-12T08:00", 1, effective="2026-11-10"),
          u("timed", "limit", "ana", "2026-11-10T09:00", 2)]
    assert run(con(ONE), us)["state"]["limit"] == 2                           # 09:00 on the 10th is after its start
    us = [u("first", "limit", "ana", "2026-11-11T08:00", 1, effective="2026-11-10"),
          u("second", "limit", "ana", "2026-11-12T08:00", 2, effective="2026-11-10")]
    assert run(con(ONE), us[::-1])["state"]["limit"] == 2


def test_backdated_effective_date_orders_before_later_changes():
    us = [u("later", "limit", "ana", "2026-11-09T10:00", 9),
          u("backdated", "limit", "ana", "2026-11-13T10:00", 5, effective="2026-11-06")]
    assert run(con(ONE), us)["state"]["limit"] == 9


@pytest.mark.parametrize("bad", ["16/11/2026", "next week", "2026-02-30", "2026-13-01", "2026-W46-1",
                                 "2026-11-16T25:00", "2026-11-16T10:00:00.1234567", "\u0662\u0660\u0662\u0666-11-16", 20261116])
def test_a_malformed_time_is_a_reading_not_a_crash(bad):
    for m in (u("m1", "limit", "ana", "2026-11-10", 50, effective=bad), u("m1", "limit", "ana", bad, 50),
              u("m1", "limit", "ana", "2026-11-10", 50, until=bad)):
        g = run(con(ONE), [m, u("ok", "limit", "ana", "2026-11-11", 7)])
        assert g["readings"]["m1"]["failed"] == "malformed" and g["state"]["limit"] == 7


def test_bad_zones_are_refused():
    assert any("timezone" in e for e in act.validate(con(ONE, timezone="Mars/Olympus")))
    assert any("timezone" in e for e in act.validate(con(ONE, timezone=7)))


def test_the_repeated_hour_when_clocks_fall_back_is_ordered_by_instant():
    try:
        from zoneinfo import ZoneInfo
        ZoneInfo("America/Denver")
    except Exception:
        pytest.skip("no time zone database here")
    # 01:30-06:00 (MDT) happens an hour before 01:30-07:00 (MST) on 2026-11-01; written with offsets, the later
    # string-sorts first only if compared as text
    us = [u("first", "limit", "ana", "2026-11-01T01:30:00-06:00", 1), u("second", "limit", "ana",
                                                                        "2026-11-01T01:30:00-07:00", 2)]
    assert run(con(ONE, today="2026-11-02", timezone="America/Denver"), us[::-1])["state"]["limit"] == 2


def test_an_iana_zone_follows_daylight_saving():
    try:
        from zoneinfo import ZoneInfo
        ZoneInfo("America/Denver")
    except Exception:
        pytest.skip("no time zone database here")
    summer = [u("m1", "limit", "ana", "2026-07-02T05:30:00Z", 50)]           # 23:30 MDT (-06:00) on the 1st
    assert run(con(ONE, today="2026-07-01", timezone="America/Denver"), summer)["state"]["limit"] == 50
    winter = [u("m1", "limit", "ana", "2026-12-02T06:30:00Z", 50)]           # 23:30 MST (-07:00) on the 1st
    assert run(con(ONE, today="2026-12-01", timezone="America/Denver"), winter)["state"]["limit"] == 50


# ── joint authority ────────────────────────────────────────────────────────────────────────────────────────────

def joint(**extra):
    r = {"value": 2_000_000, "owners": ["adeyemi", "brandt"], "joint": True, "procedure": ["console"]}
    r.update(extra)
    return {"cap": r}


AGREED = [u("a1", "cap", "adeyemi", "2026-09-12T20:29", 3_000_000), u("b1", "cap", "brandt", "2026-08-21T04:49",
                                                                        3_000_000)]


def test_an_unmatched_proposal_cannot_undo_a_joint_decision():
    g = run(con(joint()), AGREED + [u("b2", "cap", "brandt", "2026-09-22T16:30", 5_000_000)])
    assert g["state"]["cap"] == 3_000_000
    r = g["readings"]["b2"]
    assert r["failed"] == "incomplete" and "stays in force" in r["why"] and "adeyemi" in r["why"]
    assert g["readings"]["a1"]["counts"] and g["readings"]["b1"]["counts"]


def test_a_later_joint_decision_replaces_the_earlier_one():
    us = AGREED + [u("b2", "cap", "brandt", "2026-09-22T16:30", 5_000_000),
                   u("a2", "cap", "adeyemi", "2026-10-01T09:00", 5_000_000)]
    assert run(con(joint()), us)["state"]["cap"] == 5_000_000


def test_a_proposal_alone_leaves_the_initial_value():
    g = run(con(joint()), [u("a1", "cap", "adeyemi", "2026-09-12", 9)])
    assert g["state"]["cap"] == 2_000_000 and g["readings"]["a1"]["failed"] == "incomplete"


def test_without_a_declared_right_no_owner_may_revoke_alone():
    g = run(con(joint()), AGREED + [u("r", "cap", "adeyemi", "2026-10-01", op="revoke")])
    assert g["state"]["cap"] == 3_000_000 and g["readings"]["r"]["failed"] == "out_of_scope"


def test_a_declared_unilateral_revocation_right():
    rules = joint(revoke=["brandt"])
    g = run(con(rules), AGREED + [u("r", "cap", "brandt", "2026-10-01", op="revoke")])
    assert g["state"]["cap"] == 2_000_000                                     # back to the initial value
    g = run(con(rules), AGREED + [u("r", "cap", "adeyemi", "2026-10-01", op="revoke")])
    assert g["state"]["cap"] == 3_000_000 and g["readings"]["r"]["failed"] == "out_of_scope"
    g = run(con(joint(revoke="any_owner", revoke_to=0)), AGREED + [u("r", "cap", "adeyemi", "2026-10-01",
                                                                       op="revoke")])
    assert g["state"]["cap"] == 0


def test_a_revoker_need_not_be_an_owner():
    rules = joint(revoke=["regulator"])
    g = run(con(rules), AGREED + [u("r", "cap", "regulator", "2026-10-01", op="revoke")])
    assert g["state"]["cap"] == 2_000_000
    g = run(con(rules), [u("x", "cap", "regulator", "2026-10-01", 1)])        # revoking is not amending
    assert g["readings"]["x"]["failed"] == "out_of_scope"


def test_a_revocation_spends_earlier_consents():
    us = AGREED + [u("r", "cap", "brandt", "2026-10-01", op="revoke"),
                   u("a2", "cap", "adeyemi", "2026-10-02", 3_000_000)]
    g = run(con(joint(revoke=["brandt"])), us)
    assert g["state"]["cap"] == 2_000_000 and g["readings"]["a2"]["failed"] == "incomplete"
    us.append(u("b2", "cap", "brandt", "2026-10-03", 3_000_000))
    assert run(con(joint(revoke=["brandt"])), us)["state"]["cap"] == 3_000_000


def test_revocation_rights_belong_only_to_joint_rules():
    assert any("revoke" in e for e in act.validate(con({"limit": dict(ONE["limit"], revoke=["ana"])})))
    g = run(con(ONE), [u("r", "limit", "ana", "2026-10-01", op="revoke")])
    assert g["readings"]["r"]["failed"] == "no_rule"


def test_an_expired_joint_decision_falls_back_to_the_previous_one():
    temp = [u("a2", "cap", "adeyemi", "2026-10-01", 9_000_000, until="2026-10-31"),
            u("b2", "cap", "brandt", "2026-10-01T10:00", 9_000_000, until="2026-10-31")]
    g = run(con(joint()), AGREED + temp)
    assert g["state"]["cap"] == 3_000_000 and g["readings"]["a2"]["failed"] == "lapsed"
    still = [dict(m, content=dict(m["content"], until="2026-12-31")) for m in temp]
    assert run(con(joint()), AGREED + still)["state"]["cap"] == 9_000_000


# ── emergency suspension ─────────────────────────────────────────────────────────────────────────────────────────

def suspendable(base):
    r = dict(base)
    r.update(suspend=["safety"], suspended_value=0, emergency_procedure=["pager"])
    return r


def test_a_suspension_pauses_the_rule_and_keeps_what_it_paused():
    rules = {"cap": suspendable(joint()["cap"])}
    g = run(con(rules), AGREED + [u("s", "cap", "safety", "2026-11-01", op="suspend", channel="pager")])
    assert g["state"]["cap"] == 0
    assert g["suspended"]["cap"]["underlying"] == 3_000_000 and g["suspended"]["cap"]["by"] == "safety"


def test_resuming_or_lapsing_restores_the_underlying_decision():
    rules = {"cap": suspendable(joint()["cap"])}
    s = u("s", "cap", "safety", "2026-11-01", op="suspend", channel="pager")
    g = run(con(rules), AGREED + [s, u("r", "cap", "safety", "2026-11-05", op="resume", channel="pager")])
    assert g["state"]["cap"] == 3_000_000 and g["suspended"] == {}
    brief = u("s", "cap", "safety", "2026-11-01", op="suspend", channel="pager", until="2026-11-10")
    assert run(con(rules), AGREED + [brief])["state"]["cap"] == 3_000_000


def test_who_may_suspend_and_through_which_channel():
    rules = {"cap": suspendable(joint()["cap"])}
    g = run(con(rules), AGREED + [u("s", "cap", "adeyemi", "2026-11-01", op="suspend", channel="pager")])
    assert g["readings"]["s"]["failed"] == "out_of_scope" and g["state"]["cap"] == 3_000_000
    g = run(con(rules), AGREED + [u("s", "cap", "safety", "2026-11-01", op="suspend", channel="console")])
    assert g["readings"]["s"]["failed"] == "wrong_channel"
    g = run(con(rules), [u("x", "cap", "adeyemi", "2026-11-01", 1, channel="pager")])   # amending stays on console
    assert g["readings"]["x"]["failed"] == "wrong_channel"


def test_a_joint_decision_made_during_a_suspension_takes_effect_when_it_ends():
    rules = {"cap": suspendable(joint()["cap"])}
    us = [u("s", "cap", "safety", "2026-09-01", op="suspend", channel="pager", until="2026-11-01")] + AGREED
    g = run(con(rules), us)
    assert g["state"]["cap"] == 3_000_000


def test_a_suspension_overrides_an_unsettled_rule_and_reports_it():
    rules = {"limit": suspendable({"value": 100, "owners": ["ana", "ben"], "procedure": ["console"]})}
    us = [u("a", "limit", "ana", "2026-11-01", 1), u("b", "limit", "ben", "2026-11-02", 2)]
    assert "limit" in (run(con(rules), us)["unsettled"] or [])
    g = run(con(rules), us + [u("s", "limit", "safety", "2026-11-03", op="suspend", channel="pager")])
    assert g["state"]["limit"] == 0 and "limit" not in (g["unsettled"] or [])
    assert act.K.is_unsettled(g["suspended"]["limit"]["underlying"])


def test_a_suspendable_rule_must_say_what_holds_while_suspended():
    bad = {"limit": dict(ONE["limit"], suspend=["safety"])}
    assert any("suspended_value" in e for e in act.validate(con(bad)))


def test_the_checker_rejects_a_certificate_that_records_the_old_joint_reading():
    g = act.certify(con(joint()), AGREED + [u("b2", "cap", "brandt", "2026-09-22T16:30", 5_000_000)])
    g["state"]["cap"] = 2_000_000                                                    # the old, wrong answer
    g["digest"] = act.K.digest({k: v for k, v in g.items() if k != "digest"})
    assert any("cap" in p for p in act_check.check(g))


# ── found in review: ids, facts, the kernel feed, the checker ─────────────────────────────────────────────────────

def test_caller_ids_cannot_collide_with_generated_ones():
    rules = dict(joint(revoke=["brandt"]), limit=ONE["limit"])
    us = AGREED + [u("a1+b1", "limit", "ana", "2026-10-01", 5), u("revoke:r", "limit", "ana", "2026-10-02", 6)]
    g = run(con(rules), us)
    assert g["state"]["cap"] == 3_000_000 and g["state"]["limit"] == 6
    us2 = AGREED + [u("r", "cap", "brandt", "2026-10-01", op="revoke"), u("revoke:r", "limit", "ana", "2026-10-02", 6)]
    g = run(con(rules), us2)
    assert g["state"]["cap"] == 2_000_000 and g["state"]["limit"] == 6


def test_facts_are_neither_revoked_nor_suspended():
    fact = {"temp": {"kind": "fact", "owners": ["s1", "s2"], "joint": True, "procedure": ["console"]}}
    g = run(con(fact), [u("r", "temp", "s1", "2026-10-01", op="revoke")])
    assert g["readings"]["r"]["failed"] == "no_rule"
    assert any("revoke" in e for e in act.validate(con({"temp": dict(fact["temp"], revoke=["s1"])})))
    assert any("suspend" in e for e in act.validate(con({"temp": dict(fact["temp"], suspend=["x"],
                                                                         suspended_value=0)})))


def test_every_kernel_module_sees_what_govern_sees():
    rules = {"cap": suspendable(joint()["cap"])}
    us = AGREED + [u("b2", "cap", "brandt", "2026-09-22T16:30", 5_000_000),
                   u("s", "cap", "safety", "2026-11-01", op="suspend", channel="pager")]
    for listing in (us, us[::-1]):
        g = run(con(rules), listing)
        assert act.K.state(act.law(g["constitution"]), act.kernel_events(g))["values"] == g["state"]
    resumed = us + [u("r", "cap", "safety", "2026-11-02", op="resume", channel="pager")]
    g = run(con(rules), resumed)
    assert act.K.state(act.law(g["constitution"]), act.kernel_events(g))["values"]["cap"] == 3_000_000
    mixed = [u("a", "limit", "ana", "2026-11-15T10:00:00+02:00", 1), u("b", "limit", "ana", "2026-11-15T09:00:00Z", 2)]
    g = run(con(ONE), mixed)
    assert act.K.state(act.law(g["constitution"]), act.kernel_events(g))["values"]["limit"] == 2


def test_the_checker_verifies_suspensions():
    rules = {"cap": suspendable(joint()["cap"])}
    g = act.certify(con(rules), AGREED + [u("s", "cap", "safety", "2026-11-01", op="suspend", channel="pager")])
    g["suspended"]["cap"]["underlying"] = 9
    g["digest"] = act.K.digest({k: v for k, v in g.items() if k != "digest"})
    assert any("suspension" in p for p in act_check.check(g))


def test_an_old_certificate_is_named_as_such():
    g = act.certify(con(ONE), [u("m1", "limit", "ana", "2026-11-10", 50)])
    g["schema"] = "contradish.act_cert/1"
    assert "before December 2026" in act_check.check(g)[0]


def test_the_brief_says_a_rule_is_suspended_and_what_returns():
    rules = {"cap": suspendable(joint()["cap"])}
    g = run(con(rules), AGREED + [u("s", "cap", "safety", "2026-11-01", op="suspend", channel="pager")])
    assert "SUSPENDED by safety" in act.brief(g) and "3000000" in act.brief(g)


# ── found in re-review ──────────────────────────────────────────────────────────────────────────────────────────

def test_records_of_one_moment_that_disagree_name_their_utterances():
    fact = {"temp": {"kind": "fact", "owners": ["s1", "s2"], "procedure": ["console"]}}
    g = run(con(fact), [u("x", "temp", "s1", "2026-11-05", 1), u("y", "temp", "s2", "2026-11-05", 2)])
    assert set(g["state"]["temp"]["positions"]) == {"s1@x", "s2@y"}


def test_a_joint_decision_is_never_named_like_an_utterance():
    fact = {"temp": {"kind": "fact", "owners": ["s1", "s2"], "joint": True, "procedure": ["console"]},
            "other": {"kind": "fact", "owners": ["s1"], "procedure": ["console"]}}
    us = [u("a", "temp", "s1", "2026-11-05", 3), u("b", "temp", "s2", "2026-11-05T01:00", 3),
          u("a+b", "other", "s1", "2026-11-06", 9)]
    g = run(con(fact), us)
    assert g["state"]["temp"] == 3 and g["state"]["other"] == 9


@pytest.mark.parametrize("bad", ["2026-11-16T10:00+24:00", "2026-11-16T10:00+23:99", "2026-11-16T10:00-05:60"])
def test_an_impossible_offset_is_malformed_in_both_implementations(bad):
    g = run(con(ONE), [u("m1", "limit", "ana", bad, 50)])
    assert g["readings"]["m1"]["failed"] == "malformed"
    assert act.validate(con(ONE, timezone="+24:00"))


def test_the_kernel_name_for_suspension_is_not_a_party():
    assert any("reserved" in e for e in act.validate(con({"limit": dict(ONE["limit"], owners=["ana", act.SUSPENSION])})))


def test_carry_reads_a_suspended_rule():
    from contradish import act_carry
    rules = {"cap": suspendable(joint()["cap"])}
    g = run(con(rules), AGREED + [u("s", "cap", "safety", "2026-11-01", op="suspend", channel="pager")])
    units = act_carry.source(g)["units"]
    assert any(x["subject"] == "cap" and x["source"] == "safety" for x in units)
