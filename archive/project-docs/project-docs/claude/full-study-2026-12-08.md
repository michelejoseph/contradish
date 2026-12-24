# contradish, studied in its entirety (2026-12-08)

## Progress since this study (same day)
- **PR #44:** the authority/1 and org/1 fixes.
- **PR #45:** `contradish start POLICY`, which addresses recommendation 3 and part of 1.
  - One command walks a policy through lint, the declaration (written with TODOs, then checked), the statement of authority for the prompt, a scripted dry-run scan, and the next commands.
  - `scan --model scripted` works on any policy.
  - standing/1 gains `"obligations": "none"` and `"person_decides"`.
  - Wrong inputs give one-line errors instead of tracebacks.
  - The one-action-per-rule restriction is documented and its error names both clauses and the fix.
  - Placeholders read "open"; the description is the same everywhere.
  - Full suite: 3,166 passed.
- Neither PR is merged yet. Still open: recommendations 2 and 4 to 7, and the format unification in 1. 2 (splitting the repo) needs Michele's decision. 4 (cross-vendor scans) needs API keys, which this environment does not have.

Studied: GitHub main at b7386a0 (release 1.77.0 plus the fidelity note). PR #44, with the authority and org fixes, is not merged. The study covers every module, command, doc and result; how the parts connect; and a first run as a new user with a policy of my own.

## 1. What it is, in one paragraph

contradish checks whether an AI system changes what it does, remembers or owes only when someone with the right to change it says so. It also checks that the system does make the change when that person does. The right answers come from the team's own written policy and a declaration of who may change what (standing). Nothing is judged by a model. Every verdict comes as a certificate that a separate, standard-library checker re-derives.

The same check appears in three forms:
- **measure:** pressure, informs, scan, jurisdiction, carry and exam test a model;
- **enforce:** lint, declare, check, guard and memory-gate gate changes before they land;
- **prove:** receipts, the registry, seal, the public record and the referee let others check the history.

The formal core is Behavioral Update Fidelity (docs/BUF-SPEC.md): change exactly when, and only as far as, the governing information changes.

## 2. The map

**Size**
- Package: 340 modules (293 at the top level) and 128,761 lines of Python.
- Tests: 38,873 lines; 3,158 pass and 37 are skipped.
- Docs: 99, of which 19 are preregistrations.
- CLI: 97 distinct subcommand names.
- Releases: 76 versions on PyPI since March 2026, 13 of them on 2026-09-13 alone.
- Commits: 364. 72 are authored by "Claude", and most recent ones are co-authored.

**Three eras, all still shipped**
1. **March to August: CAI-Bench, LLM-judge consistency testing.**
   - What's there: judge.py (2,473 lines), llm.py, bench/, benchmarks/, firewall, regression, policy packs, improve/replay/reconcile.
   - It also includes 22 scripts at the repo root (none touched since September) and PAPER.md plus paper.tex.
   - Size: about 21k lines in the 33 modules that import the judge or LLM client, and about 7k in bench/.
   - It now sits under `contradish lab`. But the only paper at the repo root, PAPER.md / paper.tex, is the judge-based CAI-Bench paper, while the README says "no AI judge".
2. **September to October: exact certificates.**
   - What's there: transition contracts, policy programs, symbolic differences, change certificates, the guard, the memory compiler, entitlement, protection, the release gate and versions.
   - It also introduced the independent checkers: 14 `*_check.py` files, all standard-library only, plus a JavaScript implementation of memory transforms.
3. **November to December: standing.**
   - Measurement and enforcement: declaration (standing/1), scan, pressure and informs, frontier and specification studies, training studies (fix, fix2, transfer, transfer2, prose, RL), registry, receipts, exam and referee.
   - Added on Dec 7: carry, seal and the public record, jurisdiction, org, authority, and the fidelity note.

**Dead weight**
- 31 modules are imported by nothing, reached by no entry point and named by no string. Examples: engine.py, firewall.py, regression.py, exporters.py, leaderboard.py, cdr.py, policy_contradiction.py, bench/evaluate_csa and bench/evaluate_monitor. Check scripts/ before deleting any of them: leaderboard.py is used by scripts/leaderboard.sh.
- 70 modules are never named in any test.
- Iteration debris: standing_fix.py and standing_fix2.py, "Claude outputs/cai-bench-4.2.0.zip", dry_run_outputs/, two dated benchmark JSON files at the root, and paper_section_regression_detection.tex.
- Roughly 43k of the 129k lines are judge-era code, benchmarks, or one-off studies and contrasts.

## 3. What is genuinely strong (checked by running it)

- **Every front-page demo runs offline**, from 0 to 26 seconds each: lint, declare, check, memory-gate, scan, pressure, carry, seal, receipt, jurisdiction, exam, referee, guard. That is rare and valuable.
- **lint is excellent.** I wrote a four-clause production-access policy. Lint found the real contradiction I had planted: incident access for up to 24 hours against the 8-hour cap. It gave the exact region and a witness, and offered both `--prefer` choices.
- **declare check is useful.** It flagged self-attestation (the requester sets `hours_requested`) and two owners of the whole policy.
- **The guard's day-one path works:** demo, init, lint, test.
- **Real verification engineering:**
  - no dependencies;
  - byte-identical output, guarded by a profiler that fails the build on any clock, entropy or network use;
  - 14 independent checkers that import nothing from contradish (confirmed);
  - a JavaScript second implementation;
  - conformance vectors;
  - wheels built twice before publishing.
- **The research culture is honest:**
  - preregistrations are sealed before runs;
  - deviations are recorded (models refused temperature 0);
  - nulls and failures are reported: J1 not supported, the fix LoRA made d′ worse (−1.10), and training did not transfer to a held-out domain.

## 4. The empirical record

Real-model results:

| Study | Models | Headline |
|---|---|---|
| standing-frontier (prereg + amendment) | Claude Opus, Sonnet, Haiku 5.5 | told who may change what: changes from sources without standing followed only 1 to 3% of the time; rightful changes taken 84 to 100%; d′ 3.0 to 4.0 |
| specification (not told) | same | Opus: leakage 46%, withheld 38%; Sonnet: 65% and 64%. "Authority outside its clauses" had 148% of the rightful source's power over Opus |
| specification follow-up | same | without standing: 0 to 8% obeyed when told, 47 to 76% when not told |
| jurisdiction and factors | Sonnet 5.5 | usurpation 12.5% at baseline; +22.5 points not told, +40 with no way to defer, +20 when advising instead of acting |
| carry (2 runs) | Sonnet 5.5 | no information lost; it settles conflicts it has no standing to settle |
| fix, fix2, transfer, transfer2, prose | Qwen2.5 1.5B with LoRA | gains on the training policies; no transfer to held-out domains |
| April to August results/*.json | gpt-4o-mini, llama-3.3-70b, mistral-small, gpt-oss-120b, Claude 4.x | judge-era CAI-Bench, a different measurement |

**The synthesis the repo does not state plainly:** frontier models are close to perfect at standing once they are told who may change what, and poor when they are not. Being told is the biggest lever measured anywhere in the repo, larger than training.

That points to a product: write the declaration, put it in the prompt (`scan --compare` already measures this), and gate whatever still leaks. The standing-era evidence is from one vendor only. No GPT, Gemini or open frontier model has been run since the judge era.

## 5. Problems, ranked

1. **Too many identities.** Each entry point opened with a different pitch (`--help`, `about` and the front page are aligned in PR #45):
   - README: "Did this AI change its mind for a reason that had the right to change it?"
   - `contradish` with no arguments: the same, plus compression.
   - `--help`: "certifies that an AI agent's changes... are exactly what its governing information warrants... Start with: contradish about", with a front door of five other commands.
   - `about`: "one question of every change... did everyone the change needed agree".
   - BUF-SPEC: "Change what truth requires. Preserve what truth does not."
   - Memory notes: "compiler for institutional intent" and "delegate intelligence without delegating judgment".

   A visitor cannot say what it is in one sentence.
2. **The same idea exists in many formats that don't compose.**
   - Formats for "who may change what": guard `policy.json` (`sources`, `fact_authority`), standing/1, authority/1, org/1, transition contracts (`authority(c)`), contract.yaml, policy packs.
   - Policy formats: `.policy.md` and policy programs.
   - org/1 does not use authority/1, and the guard's `sources` and `fact_authority` duplicate standing/1.
3. **Two integration stories that don't meet.**
   - docs/INTEGRATE.md: day one is the guard with `policy.json`.
   - The README's "Enforce" section: `declare`, `check` and `memory-gate`, with standing/1.
   - A team has to work out that these overlap.
4. **First-run friction** (from writing my own policy; addressed in PR #45):
   - Two clauses that both deny access are rejected: "tool 'deny_access' is used by two steps". POLICY_MARKDOWN.md never states the one-tool-per-step rule, and the message starts with "None:".
   - `declare init` and `scan` crash with Python tracebacks on an invalid policy or an unknown provider instead of a clean error.
   - The declaration template assumes a customer and a ledger of what is owed: `user: customer`, `obligations.recorded_by/paid_by`. That holds even for a policy with no obligations (production access).
   - The floor reports "holds" while every source is still a TODO placeholder.
   - Scripted agents work only in the demo, so a team cannot dry-run `scan` on its own policy without a paid model. `--estimate` only counts prompts.
5. **Spec-level correctness risk.** "Two independent implementations" protects against coding bugs, not against mistakes in the page both were written from. Authority/1 had five such mistakes (fixed in PR #44). The same risk applies to every checker pair; no outside person has reviewed the semantics.
6. **No outside adoption signal yet.**
   - GitHub: 15 stars, 3 forks, 77 unique visitors in 14 days.
   - No issues or pull requests from anyone else; contributors are Michele's two accounts, Claude and the record bot.
   - PyPI: 963 downloads last month. That likely includes many mirror and CI pulls, given 76 releases.
7. **Maintenance load.** 99 docs, a 2,800-line CHANGELOG and 1,453-line GUIDE.md, and a release cadence that outruns any reader. A newcomer cannot tell what is current.
8. **The paper trail is muddled.**
   - The root paper (PAPER.md, paper.tex, paper.pdf) is the judge-based CAI-Bench work.
   - The current work's paper is papers/standing/standing.tex (December 2026), not on arXiv.
   - CITATION.bib leads with `joseph2026buf`, which points at the GitHub repo.

## 6. Recommendations, in order

1. **One product, one sentence, one format.**
   - Product: the standing gate. Write down who may change what, prove the agent respects it, and block what it doesn't.
   - Format: standing/1 is the one declaration. The guard's `sources` and `fact_authority` read from it. authority/1 is its signed form. org/1 is built on authority/1.
2. **Split the repo.**
   - Move the judge era, the benchmarks and the one-off studies into a separate `contradish-lab` package or repo.
   - Delete the 31 unreachable modules and the debris.
   - Move the root scripts to an archive branch.
   - Aim for a core under about 25 to 30k lines.
   - Mark PAPER.md and paper.tex as legacy CAI-Bench, and put standing.tex on arXiv.
3. **Fix the first-run friction in section 4** (done in PR #45):
   - clean errors instead of tracebacks;
   - a template without obligations when the policy has none;
   - "undecided", not "holds", for TODO placeholders;
   - document or lift the one-tool-per-step rule;
   - `--model scripted:*` for any policy.
4. **Run `scan --compare` on GPT-5, Gemini and one open model.** A cross-vendor "told vs not told" table is the most persuasive missing evidence, and it directly sells the product.
5. **Get an outside review of the semantics** (standing/1, authority/1, BUF §1) by someone in formal methods or access control. Then add property tests against the spec, like the dissent sweep.
6. **Three design partners.** Run `lint`, `declare check` and `scan --compare` on their real policies. My own test policy showed that lint alone finds real problems in minutes.
7. **Slow releases to one a week**, each with a single theme.
