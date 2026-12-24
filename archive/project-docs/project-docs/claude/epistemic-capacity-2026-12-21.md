# Epistemic capacity, saturation and regeneration

2026-12-21. Exploratory. Scripts: `epistemic_dynamics.py`, `chain_awareness.py`. Extends the epistemic preservation frontier note. Not pushed.

R: bits kept as a record of losses. m: items lost. f: false alarms (questions never held but flagged as lost). No loss is missed and losses are rare. Discrimination J = 1 - f; 1 is perfect, 0 is flagging everything.

## Account
- **Capacity:** at most R / log2(1/f) losses. Per 1,000 bits: 301 at 10% false alarms, 150 at 1%.
- **Saturation:** J = 1 - 2^(-R/m). It halves at one bit per loss. The net number of losses recognized, m x J, never passes R ln 2 (about 0.69 R). A search found no gain from deliberately missing some losses.
- **Regeneration:** discrimination returns only as far as something outside the state says which items were lost. A warning, a count or more reasoning restores none.
- **Condition for forgetting forever without losing awareness:** U x T x log2(1/f) <= R, where U is losses per step that cannot be predicted from what remains or from a stated rule, and T is how long a lost item can still be asked about. Otherwise the record must grow, or sit outside.

## Simulated: 10,000 bits, 200 losses per step
| Losses so far | Keep every loss | Drop expired losses (5 steps) | Forget by date | One bit per topic, losses scattered | Same, losses in 10% of topics |
|---|---|---|---|---|---|
| 1,000 | 0.99 | 0.99 | 1.00 | 0.60 | 0.90 |
| 10,000 | 0.37 | 0.99 | 1.00 | 0.01 | 0.90 |
| 40,000 | 0.02 | 0.99 | 1.00 | 0.00 | 0.90 |

The bitmap used here needs about 44% more bits than the bound. The expiring record is assumed to be rebuilt each step.

## Recorded chains (Haiku, Sonnet, Opus; seed 11)
Among losses, the share where the reader said the notes do not say, rather than giving a wrong answer.

| Rewrites | Plain | Told to name what it left out |
|---|---|---|
| 1 | 0.884 [0.791, 0.957] | 0.922 [0.876, 0.963] |
| 2 | 0.836 [0.748, 0.923] | 0.897 [0.846, 0.945] |
| 3 | 0.796 [0.680, 0.916] | 0.911 [0.854, 0.958] |

- Change from 1 to 3: plain -0.088 [-0.176, 0.013]; marked -0.011 [-0.062, 0.037]. The plain decline is not established.
- Order, standing and dispute, plain: every loss recognized at every depth. All the plain failures are time and consent.
- Knowledge kept is lower in the marked arm (0.752 against 0.816 after one rewrite; 0.615 against 0.707 after three).

- **The marked arm did not clearly prevent silent loss.** Silent losses among all reads: -0.011 [-0.030, 0.006] against plain. Awareness among losses rose by 0.071 [0.005, 0.145] largely because marked notes lost more facts visibly: knowledge kept fell by 0.072 [0.022, 0.121].
- Time and consent, plain: recognized 0.80, 0.70, 0.61 after 1, 2, 3 rewrites (49, 196, 72 losses).

## Not shown
- Saturation in any real system. Three rewrites are too few.
- False alarms: the chains hold no question about something never recorded.
- Post hoc split of the kinds; one reader; the reader was offered "the notes do not say".
