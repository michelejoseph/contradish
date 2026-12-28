# Author's decisions (2026-12-27)

These are the author's decisions on the completed package (draft 1.2). They bind how the package is used until the author changes them.

## Scope

- **The package is the stopping point** for theoretical and software expansion on this line. No new theory, modules or simulations follow, unless a human reviewer identifies a specific unresolved methodological issue that needs one.
- The contradish mechanism gate stays closed.
- contradish's primary development effort moves to commercial validation and its existing authority-preservation technology.

## Design and sample size

| Decision | Status |
|---|---|
| Minimum effect of interest (SESOI) | **Kept at 0.06** balanced accuracy |
| Main-study sample size | **Not approved.** Decided only after pilot data, by the G7 rule (`GO_NOGO.md`), with the author's approval for anything above 120 per arm |
| 153 completers per arm (about 540 allocated) | **A provisional planning scenario, not a commitment.** It is the median G7 requirement in the simulated effect scenarios (`results/SUMMARY.md`). |

## Pilot

The pilot is prepared **for about £1,460**: participant costs with a 10% contingency, at the academic platform rate (`COSTS.md`). It goes ahead only when all of the following hold, and only with the author's explicit approval:
1. ethics approval from a recognised board;
2. a human methodological review of the package;
3. browser testing of the runner by people, on real devices;
4. secure deployment of the study service: HTTPS, with the proxy configured not to log IP addresses or URLs, backups, and token links issued through the platform.

**Pricing eligibility** (checked 2026-12-27):
- Prolific's 33.3% academic/non-profit fee requires an institutional email address and an Academia or Non-profit account. Personal domains such as Gmail are not eligible.
- Without an institutional affiliation the corporate rate applies: 42.8% (with VAT on the fee: pilot participant costs about £1,435, or about £1,580 with the contingency, against about £1,460).
- An academic collaborator would also provide the ethics board. That is one more reason to explore collaboration first (see below).

## Known vulnerability: selective attrition against H1

**This vulnerability is stated in the preregistration and here, and must be stated in any report:**
- If low-scoring participants drop out of arm A more than arm E before day 7, A's observed scores are inflated. The multiple imputation, which assumes data missing at random, does not remove that bias.
- In the simulation (model `mnar_against`, 100 per arm), H1's false-positive rate rose to **0.060** [0.038, 0.093], against the nominal 0.025.

**Mitigations already in the plan:**
- the two-way tipping point (A's imputed values shifted down, E's up, and both together), reported beside H1;
- the differential-attrition flag;
- the complete-case sensitivity analysis.

**What they cannot do:** none of these can establish the absence of missing-not-at-random attrition. A significant H1 whose tipping point is small, relative to plausible differences between dropouts and completers, must be reported as fragile.

## Collaboration before funds

**Substantial funds are not committed** before academic collaboration has been explored.

The research groups whose recent randomized studies are closest to this design (`../transformation-dependence/README.md` audits their papers):
- Liu, Christian, Dumbalska, Bakker and Dubey (Carnegie Mellon, UC Berkeley, Oxford, MIT, UCLA);
- Maier, Schwabe, Schneider and Feuerriegel (LMU Munich and MCML);
- Cabitza and colleagues (University of Milano-Bicocca), on human–AI decision protocols and deskilling.

**No one has been contacted.** Outreach needs the author's approval.

## Draft 1.2.1 accepted; track suspended (2026-12-27)

The author's decisions after the round-3 corrections:
- **Draft 1.2.1 is the stopping point for development.** There will be no further code, simulation or design work on this study unless a human reviewer, an ethics board or a collaborator identifies a specific unresolved defect.
- **Return and completion stay distinct.** *Participant return* means the day-7 log holds at least one valid item record. *Assessment completion* means every item of an outcome block is observed. Both are reported (prereg §3).
- **The minimum-10-observations rule is flagged for human methodological review** (prereg §6; READINESS, section C). It is used as drafted until that review.
- **The original source audit** (`encoding-source-review.zip`) is to be compared with the 1.2.1 corrections when it arrives. This is not a new general review: a further cycle happens only if the comparison shows a material unresolved defect. As of this entry the archive has not reached the working session, so the comparison has not been made.
- **Readiness kept.** The package stays ready for academic collaboration, ethics review and, eventually, pilot testing (READINESS).
- **Track suspended.** Work resumes only when those external requirements can be met: a collaborator or institution, ethics approval, human methodological review, browser testing and secure deployment. Development effort moves to contradish's core technology and commercial adoption.

## Not authorised without explicit approval

- recruiting participants;
- registering the study;
- submitting any application;
- spending money;
- contacting collaborators.
