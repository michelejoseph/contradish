# Ethics application (draft for the author; not submitted)

**Placeholders:** [INSTITUTION], [REVIEW BOARD], [PRINCIPAL INVESTIGATOR], [CONTACT EMAIL], [PLATFORM], [REPOSITORY], [DPO CONTACT]. Nothing is submitted without the author's approval. The application is meant to cover the pilot and the main study together, as two stages of one protocol. The cumulative-exposure study would be a separate application.

## 1. Title and summary

**Title:** How the format of an assistant's display affects what people can do on their own afterwards.

**Summary.** Adults learn simple decision rules about cases described by six on/off cues. During one practice block an automated assistant shows the correct decision for each case. In one group the case is shown as the original cues; in another, as six summary features computed from the cues by a fixed formula, with the original cues one click away. A third group does a word task instead. We then test, the same day and seven days later, how well each person decides cases alone. The study asks whether the display format changes later independent performance, holding everything else equal.

## 2. Participants

- **Who:** adults aged 18 or over, fluent in English, recruited online through [PLATFORM]. Normal or corrected vision. Desktop or laptop only.
- **Exclusions:** previous participation in this study or its pilot; the platform's own quality filters. No exclusion on any characteristic beyond these.
- **Numbers:**
  - pilot: about 90 (30 per group);
  - main study: about 300 completers (about 354 allocated), or up to 567 allocated if the pilot's preregistered sample-size rule calls for it and the investigator approves (`../GO_NOGO.md`, G7; costs in `../COSTS.md`).

## 3. Procedure

**Delivery.**
- **The page:** two online sessions run in the browser by one page (`../materials/experiment.html`), served by the study service (`../allocate.py --serve`) behind [INSTITUTION]'s HTTPS server.
- **No files to handle:** participants install nothing and never handle files. The platform sends a study link for each session.

**Session 1, about 32 minutes:**
- consent, on the platform before the link;
- learning a rule with feedback, then a short test of it;
- learning a second rule, then a short test of it;
- random assignment to one of three groups, made by the service from a sealed list;
- a practice block with the assistant, or a word task (about 10 minutes);
- a short test.

**Session 2, about 28 minutes,** opened by a link valid on days 7–9:
- tests without feedback;
- learning one new rule;
- a final block in which each participant sees cases in the format they practised with.

**Attention checks.** Three are built in, one per session part. They are recorded but used for no exclusion.

**Durations** are estimates until the pilot measures them. Payment for the main study is set from the pilot's median durations.

## 4. Risks and burdens

- **Risk level:** minimal. The tasks are abstract (Approve/Deny decisions about cue patterns) and contain no sensitive, distressing or personal content.
- **Burdens:** about 60 minutes in all, and a return visit.
- **Feedback:** participants receive no feedback on how they compare with others.

## 5. Incomplete disclosure

There is no false statement, but there is **incomplete disclosure**, named here so the board can judge it:
- **The assistant's suggestions are always correct**, and participants are not told this in advance. Telling them would change how they use the suggestions, which is part of what is studied.
- **The hypotheses are not disclosed in advance,** to avoid demand effects on the unaided tests.
- **The encoded display is labelled "assistant features"** without explaining that it is a fixed recoding of the same cues. Explaining it would change the manipulation.

The assistant is described as "an automated assistant", which is true.

**Why it is justified.** Disclosure would alter the behaviour under study, the risk is minimal, and every participant is debriefed.

**Debriefing.** Everything withheld is explained in the debriefing (`DEBRIEF.md`). It is shown at the end of session 2. It is also sent through [PLATFORM] by day 10 to every session-1 participant who has not finished, including those who did not return and those who closed the page.

## 6. Consent and withdrawal

- **Consent:** written consent online before any task (`CONSENT.md`).
- **Withdrawal during the study:** participants may stop at any time by closing the page.
- **Withdrawal afterwards:** they may ask for their data to be withdrawn by contacting [CONTACT EMAIL] with their platform ID. This is possible until the key file linking platform IDs to study IDs is deleted, 30 days after the final payment. After that, the data can no longer be found by platform ID.
- **Payment:** partial participation is paid pro rata, following the platform's rules. Partial sessions are kept unless withdrawal is asked for.

## 7. Payment

- **Session 1:** [£5.50].
- **Session 2:** [£4.75], plus a [£1.00] completion bonus.
- **Rate:** about [£10.30/hour] on the estimated durations, above the platform's recommended rate of £9 per hour. It will be adjusted to the pilot's measured median.
- **No performance pay:** pay does not depend on performance, so that pay neither differs between groups nor rewards relying on the assistant.

## 8. Data

**Collected:**
- the platform ID, kept in a separate key file, used only for payment, the session-2 invitation and the debriefing message;
- responses, response times and display interactions;
- timestamps. These are reduced to the date before publication.

**Not collected:** names, contact details, IP addresses, and demographic data beyond the platform's age and fluency screen. The study service keeps no request log. The institution's HTTPS proxy in front of it must be configured not to log IP addresses or URLs for this service. Links carry only secret session tokens, never platform or study IDs.

**Further detail:**
- storage, de-identification, retention and open publication: `DATA_MANAGEMENT.md`;
- data-protection items for UK and EU boards (controller, lawful basis, DPO, rights): `CONSENT.md`.

## 9. Benefits

None directly to participants beyond payment. The knowledge gained concerns how assistive displays should be designed so that they do not weaken people's own skills.

## 10. Conflicts of interest

[PRINCIPAL INVESTIGATOR] is the author of contradish, an open-source package that checks AI-system changes. The study tests no contradish product and uses none as an intervention. The analysis plan, code and decision rules are preregistered before data collection, and negative results will be published.

## 11. Attachments

- `CONSENT.md`
- `DEBRIEF.md`
- `RECRUITMENT.md`
- `DATA_MANAGEMENT.md`
- `../PREREGISTRATION.md`
- `../GO_NOGO.md`
- `../materials/experiment.html`
- example stimulus plans (client and key files): `../materials/example_plans/`
