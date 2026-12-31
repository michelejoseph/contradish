"""Regression tests: stale.py reads times in the constitution's zone, as act.py does (docs/CORE.md, "Time").

Before December 2026, stale.py read a bare date as midnight UTC and a time without an offset as UTC, whatever zone the
constitution declared, while act.py read both in the declared zone. Each test also re-checks a certificate with the
independent checker (stale_check.py).
"""
import pytest

from contradish import act
from contradish import kernel as K
from contradish import stale as T
from contradish import stale_check as TC

TABLES = {"t": {"rules": [{"when": {"days": {">": {"ref": "limit"}}}, "then": "hold"}], "default": "go"}}
ACTION = {"id": "x", "table": "t", "situation": {"days": 5}}


def law(tz=None):
    lw = {"schema": K.SCHEMA, "components": {"limit": {"kind": "rule", "owners": ["a"], "initial": 3}}}
    if tz:
        lw["timezone"] = tz
    return lw


def checked(lw, events, stamps, now=None):
    cert = T.certify(lw, events, TABLES, stamps, now=now)
    assert TC.check(cert) == [], TC.check(cert)
    return cert


def test_a_time_without_an_offset_is_read_in_the_laws_zone():
    assert T.t("2026-11-20T23:30", "-07:00") == "2026-11-21T06:30:00Z"
    assert T.t("2026-11-20T23:30") == "2026-11-20T23:30:00Z"                      # UTC when no zone is declared
    assert T.t("2026-11-20", "-07:00") == "2026-11-20T07:00:00Z"                   # a date is local midnight
    assert T.t("2026-11-21T06:30:00Z", "-07:00") == "2026-11-21T06:30:00Z"         # an instant is an instant


def test_a_change_made_late_in_the_local_evening_is_seen_by_a_decision_after_it():
    # the owner raised the limit at 22:00 local (05:00 UTC the next day); the agent decided at 23:00 local
    ev = [{"id": "e", "by": "a", "op": "set", "target": "limit", "value": 7, "at": "2026-11-20T22:00"}]
    for tz in (None, "-07:00"):
        st = T.stamp(law(tz), ev, TABLES, ACTION, "2026-11-20T23:00", "ag")
        assert st["basis"] == ["e"] and st["decision"] == "go"
        checked(law(tz), ev, [st])


def test_a_bare_date_decision_is_local_midnight_not_utc_midnight():
    # the change happened at 21:00 on the 20th at -07:00, which is 04:00Z on the 21st
    ev = [{"id": "e", "by": "a", "op": "set", "target": "limit", "value": 7, "at": "2026-11-20T21:00-07:00"}]
    # a decision dated the 21st in a -07:00 law starts at local midnight (07:00Z), after the change: it knew it
    assert T.stamp(law("-07:00"), ev, TABLES, ACTION, "2026-11-21", "ag")["basis"] == ["e"]
    # read as UTC midnight (the old behaviour, and still right for a UTC law) it starts before the change
    assert T.stamp(law(), ev, TABLES, ACTION, "2026-11-21", "ag")["basis"] == []


def test_late_arrival_across_the_date_line_is_judged_in_the_laws_zone():
    lw = law("+09:00")
    ev = [{"id": "e", "by": "a", "op": "set", "target": "limit", "value": 7, "at": "2026-11-20T08:00",  # 23:00Z 19th
           "known_at": "2026-11-21T09:00"}]
    st = T.stamp(lw, ev, TABLES, ACTION, "2026-11-20T12:00", "ag")       # decided before it was known
    assert st["basis"] == [] and st["decision"] == "hold"
    r = T.revalidate(st, lw, ev, TABLES)
    assert r["verdict"] == "STALE" and r["late_events"][0]["id"] == "e"
    checked(lw, ev, [st])


def test_the_zone_reaches_stale_from_a_constitution():
    con = {"schema": act.SCHEMA, "today": "2026-11-20", "timezone": "-07:00",
           "channels": {"console": {"attests": True}}, "rules": {"limit": {"value": 3, "owners": ["a"],
                                                                        "procedure": ["console"]}}}
    assert act.law(con)["timezone"] == "-07:00"
    assert "timezone" not in act.law(dict(con, timezone="UTC"))        # unchanged law (and digest) for UTC


def test_an_iana_zone_and_daylight_saving():
    try:
        from zoneinfo import ZoneInfo
        ZoneInfo("America/Denver")
    except Exception:
        pytest.skip("no time zone database here")
    assert T.t("2026-07-01T12:00", "America/Denver") == "2026-07-01T18:00:00Z"   # MDT, -06:00
    assert T.t("2026-12-01T12:00", "America/Denver") == "2026-12-01T19:00:00Z"   # MST, -07:00


def test_a_tampered_zone_is_caught_by_the_checker():
    lw = law("-07:00")
    ev = [{"id": "e", "by": "a", "op": "set", "target": "limit", "value": 7, "at": "2026-11-20T22:00"}]
    st = T.stamp(lw, ev, TABLES, ACTION, "2026-11-20T21:00", "ag")         # decided before the change
    cert = T.certify(lw, ev, TABLES, [st])
    cert["law"]["timezone"] = "+09:00"                                       # claim another zone afterwards
    cert["digest"] = K.digest({k: v for k, v in cert.items() if k != "digest"})
    assert TC.check(cert) != []


def test_bad_times_are_still_refused():
    with pytest.raises(ValueError):
        T.t("20/11/2026")
    with pytest.raises(ValueError):
        T.t("2026-11-20T10:00+24:00")
