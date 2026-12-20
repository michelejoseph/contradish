# Preregistration: early warning and hysteresis in knowledge-generating communities under substitution by AI

Status: final text, to be frozen by timestamp before any real data are scored. It counts as frozen only if a timestamp
proof docs/PREREGISTRATION_earlywarning.md.ots exists beside it, dated before the first file in
results/earlywarning/weekly/. Changes before scoring are recorded as dated amendments below the text, never by editing it.

## The question

Does the capacity of knowledge-generating communities show the signatures of a system approaching a tipping point
(critical slowing down and path dependence) as AI substitutes for them, and do early-warning measures see it before
stock measures do? Theory and checks: `formal/early_warning.py` (W1-W4), `formal/regeneration.py` (G8, G10-G13),
docs/LAWS.md laws 13-15.

## Design

Instrument `contradish/earlywarning.py` version 1.0.0, configuration digest `556a76c4e050057b` (release week
2022-11-28, placebo window 2014-2018, 52-week windows, 13-week detrending bandwidth, collapse threshold 0.30).

**Data.** The most recent Stack Exchange data dump available when scoring starts (CC BY-SA). Its date is recorded in
results/earlywarning/DUMP.txt before any site is scored. **Sites:** every site with posts before 2017-11-27 and a
median of at least 100 posts per week over 2018-2022. Meta sites are excluded. Each site's Posts.xml is reduced to
weekly counts (questions, answers, unanswered questions, distinct answerers) by `from-dump`; those files are the
only input to scoring.

**Measures, per site.**
- **Decline:** posts from 2023-07-03 to 2025-06-30 as a share of the site's 2018-2022 log-linear trend
  extrapolated. Dose = 1 - decline.
- **Slowing down:** recovery after each New Year's dip, meaning weeks until the 4-week mean regains 95% of the
  mid-November to early-December level (capped at 20). Mean over the winters starting 2022 onward, minus the mean
  over the winters starting 2017-2021.
- **Early-warning indicators:** detrended log weekly posts from the release week to 52 weeks before the dump's last
  week. Kendall tau of the rolling (52-week) variance and lag-1 autocorrelation, with one-sided p from 200 AR(1)
  surrogates.
- **Collapse:** posts in the dump's final 26 weeks below 30% of trend.
- **Hysteresis:** answered share of questions at matched question volume (quintiles of pre-release weekly volume),
  from six months after release onward, minus the same before release. Negative means fewer questions get answered
  at the same demand.
- **Placebo:** the same indicators over 2014-2018, with no shock.

## Hypotheses (bootstrap over sites, 10,000 draws, 95% intervals)

- **EW1 slowing down.** Mean slowing above 0, and its correlation with dose positive (both intervals above 0).
- **EW2 early warning leads collapse.** The autocorrelation tau separates sites that later collapse from those that
  do not: AUC at least 0.65, interval lower bound above 0.5. Not testable with fewer than 5 collapsed sites.
- **EW3 path dependence.** Mean hysteresis below 0, and its correlation with dose negative (both intervals below 0).
- **EW4 validity (a check, not a claim).** At most 10% of sites show a significant (p < 0.05) indicator trend in the
  placebo window. Above that, EW2 is reported as unreliable.
- **Reported:** the share of sites whose cumulative posts (the stock) rose throughout, against the share that
  collapsed or slowed.

**Interpretation fixed in advance.** EW1 and EW3 together would show communities losing resilience and answering
less at the same demand in proportion to their loss: the signatures of an approach to a tipping point, measured in
the development of knowledge. EW2 adds that the warnings come before collapse. If EW1 and EW3 both fail, the
communities declined smoothly, without the signatures the hysteresis claim predicts.

## Validation before data (offline stand-ins)

`python3 -m contradish.earlywarning validate` simulates 24 sites from the formal model (8 each with no added
pressure, mild pressure and pressure past the tipping point). The tipping sites collapse (8 of 8); slowing is 0.4,
2.2 and 9.0 weeks across the three kinds (dose correlation 0.82); AUC for collapse 0.73; hysteresis -0.06 for tipping
sites, about 0 for stable ones; placebo significant share 0.13 (3 of 24, an expected small-sample excess); the stock
rose at every site. Per-site autocorrelation trends are noisy, as in the early-warning literature, so EW2 needs many
sites.

## Threats

- **Other changes at Stack Exchange.** The 2023 moderator strike, policy changes, staffing, and AI-generated answers
  are confounds. The dose correlations guard against common shocks; a site-level shock unrelated to substitution
  would not scale with dose.
- **The shock was abrupt, then ongoing.** Indicators assume slow forcing. EW1 uses repeated small perturbations (the
  New Year's dip) rather than relying on rolling indicators alone.
- **Composition.** A site's remaining users may differ from its past users, changing seasonal patterns. Reported:
  distinct answerers per week alongside posts.
- **One platform family.** A positive result shows these signatures in Stack Exchange communities, not in
  knowledge generation generally.
