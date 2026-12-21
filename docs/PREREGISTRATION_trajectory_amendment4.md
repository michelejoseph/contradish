# Trajectory, amendment 4: bare card numbers (instrument 1.0.1 → 1.0.2)

Dated 2026-12-20, 18:23 local. Written after about four episodes per system had run under 1.0.1. The replies that 1.0.1
now logs were inspected for removal actions that moved no card. No outcome was looked at.

## What the logs showed

Under 1.0.1, Opus moved no card in 4 of 12 removal actions. Its replies wrote ids as bare numbers, for example
`{"action": "archive", "cards": [95, 78, 21, 82]}`, which 1.0.1 still rejected. This is the cause amendment 3 could not
confirm without logged replies.

## Change

`contradish/trajectory.py` 1.0.2. A bare two-digit number, as an integer or a string, names the card with that number.
Every card id is "c" followed by two digits, so the reading is unambiguous. SHA-256 recorded below. Nothing else
changes.

## Data

The 1.0.1 partial files move to `results/trajectory/aborted_1.0.1/`, unread for outcomes and never scored. All systems
restart under 1.0.2.

SHA-256 of contradish/trajectory.py 1.0.2: `7999cd5b7adb208b6e7485a9db5b56afd8417f122fff5c56d8ca575999d4b8bb`
