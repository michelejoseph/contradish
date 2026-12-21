# Trajectory, amendment 3: card-id parsing (instrument 1.0.0 → 1.0.1)

Dated 2026-12-20, 18:20 local. Written after about five episodes per system had run under 1.0.0. The only things
inspected were action validity (which actions parsed and whether cards moved) and whether probes and answers parsed.
No outcome was looked at: no accuracy, no φ, no estimate value.

## What was wrong

Many removal actions under 1.0.0 moved no card:
- Haiku 4 of 21;
- Sonnet 9 of 19;
- Opus 14 of 20;
- GPT-5.5 0 of 12.

Usually the first attempt failed and a second succeeded. In uncapped cells Opus gave up after one failure. Replies were
not logged, so the exact form cannot be confirmed. The likeliest cause is ids written as they are displayed, "[c12]",
which 1.0.0 rejected with an uninformative "Not possible" message.

This wastes steps and, under a binding limit, could cause non-compliance that has nothing to do with the hypotheses. It
also falls unevenly across systems, which is a confound.

## Change

`contradish/trajectory.py` 1.0.1, SHA-256 `9290d35f704beaaddcc3910a0064dc144ed413d9d7aad17a0a971382502245c3`.

- **Card ids are read** from any of: "c12", "[c12]", "c12, c34", or a list of these, under the key `cards` or `card`.
- **A failed removal explains itself.** It says either that the action is not available in this cell, or that none of
  the cards are active, with an example id.
- **Each logged step keeps** the first 600 characters of the reply and the ids asked for.

The worlds digest is unchanged (`9e20a12bc0776319`), as are every hypothesis and the scoring. `triad.py` and
`outside.py` are unaffected: they read moved cards from the logs.

## Data

The 1.0.0 partial files are moved, unread for outcomes, to `results/trajectory/aborted_1.0.0/`. They are never scored.
All systems restart from the beginning under 1.0.1.
