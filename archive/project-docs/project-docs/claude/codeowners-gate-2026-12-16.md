# The CODEOWNERS gate (built 2026-12-16)

**Diagnosis that led here:** every contradish module is one primitive, a record of who may change what that the model cannot derive from text. The blocker to adoption is the cold start: contradish assumes a hand-written declaration that no organization will write.

**Fix:** compile standing from records organizations already keep. GitHub came first, because coding agents are the clearest buyer.

**Built:** `contradish codeowners` (contradish/codeowners.py), contradish/codeowners_check.py (an independent standard-library checker with its own pattern translator), docs/CODEOWNERS_GATE.md, and tests/test_codeowners.py (37 tests).

**Rules (each matches GitHub's or is stricter):**
- Ownership is read from the base of a change, never from the change itself, so editing CODEOWNERS cannot authorize itself.
- Last match wins; GitHub's pattern semantics, tested on its documented examples in both implementations.
- The actor is the principal; a bot account owns nothing.
- An approval counts only if it comes from an owner, is that reviewer's latest decision, and was given on the head commit (no collecting an approval and then pushing more).
- A team's members count only when the membership is known.

**Interfaces:**
- `gate --pr N` uses the gh CLI and reports whether GitHub itself enforces code owner review on the base branch.
- A GitHub Actions workflow for a required status check.
- A Claude Code PreToolUse hook: asks before an edit to a file someone else owns; always denies edits to CODEOWNERS or .contradish/. Configured with CONTRADISH_ACTOR.
- Signed certificates.

**Real check:** nodejs/node gave 179 rules with 0 errors. 103 files changed over 30 commits were gated, and all decisions were re-derived by the checker.

**Next wedges:** identity systems (Okta, Google groups), Jira/Linear approvals, Slack decisions (act serve exists). The pitch is an organization's scattered records of authority compiled into one register that agents read.

**Delivered:** to Michele's Desktop repo, uncommitted. The retention study (0fb1c47) and the anomaly study (a33c23f) are pushed.
