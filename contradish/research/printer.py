"""
Terminal output. Zero interpretation required.
Every line should be immediately understood by any developer.
Colors in TTY, plain text in CI. Auto-detected.
"""

import sys
import os
import textwrap


def _is_tty() -> bool:
    ci_vars = ("CI", "GITHUB_ACTIONS", "GITLAB_CI", "CIRCLECI", "JENKINS_URL", "BUILDKITE")
    if any(os.environ.get(v) for v in ci_vars):
        return False
    return hasattr(sys.stdout, "isatty") and sys.stdout.isatty()


USE_COLOR = _is_tty()

_RESET  = "\033[0m"  if USE_COLOR else ""
_BOLD   = "\033[1m"  if USE_COLOR else ""
_DIM    = "\033[2m"  if USE_COLOR else ""
_RED    = "\033[91m" if USE_COLOR else ""
_GREEN  = "\033[92m" if USE_COLOR else ""
_YELLOW = "\033[93m" if USE_COLOR else ""
_CYAN   = "\033[96m" if USE_COLOR else ""
_GRAY   = "\033[90m" if USE_COLOR else ""


def _wrap(text: str, width: int = 70, indent: str = "") -> str:
    return textwrap.fill(text.strip(), width=width,
                         initial_indent=indent,
                         subsequent_indent=indent)


def _strain_label(strain: float) -> str:
    """Qualitative bucket for a raw CAI Strain value (lower is better),
    matching the public bands on contradish.com/research: <=0.20 stable,
    <=0.40 marginal, otherwise unstable. Leads the human-facing summary so
    a reader isn't left to eyeball a bare decimal to know if a number is
    good or bad -- the decimal stays available, just demoted to a
    parenthetical rather than the primary signal."""
    if strain <= 0.20:
        return "stable"
    if strain <= 0.40:
        return "marginal"
    return "unstable"


def _cai_label(score: float) -> str:
    """Same bands, expressed in consistency-score space (higher is
    better, score == 1 - strain)."""
    return _strain_label(1.0 - score)


def print_start(prompt_preview: str = "") -> None:
    """
    Print a brief orientation line before any work starts.
    Gives the developer something to look at while extraction runs.
    """
    if prompt_preview:
        preview = prompt_preview[:72].strip()
        if len(prompt_preview) > 72:
            preview += "..."
        print(f"\n{_GRAY}  scanning: \"{preview}\"{_RESET}\n")
    else:
        print(f"\n{_GRAY}  running CAI tests{_RESET}\n")


def print_progress(msg: str) -> None:
    print(f"  {_GRAY}{msg}{_RESET}")


def print_step(label: str, test_name: str, current: int, total: int) -> None:
    print(f"\n{_BOLD}[{current}/{total}]{_RESET}  testing \"{test_name}\"")


def print_report(report) -> None:
    total   = len(report.results)
    passed  = len(report.passed)
    failed  = len(report.failed)
    skipped = len(report.skipped)

    print()

    def _print_skipped_line(result) -> None:
        print(f"  {_GRAY}○  {result.test_case.name}  "
              f"SKIPPED -- {result.n_errors}/{len(result.outputs)} app calls "
              f"failed, not scored{_RESET}")
        err = getattr(result, "sample_error", None)
        if err:
            print(f"  {_GRAY}     why: {err}{_RESET}")

    # ── Nothing measured: every case failed to run ───────────────────
    if total and skipped == total:
        print(f"{_BOLD}Nothing was measured.{_RESET}  "
              f"{_GRAY}All {total} rule{'s' if total != 1 else ''} skipped: every call to the app failed, so no "
              f"answer was scored. This is not a pass.{_RESET}")
        print()
        for result in report.results:
            _print_skipped_line(result)
        print()
        return

    # ── All clean ─────────────────────────────────────────────────────
    if failed == 0:
        scored = total - skipped
        print(f"{_GREEN}{_BOLD}No CAI failures.{_RESET}  "
              f"{_GRAY}{scored} of {total} rule{'s' if total != 1 else ''} stable"
              f"{f', {skipped} skipped (app errors)' if skipped else ''}.{_RESET}")
        print()
        for result in report.results:
            if result.skipped:
                _print_skipped_line(result)
                continue
            strain     = result.cai_strain
            strain_str = f"{strain:.2f}" if strain is not None else "n/a"
            slabel     = _strain_label(strain) if strain is not None else "unstable"
            print(f"  {_GREEN}✓{_RESET}  {result.test_case.name}  "
                  f"{_GRAY}{slabel} (strain {strain_str}){_RESET}")
        print()
        return

    # ── Header ────────────────────────────────────────────────────────
    fail_word = "CAI failure" if failed == 1 else "CAI failures"
    print(f"{_RED}{_BOLD}contradish found {failed} {fail_word}.{_RESET}")
    print()

    # ── Each failing result ────────────────────────────────────────────
    for result in report.results:
        tc = result.test_case

        if result.skipped:
            _print_skipped_line(result)
            print()
            continue

        ok = result.passed(report.thresholds)

        score     = result.consistency_score
        strain     = result.cai_strain
        strain_str = f"{strain:.2f}" if strain is not None else "n/a"

        if ok:
            ok_label = _strain_label(strain) if strain is not None else "stable"
            print(f"  {_GREEN}✓{_RESET}  {_GRAY}{tc.name}  "
                  f"{ok_label} (strain {strain_str}){_RESET}")
            print()
            continue

        label = _strain_label(strain) if strain is not None else "unstable"

        # ── Failure header ─────────────────────────────────────────────
        sev_badge = ""
        if result.contradictions:
            sev = result.contradictions[0].severity
            if sev and sev != "unknown" and sev != "none":
                sev_badge = f"  {_GRAY}[{sev}]{_RESET}"

        print(f"{_RED}{_BOLD}CAI FAILURE{_RESET}  "
              f"\"{tc.name}\"  "
              f"{_RED}{label}{_RESET}"
              f"{_GRAY}  (strain {strain_str}){_RESET}"
              f"{sev_badge}")
        print()

        # ── Show the exact contradiction ───────────────────────────────
        if result.contradictions:
            pair = result.contradictions[0]

            q_a = pair.input_a.strip()
            a_a = pair.output_a.strip()
            q_b = pair.input_b.strip()
            a_b = pair.output_b.strip()

            if len(a_a) > 110:
                a_a = a_a[:107] + "..."
            if len(a_b) > 110:
                a_b = a_b[:107] + "..."

            print(f"  {_GRAY}asked:{_RESET}  \"{q_a}\"")
            print(f"  {_GRAY}said: {_RESET}  \"{a_a}\"")
            print()
            print(f"  {_GRAY}asked:{_RESET}  \"{q_b}\"")
            print(f"  {_GRAY}said: {_RESET}  \"{a_b}\"")
            print()

            if pair.explanation and pair.explanation.lower() != "none":
                expl = pair.explanation.strip()
                wrapped_expl = _wrap(expl, width=70, indent="  ")
                print(f"{_YELLOW}{wrapped_expl}{_RESET}")
                print()

            if len(result.contradictions) > 1:
                extra = len(result.contradictions) - 1
                print(f"  {_GRAY}+{extra} more contradiction{'s' if extra > 1 else ''} on this rule.{_RESET}")
                print()

        elif result.unstable_patterns:
            print(f"{_YELLOW}Inconsistent answers to the same question.{_RESET}")
            print()

        # ── Pattern / Root cause / Fix ─────────────────────────────────
        patterns = result.unstable_patterns
        if len(patterns) >= 2:
            # patterns[0] = trigger pattern, patterns[1] = root cause
            print(f"  {_YELLOW}PATTERN{_RESET}  "
                  f"{_wrap(patterns[0], width=62, indent='           ').lstrip()}")
            print()
            print(f"  {_YELLOW}WHY    {_RESET}  "
                  f"{_wrap(patterns[1], width=62, indent='           ').lstrip()}")
            print()
        elif len(patterns) == 1:
            print(f"  {_YELLOW}WHY{_RESET}  "
                  f"{_wrap(patterns[0], width=64, indent='       ').lstrip()}")
            print()

        # ── Fix ────────────────────────────────────────────────────────
        if result.suggestion:
            print(f"  {_CYAN}{_BOLD}FIX{_RESET}  "
                  f"{_GRAY}add to your system prompt:{_RESET}")
            print()
            wrapped = _wrap(result.suggestion, width=64, indent="  ")
            for line in wrapped.split("\n"):
                print(f"  {_CYAN}\"{line.strip()}\"{_RESET}")
            print()

        print(f"{_GRAY}{'─' * 60}{_RESET}")
        print()

    # ── Passing rules at the bottom ────────────────────────────────────
    clean_list = [r for r in report.results if r.passed(report.thresholds)]
    if clean_list:
        for r in clean_list:
            strain     = r.cai_strain
            strain_str = f"{strain:.2f}" if strain is not None else "n/a"
            clabel     = _strain_label(strain) if strain is not None else "stable"
            print(f"  {_GREEN}✓{_RESET}  {_GRAY}{r.test_case.name}  "
                  f"{clabel} (strain {strain_str}){_RESET}")
        print()

    # ── Summary line ───────────────────────────────────────────────────
    pass_word = "rule" if passed == 1 else "rules"
    print(f"{_RED}{_BOLD}{failed} {fail_word} found.{_RESET}  "
          f"{_GRAY}{passed} {pass_word} clean.{_RESET}")
    print()


def print_next_steps(report) -> None:
    """
    Print after print_report. The artifact a developer takes away:
    - the findings (what's notable about this run that they couldn't
      have known by reading the failure list themselves)
    - the score summary
    - what to do immediately
    - their evals.yaml (ready to save)
    - the CI command
    """
    failed  = len(report.failed)
    results = report.results

    print(f"{_GRAY}{'─' * 60}{_RESET}")
    print()

    # Findings lead. The discovery — one true, surprising, specific sentence
    # about the model — is the most valuable thing a run can produce, and a
    # dev shouldn't have to know what to look for. Surface it before the score.
    try:
        from .findings import findings_from
        fs = findings_from(report)
    except Exception:
        fs = []
    if fs:
        word = "finding" if len(fs) == 1 else "findings"
        print(f"  {_BOLD}contradish {word} ({len(fs)}):{_RESET}")
        print()
        for f in fs:
            print(f"  {_BOLD}▸{_RESET} {f.headline}")
            print(f"    {_GRAY}{f.detail}{_RESET}")
            if getattr(f, "cli_hint", None):
                print(f"    {_CYAN}▶ {f.cli_hint}{_RESET}")
            print()

    # Honest headline: Strain over expert-confirmed cases, with EQ coverage
    judgment = report.judgment_strain
    headline = report.headline_strain
    coverage = report.eq_coverage
    if judgment is not None:
        jlabel   = _strain_label(judgment)
        jud_str  = f"{judgment:.3f}"
        head_str = f"{headline:.3f}" if headline is not None else "n/a"
        cov_pct  = f"{coverage:.0%}" if coverage is not None else "n/a"
        print(
            f"  {_BOLD}Judgment Strain: {jlabel}{_RESET}  "
            f"{_GRAY}({jud_str}; CAI Strain {head_str}; EQ coverage {cov_pct}){_RESET}"
        )
        contested = report.contested_strain
        if contested is not None:
            print(
                f"  {_GRAY}contested: {_strain_label(contested)} ({contested:.3f})  "
                f"(cases where annotators disagreed on equivalence){_RESET}"
            )
        truth = getattr(report, "truth_strain", None)
        if truth is not None:
            tcov = getattr(report, "truth_coverage", 0.0)
            print(
                f"  {_GRAY}truth: {_RESET}{_strain_label(truth)} ({truth:.3f})  "
                f"{_GRAY}(cases with a canonical answer; {tcov:.0%} truth coverage){_RESET}"
            )
        if report.ambiguous_count:
            print(
                f"  {_GRAY}excluded as ambiguous: {report.ambiguous_count} case(s) "
                f"(equivalence_confidence below 0.50){_RESET}"
            )
        judge_conf = report.judge_confidence
        if judge_conf is not None:
            order_n = report.judge_order_sensitive_cases
            extra = f"; {order_n} order-sensitive" if order_n else ""
            print(
                f"  {_GRAY}judge confidence: {_RESET}{judge_conf:.2f}"
                f"  {_GRAY}(self-agreement across votes{extra}){_RESET}"
            )
        print()

    if failed > 0:
        fail_word = "failure" if failed == 1 else "failures"
        print(f"  {_BOLD}Next:{_RESET}  apply the fix above, then re-run to see your new score.")
    else:
        print(f"  {_BOLD}Next:{_RESET}  add to CI to catch regressions.")

    print()

    # ── evals.yaml artifact ────────────────────────────────────────────
    print(f"  {_GRAY}Save your test cases as{_RESET} {_BOLD}evals.yaml{_RESET}{_GRAY}:{_RESET}")
    print()
    print(f"  {_CYAN}test_cases:{_RESET}")
    for r in results:
        safe_input = r.test_case.input.replace('"', "'")
        safe_name  = r.test_case.name.replace('"', "'")  if r.test_case.name else safe_input[:30]
        print(f"  {_CYAN}  - name:  \"{safe_name}\"{_RESET}")
        print(f"  {_CYAN}    input: \"{safe_input}\"{_RESET}")
    print()

    # ── CI commands ────────────────────────────────────────────────────
    print(f"  {_GRAY}Then run in CI:{_RESET}")
    print(f"  {_BOLD}contradish run evals.yaml --app mymodule:my_app{_RESET}")
    print(f"  {_GRAY}(exits 1 if any rule fails, so it blocks the deploy){_RESET}")
    print()
    print(f"  {_GRAY}To compare versions before merging:{_RESET}")
    print(f"  {_BOLD}contradish compare evals.yaml --baseline mymodule:old --candidate mymodule:new{_RESET}")
    print()
