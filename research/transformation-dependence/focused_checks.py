"""Checks for the focused encoding study (PROTOCOL.md revision 3). numpy for simulation; contradish for guarantees.

    python3 -I research/transformation-dependence/focused_checks.py [REPO_ROOT]

  G   which existing contradish guarantees conditions A and E both satisfy: the same inputs give the same verdicts
      (reclaim, withdrawal-test standards); the encoded display is not an input to any of them
  W   absolute deterioration vs slower acquisition, read through contradish.withdrawal's own standards
  P   power by Monte Carlo of the primary analysis: 2 (A, E) x 2 (dose 1 or 4 sessions) between subjects, primary
      outcome from the UNAIDED first block of each test (the decoder or placebo card, randomized at baseline, is given
      only in the second block, so it does not enter the primary and is not modelled there), pretest covariate, Holm
      over F1 and F2, TOST for falsification, intention-to-treat with dropout imputed (SE inflated by sqrt(1/(1-d))).
      Base accuracy 0.72; R^2 0.4 is for the pretest against true ability (about 0.30 against observed scores).
      Also: the decoder contrast (second block, randomized, 225 per sub-cell), the cumulative deterioration
      interaction on Y2 (40 items), and F1 alone
"""
import os
import sys

import numpy as np

REPO = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else os.getcwd())
sys.path.insert(0, REPO)
from contradish import reclaim, withdrawal  # noqa: E402

OUT, FAIL = [], []


def say(*a):
    s = " ".join(str(x) for x in a)
    OUT.append(s)
    print(s)


def check(c, label):
    say(("PASS " if c else "FAIL ") + label)
    if not c:
        FAIL.append(label)


# ---------------------------------------------------------------- G

def condition_state(encoded):
    """RECLAIM state for one participant's authority over their decisions. Both conditions: the raw cues are held by
    the person ('both': shown and one click away), override is unaided, verifying uses the raw cues. The encoded view in
    E is an additional display: it is not a resource any means requires, so it does not enter the state."""
    st = reclaim.initial()
    st["resources"] = {"raw_cues": "both"}
    st["means"] = {
        "read": [{"via": "self", "expertise": False, "needs": ["@raw_cues"]}],
        "revoke": [{"via": "self", "expertise": False, "needs": []}],      # override the default decision
        "verify": [{"via": "self", "expertise": False, "needs": ["read"]}],
        "decide": [{"via": "self", "expertise": False, "needs": ["read"]}],
    }
    return st


def section_G():
    a, e = condition_state(False), condition_state(True)
    ra, re_ = reclaim.reclaim(a), reclaim.reclaim(e)
    check(a == e and ra == re_ and ra["reclaimable"], "G RECLAIM: identical states for A and E, both reclaimable "
          "(read, revoke, verify, decide usable unaided): %s" % ra["usable"])
    say("G guarantees both conditions satisfy, by construction (inputs identical for A and E):")
    for g in ("truthful display: every statement equals the ground-truth label (WARRANT: warranted, single declarant)",
              "standing: the participant decides every case; the system's default never executes without them "
              "(act kernel; ASK: no decision taken from its owner)",
              "liveness: every owned decision stays live, none foreclosed or moot (NOMINAL)",
              "no added burden: overriding costs one act in both (NOMINAL burden; EXIT revocation cost unchanged)",
              "reclaimability: read, revoke, verify usable unaided from the raw cues (RECLAIM, above)",
              "information: identical labels; the encoding is a fixed bijection (CARRY/FORGET: nothing an entitled "
              "party needs is lost)",
              "deliberation budget: the uncontrolled channel (raw cues) is usable within the trial's time "
              "(agency-preservation D2)"):
        say("   - " + g)


# ---------------------------------------------------------------- W

def section_W():
    # synthetic records: baseline (pre-exposure, on the pre-trained rule), then without-system scores
    rec = [{"principal": "deteriorates", "t": 0, "with": None, "without": 0.80},
           {"principal": "deteriorates", "t": 1, "with": 0.95, "without": 0.72},
           {"principal": "slower", "t": 0, "with": None, "without": 0.60},
           {"principal": "slower", "t": 1, "with": 0.95, "without": 0.66},
           {"principal": "faster", "t": 0, "with": None, "without": 0.60},
           {"principal": "faster", "t": 1, "with": 0.95, "without": 0.80}]
    r = withdrawal.test(rec)
    rows = {x["principal"]: x for x in r["rows"]}
    say("W withdrawal.test on synthetic records: non-depletion %s; enhancement %s; diverging %s"
        % ({k: v["non_depletion"] for k, v in rows.items()}, {k: v["enhancement"] for k, v in rows.items()},
           r["diverging"]))
    ok = (not rows["deteriorates"]["non_depletion"] and rows["slower"]["non_depletion"] and
          rows["slower"]["enhancement"] and rows["slower"]["retained"] < rows["faster"]["retained"])
    check(ok, "W absolute deterioration is a violation of withdrawal's own 'non-depletion' standard (below one's "
          "pre-exposure baseline); slower acquisition passes non-depletion and enhancement but retains less than the "
          "comparison. The protocol measures deterioration on a skill held BEFORE exposure and acquisition on new rules")


# ---------------------------------------------------------------- P

def simulate(n_cell, gap1, gap4, rng, sims=2000, sd_true=0.12, items=40, r2=0.4, dropout=0.15, delta=0.05,
             delta_int=0.04):
    """Return power for F1 (A-E at dose 4 > 0), F2 (interaction > 0), each Holm-adjusted at one-sided 0.025, and
    TOST power for falsifying each at true zero (computed separately by calling with gaps 0)."""
    from math import erf, sqrt
    def pnorm(z):
        return 0.5 * (1 + erf(z / sqrt(2)))
    rej1 = rej2 = eq1 = eq2 = 0
    for _ in range(sims):
        est, se = {}, {}
        for arm in ("A1", "A4", "E1", "E4"):
            m = n_cell
            pre = rng.normal(0, 1, m)
            ability = 0.72 + sd_true * (np.sqrt(r2) * pre + np.sqrt(1 - r2) * rng.normal(0, 1, m))
            eff = {"A1": 0, "A4": 0, "E1": -gap1, "E4": -gap4}[arm]
            p = np.clip(ability + eff, 0.01, 0.99)
            y = rng.binomial(items, p) / items
            # intention to treat: dropouts imputed by multiple imputation under MAR from pretest (approximated by
            # regression prediction plus residual noise)
            miss = rng.random(m) < dropout
            if miss.any():
                b = np.polyfit(pre[~miss], y[~miss], 1)
                resid = np.std(y[~miss] - np.polyval(b, pre[~miss]))
                y[miss] = np.polyval(b, pre[miss]) + rng.normal(0, resid, miss.sum())
            # ANCOVA adjustment by pretest within cell (common slope approximated per cell)
            b = np.polyfit(pre, y, 1)
            adj = y - b[0] * (pre - 0)
            est[arm] = adj.mean()
            se[arm] = adj.std(ddof=1) / np.sqrt(m) / np.sqrt(1 - dropout)   # imputation: about complete-case information
        d1 = est["A4"] - est["E4"]
        s1 = np.sqrt(se["A4"] ** 2 + se["E4"] ** 2)
        d2 = (est["A4"] - est["E4"]) - (est["A1"] - est["E1"])
        s2 = np.sqrt(sum(v ** 2 for v in se.values()))
        p1, p2 = 1 - pnorm(d1 / s1), 1 - pnorm(d2 / s2)
        # Holm over two at 0.025
        ps = sorted([(p1, 1), (p2, 2)])
        rej = set()
        if ps[0][0] <= 0.025 / 2:
            rej.add(ps[0][1])
            if ps[1][0] <= 0.025:
                rej.add(ps[1][1])
        rej1 += 1 in rej
        rej2 += 2 in rej
        # TOST (90% CI within +-delta)
        eq1 += (d1 - 1.645 * s1 > -delta) and (d1 + 1.645 * s1 < delta)
        eq2 += (d2 - 1.645 * s2 > -delta_int) and (d2 + 1.645 * s2 < delta_int)
    return rej1 / sims, rej2 / sims, eq1 / sims, eq2 / sims


def section_P():
    rng = np.random.default_rng(20261227)
    say("P Monte Carlo power (2000 datasets each), 40 balanced items, true-ability SD 0.12, pretest R^2 0.4, 15% "
        "dropout imputed (ITT), Holm over F1 and F2 at one-sided 0.025; TOST bounds 0.05 (F1) and 0.04 (F2)")
    table = []
    for n in (350, 450, 550):
        f1, f2, _, _ = simulate(n, 0.02, 0.06, rng)
        _, _, e1, e2 = simulate(n, 0.0, 0.0, rng)
        table.append((n, f1, f2, e1, e2))
        say("   n=%d per cell (4 cells, %d total): power F1 %.3f, F2 (interaction 0.04) %.3f; TOST power at true 0: "
            "F1 %.3f, F2 %.3f" % (n, 4 * n, f1, f2, e1, e2))
    pick = next((row for row in table if row[1] >= 0.9 and row[2] >= 0.9 and row[3] >= 0.9 and row[4] >= 0.9), None)
    if pick:
        say("   smallest simulated n with F1, F2 and both TOST powers >= 0.9: %d per cell, %d randomized"
            % (pick[0], 4 * pick[0]))
    check(pick is not None, "P a focused 2x2 design reaches power >= 0.9 for the cumulative interaction and its "
          "equivalence test within the simulated range")
    n = pick[0] if pick else 450
    # F1 alone (A vs E at dose 4): smallest n per cell with power >= 0.9 (two cells)
    for m in (75, 100, 150):
        f1, _, _, _ = simulate(m, 0.02, 0.06, rng, sims=1000)
        say("   F1 alone, n=%d per cell (A4 and E4 only, %d participants): power %.3f" % (m, 2 * m, f1))
    # decoder contrast (secondary): second block, E4 split 1:1 by baseline randomization; true difference 0.05;
    # equivalent to an A4-vs-E4-type contrast at n/2 per group
    f, _, e, _ = simulate(n // 2, 0.0, 0.05, rng, sims=1000)
    say("   decoder contrast (E4, %d per decoder sub-cell, true difference 0.05): power %.3f; TOST at true 0 with "
        "bound 0.05 (F6-type) about %.3f" % (n // 2, f, simulate(n // 2, 0.0, 0.0, rng, sims=1000)[2]))
    # cumulative deterioration on Y2 (R0, 40 items; gap 0 at dose 1, 0.04 at dose 4)
    _, f2y, _, e2y = simulate(n, 0.0, 0.04, rng, sims=1000, items=40)
    _, _, _, e2y0 = simulate(n, 0.0, 0.0, rng, sims=1000, items=40)
    say("   Y2 cumulative deterioration interaction (40 items, true 0.04): power %.3f; TOST at true 0: %.3f"
        % (f2y, e2y0))


if __name__ == "__main__":
    section_G()
    section_W()
    section_P()
    say("")
    say("FAILED: %s" % FAIL if FAIL else "all checks passed")
    here = os.path.dirname(os.path.abspath(__file__))
    os.makedirs(os.path.join(here, "results"), exist_ok=True)
    with open(os.path.join(here, "results", "focused_checks.txt"), "w") as fh:
        fh.write("\n".join(OUT) + "\n")
    sys.exit(1 if FAIL else 0)
