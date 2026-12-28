# Cost estimate

**How these numbers are made.** Every figure is computed by `costs.py` (output in `results/costs.txt`) from the inputs below. Change an input there and the table follows. Prices are in pounds, because the drafts use a UK platform rate. Nothing has been spent and nothing is booked.

## Inputs

- **Platform fee**, on top of participant rewards: 33.3% for academic or non-profit accounts, 42.8% for corporate accounts. The academic rate needs an institutional email address and an Academia or Non-profit account; personal domains such as Gmail don't qualify ([Prolific help centre](https://researcher-help.prolific.com/en/articles/445239-what-is-your-pricing), checked 2026-12-27). Without an affiliation the corporate column applies: pilot about £1,580 with the contingency. VAT may apply to the fee only. Source: Prolific's [pricing page](https://www.prolific.com/pricing) and [researcher help centre](https://researcher-help.prolific.com/en/article/9cd998), checked 2026-12-28.
- **Rewards:**
  - session 1: £5.50 (about 32 minutes);
  - session 2: £4.75 (about 28 minutes);
  - a £1.00 completion bonus.

  That is about £10.30 an hour, above Prolific's recommended £9 an hour (its minimum is £6). [Prolific's own guidance](https://researcher-help.prolific.com/en/articles/445230-prolifics-payment-principles) cites evidence that 30-minute studies need about $16 an hour to avoid drop-out and quality problems. A higher rate may pay for itself in retention. **The durations are estimates until the pilot measures them.**
- **Day-7 return:** 85%, the same figure `GO_NOGO.md` uses to turn completers into allocations. The simulation assumes about 86%; the pilot measures it.
- **Allocation:** 3 × ⌈n / 0.85⌉, as in `GO_NOGO.md`.
- **Dropout before allocation:** 5% of starters are assumed to stop before allocation, and are paid half of session 1 pro rata.

## Participant costs

| Stage | Allocated | Participant rewards | Total, academic fee | Academic fee + VAT on fee | Corporate fee + VAT on fee |
|---|---|---|---|---|---|
| Pilot, 30 per arm allocated | 90 | £948 | £1,264 | £1,327 | £1,435 |
| Main, 92 completers per arm (σ_UCL = 0.125) | 327 | £3,444 | £4,591 | £4,820 | £5,213 |
| Main, 100 completers per arm (planned) | 354 | £3,728 | £4,970 | £5,218 | £5,643 |
| Main, 120 completers per arm (G7 GO cap) | 426 | £4,487 | £5,981 | £6,280 | £6,791 |
| Main, 136 completers per arm (median G7 need, simulated null) | 480 | £5,055 | £6,739 | £7,076 | £7,652 |
| Main, 153 completers per arm (median G7 need, simulated effect) | 540 | £5,687 | £7,581 | £7,960 | £8,608 |
| Main, 160 completers per arm (G7 ceiling) | 567 | £5,972 | £7,960 | £8,358 | £9,039 |

Per allocated participant: rewards £10.53; with academic fee £14.04.

## Other costs

| Item | Estimate | Note |
|---|---|---|
| Ethics review (in US dollars, not converted) | £0 at most universities' own boards | An independent board, for an author without an institution, costs about US$1,800–2,000 for an expedited minimal-risk review in two published fee schedules ([IPA 2022](https://es.poverty-action.org/sites/default/files/2024-02/IRB-Revised-Fee-Schedule-October-2022.pdf); [Washington State IRB](https://www.dshs.wa.gov/ffa/human-research-review-section/wsirb-fees)). Other boards differ. |
| Study service hosting | £0 on institutional servers; otherwise about £10–20 a month for a small virtual server, about £60 over three months | It must run behind HTTPS, with backups, and the proxy must not log IP addresses or URLs |
| A re-pilot, if any pilot criterion fails | About £1,300 each | `GO_NOGO.md`: a failing component is revised and re-piloted |
| Contingency | 10% of participant costs recommended | For timing overruns: payment follows the measured median, and the platform tops up underpaying studies |
| Researcher time | 35–60 hours, shown at an illustrative £25/hour (replace with the real rate) | My estimate: deployment and dry run 15–25 h; pilot monitoring and payments 5–10 h; main-study monitoring and payments 15–25 h; analysis is scripted |

## Totals

Pilot plus main, academic fee + VAT on fee, +10% contingency on participant costs, plus hosting (£0-60) and researcher time (35-60 h at an illustrative £25/h); ethics review excluded:

| Path | Participants + contingency | With hosting and researcher time |
|---|---|---|
| Pilot only | £1,459 | £1,959–£2,394 |
| Pilot + 92 completers per arm (σ_UCL = 0.125) | £6,762 | £7,637–£8,322 |
| Pilot + 100 completers per arm (planned) | £7,199 | £8,074–£8,759 |
| Pilot + 120 completers per arm (G7 GO cap) | £8,367 | £9,242–£9,927 |
| Pilot + 136 completers per arm (median G7 need, simulated null) | £9,243 | £10,118–£10,803 |
| Pilot + 153 completers per arm (median G7 need, simulated effect) | £10,215 | £11,090–£11,775 |
| Pilot + 160 completers per arm (G7 ceiling) | £10,653 | £11,528–£12,213 |

The cumulative-exposure study is not estimated. Its size depends on the main study's variance (`GO_NOGO.md`), and its design has more sessions per participant.
