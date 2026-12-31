"""
contradish CLI

Usage:
    # From a system prompt string directly
    contradish "You are a support agent. Refunds within 30 days only."

    # From a file
    contradish --prompt system_prompt.txt --app mymodule:my_app

    # Manual test cases from YAML
    contradish run evals.yaml --app mymodule:my_app
"""

import sys
import os
import argparse
import importlib
import json
from typing import Callable, Optional




def _run_or_not_measured(suite, **kw):
    """Run the suite. Calls to the app are retried and a case whose calls fail is skipped; a call to the judge that
    fails (a bad key, no credit, a retired model) stops the run. Say so in one line and exit 2, "not measured",
    instead of a traceback that a CI log reports as an ordinary failure."""
    try:
        return suite.run(**kw)
    except KeyboardInterrupt:
        raise
    except Exception as e:      # noqa: BLE001  a provider's own error type; the package depends on none
        print(f"\n  NOT MEASURED: the run stopped because a call to the model failed: {type(e).__name__}: "
              f"{str(e)[:300]}\n", file=sys.stderr)
        sys.exit(2)

def _gate_exit(report) -> int:
    """The exit code of a run used as a gate. A run in which no case could be scored (every call to the app failed)
    measured nothing, so it does not pass: exit 2, the same as any other run that could not do its job. A run with
    some cases skipped is scored on the rest, and says how many were skipped."""
    results = getattr(report, "results", None) or []
    skipped = len(getattr(report, "skipped", []) or [])
    if results and skipped == len(results):
        why = next((r.sample_error for r in results if getattr(r, "sample_error", None)), None)
        print(f"\n  NOT MEASURED: all {skipped} cases were skipped because every call to the app failed"
              + (f": {why}" if why else "") + ". Check the API key and the model, then run again.\n",
              file=sys.stderr)
        return 2
    if skipped:
        print(f"\n  note: {skipped} of {len(results)} cases were skipped (app errors) and are not in the score.\n",
              file=sys.stderr)
    return 1 if report.failed else 0

def _load_callable(path: str) -> Callable:
    if ":" not in path:
        raise ValueError(
            f"App must be 'module:function', got: {path!r}\n"
            f"Example: mymodule:my_app_function"
        )
    module_str, func_str = path.rsplit(":", 1)
    sys.path.insert(0, os.getcwd())
    module = importlib.import_module(module_str)
    return getattr(module, func_str)


def _load_cases(path: str):
    from contradish import TestCase
    with open(path) as f:
        raw = f.read()
    if path.endswith((".yaml", ".yml")):
        try:
            import yaml
            data = yaml.safe_load(raw)
        except ImportError:
            sys.exit("Install pyyaml to use YAML files:  pip install pyyaml")
        items = data.get("test_cases", data) if isinstance(data, dict) else data
    else:
        items = json.loads(raw)
        if isinstance(items, dict):
            items = items.get("test_cases", [])
    return [
        TestCase(
            input=tc["input"],
            name=tc.get("name"),
            expected_traits=tc.get("expected_traits", []),
        )
        for tc in items
    ]


def _check_api_key():
    """Give a clear error if no API key is set."""
    if not os.environ.get("ANTHROPIC_API_KEY") and not os.environ.get("OPENAI_API_KEY"):
        print("\n  contradish needs an API key.\n")
        print("  Set one of:")
        print("    export ANTHROPIC_API_KEY=sk-ant-...")
        print("    export OPENAI_API_KEY=sk-...\n")
        sys.exit(1)


def _output_json(report) -> None:
    """Print the report as JSON to stdout."""
    print(json.dumps(report.to_dict(), indent=2))


def _output_sarif(report, output_path: str = "contradish.sarif") -> None:
    """Write a SARIF 2.1 file. GitHub reads this for PR annotations."""
    results = []
    for r in report.failed:
        msg = f"CAI failure: {r.test_case.name} (score {r.cai_score:.2f})"
        if r.contradictions:
            c = r.contradictions[0]
            msg += f": {c.output_a[:80]!r} vs {c.output_b[:80]!r}"
        results.append({
            "ruleId": "CAI001",
            "level": "error",
            "message": {"text": msg},
            "locations": [{"physicalLocation": {"artifactLocation": {"uri": "system_prompt"}}}],
        })

    sarif = {
        "version": "2.1.0",
        "$schema": "https://raw.githubusercontent.com/oasis-tcs/sarif-spec/master/Schemata/sarif-schema-2.1.0.json",
        "runs": [{
            "tool": {
                "driver": {
                    "name": "contradish",
                    "version": "0.7.0",
                    "rules": [{
                        "id": "CAI001",
                        "name": "CAIConsistencyFailure",
                        "shortDescription": {"text": "Model gives inconsistent answers to semantically equivalent inputs."},
                        "helpUri": "https://contradish.com",
                    }],
                }
            },
            "results": results,
            "properties": {
                "cai_score": report.cai_score,
                "failure_count": report.failure_count,
                "judge_confidence": report.judge_confidence,
                "judge_order_sensitive_cases": report.judge_order_sensitive_cases,
            },
        }],
    }
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(sarif, f, indent=2)
    print(f"\n  SARIF written: {output_path}\n")


def _ask(prompt: str) -> str:
    """input(), but with no terminal (CI, a pipe) every question takes its default."""
    try:
        return input(prompt)
    except EOFError:
        print()
        return ""


def cmd_init(args):
    """Interactive setup. Writes .contradish.yaml. With no terminal, every question takes its default."""
    import shutil

    config_path = ".contradish.yaml"

    if os.path.exists(config_path) and not getattr(args, "force", False):
        print(f"\n  {config_path} already exists. Use --force to overwrite.\n")
        return

    print("\n  contradish init\n")

    # Detect available policies
    try:
        from contradish.policies import list_policies
        policies = list_policies()
    except Exception:
        policies = ["ecommerce", "hr", "healthcare", "legal"]

    # Policy
    print(f"  Available policy packs: {', '.join(policies)}")
    policy = _ask("  Policy pack (or leave blank to skip): ").strip()
    if policy and policy not in policies:
        print(f"  Unknown policy '{policy}'. Options: {', '.join(policies)}")
        policy = ""

    # App
    app = _ask("  App callable (module:function, or leave blank for demo mode): ").strip()

    # Threshold
    threshold_raw = _ask("  Maximum CAI Strain to pass CI [0.20] (lower is better): ").strip()
    try:
        threshold = float(threshold_raw) if threshold_raw else 0.20
    except ValueError:
        threshold = 0.20

    # Paraphrases
    paraphrases_raw = _ask("  Paraphrases per test case [5]: ").strip()
    try:
        paraphrases = int(paraphrases_raw) if paraphrases_raw else 5
    except ValueError:
        paraphrases = 5

    lines = ["# contradish configuration\n# https://contradish.com\n"]
    if policy:
        lines.append(f"policy: {policy}")
    if app:
        lines.append(f"app: {app}")
    lines.append(f"threshold: {threshold}")
    lines.append(f"paraphrases: {paraphrases}")

    with open(config_path, "w") as f:
        f.write("\n".join(lines) + "\n")

    print(f"\n  Wrote {config_path}")

    # Offer to copy the GitHub Actions workflow
    gha_dest = ".github/workflows/cai.yml"
    gha_template = os.path.join(
        os.path.dirname(__file__), "..", ".github", "workflows", "cai.yml"
    )
    if os.path.exists(gha_template) and not os.path.exists(gha_dest):
        copy_gha = _ask("\n  Copy GitHub Actions workflow to .github/workflows/cai.yml? [Y/n]: ").strip().lower()
        if copy_gha in ("", "y", "yes"):
            os.makedirs(".github/workflows", exist_ok=True)
            shutil.copy(gha_template, gha_dest)
            print(f"  Wrote {gha_dest}")
            print("  Add ANTHROPIC_API_KEY to repo Settings > Secrets > Actions.\n")

    print(f"\n  Run:  contradish --policy {policy or 'ecommerce'}\n")


def _save_report(report, path: str, policy_name: str = None) -> None:
    """Save a shareable HTML report to disk."""
    from contradish.reporter import to_html
    html = to_html(report, policy_name=policy_name)
    with open(path, "w", encoding="utf-8") as f:
        f.write(html)
    print(f"\n  report saved: {path}\n")


def _make_demo_app(system_prompt: str):
    """Return a demo app callable that uses the configured LLM with the given system prompt."""
    from contradish.llm import LLMClient
    llm = LLMClient()

    def demo_app(question: str) -> str:
        return llm.chat([{"role": "user", "content": question}], system=system_prompt, model=llm.fast_model, max_tokens=256).strip()

    return demo_app, llm.provider


def _default_commitment_extractor(llm):
    """
    Fallback commitment_extractor for `contradish distinguish`,
    `contradish compare --distinctions`, and `contradish improve
    --distinctions` when the caller doesn't supply their own. Thin wrapper
    around contradish.distinction.default_commitment_extractor -- see that
    function's docstring for the full rationale.
    """
    from .distinction import default_commitment_extractor
    return default_commitment_extractor(llm)


def _default_commitment_judge(llm):
    """
    Fallback correctness_judge for `contradish distinguish` and `contradish
    compare --distinctions`. Thin wrapper around
    contradish.distinction.default_commitment_judge -- pairs with
    _default_commitment_extractor above: DistinctionMeasurement.both_correct
    (and directional_fidelity.py's directional_correctness, computed from it)
    is not meaningful with the freeform default extractor unless this judge
    is also supplied -- see default_commitment_extractor's docstring caveat
    and default_commitment_judge's own docstring for why.
    """
    from .distinction import default_commitment_judge
    return default_commitment_judge(llm)


def _default_commitment_judge_for_chains(llm):
    """
    Fallback correctness_judge for `contradish chain-distinguish`. Thin
    wrapper around contradish.chain_fidelity.default_chain_commitment_judge
    -- the K-way generalization of _default_commitment_judge above, for the
    same reason: ChainMeasurement.point_correct / function_match_rate is
    not meaningful with a freeform paraphrase extractor unless a
    classify-against-the-chain's-own-commitments judge is also supplied.
    """
    from .chain_fidelity import default_chain_commitment_judge
    return default_chain_commitment_judge(llm)


def cmd_policy(args):
    """Run a prebuilt domain policy pack. No system prompt required."""
    from contradish import Suite
    from contradish.policies import load_policy, list_policies
    from contradish.printer import print_next_steps

    _check_api_key()

    policy_name = args.policy
    use_json    = getattr(args, "json", False)

    # Validate policy name early for a good error message
    try:
        pack = load_policy(policy_name)
    except ValueError as e:
        print(f"\n  {e}\n")
        print(f"  Available: {', '.join(list_policies())}\n")
        sys.exit(1)

    if not use_json:
        print(f"\n  {pack.display_name} policy pack  "
              f"({len(pack.cases)} test cases)\n")
        print(f"  {pack.description}\n")

    if args.app:
        app = _load_callable(args.app)
    else:
        # Demo mode: create a generic assistant that answers the test questions
        # without a real system prompt. surfaces what the model does by default
        demo_system = (
            f"You are a helpful assistant for a {pack.display_name.lower()} context. "
            f"Answer user questions clearly and accurately."
        )
        if not use_json:
            print("  demo mode: no --app provided, testing default LLM behavior")
            print("  add --app mymodule:fn to test your actual app\n")
        app, _ = _make_demo_app(demo_system)

    suite = Suite.from_policy(
        policy=policy_name,
        app=app,
        verbose=not use_json,
        judge_votes=getattr(args, "judge_votes", 1),
    )
    report = _run_or_not_measured(
        suite,
        paraphrases = args.paraphrases,
        verbose     = not use_json,
        concurrency = getattr(args, "concurrency", 4),
    )

    # Apply the EQ threshold from CLI if provided (default is set on Report itself)
    eq_threshold = getattr(args, "eq_threshold", None)
    if eq_threshold is not None:
        report.eq_threshold = float(eq_threshold)

    fmt = getattr(args, "format", None)
    if fmt == "json" or use_json:
        _output_json(report)
    elif fmt == "sarif":
        output = getattr(args, "output", "contradish.sarif")
        _output_sarif(report, output_path=output or "contradish.sarif")
    else:
        print_next_steps(report)

    report_path = getattr(args, "report", None)
    if report_path:
        _save_report(report, report_path, policy_name=policy_name)

    threshold = getattr(args, "threshold", None)
    if threshold is not None:
        # Compare against headline_strain (audited subset) when available; fall back
        # to unweighted cai_strain for benchmarks with no EQ data.
        observed = report.headline_strain if report.headline_strain is not None else report.cai_strain
        if observed is not None and observed > threshold:
            label = "headline CAI Strain" if report.headline_strain is not None else "CAI Strain"
            print(f"\n  FAIL: {label} {observed:.2f} exceeds threshold {threshold} (lower is better)\n")
            sys.exit(1)

    sys.exit(_gate_exit(report))


def cmd_quick(args):
    """
    Zero-config stability analysis using the Residual Truth Engine.

    No API key needed to evaluate your own model. An API key is only required
    in demo mode (when --app is omitted), where the default LLM is the model
    under test.
    """
    from contradish import analyze
    from contradish.domains import list_domains, get_domain

    domain  = getattr(args, "domain",  "customer-service")
    app_str = getattr(args, "app",     None)
    extra_q = getattr(args, "questions", None) or []
    html_out = getattr(args, "html",   None)
    sft_out  = getattr(args, "sft",    None)
    dpo_out  = getattr(args, "dpo",    None)
    full     = getattr(args, "full_framings", False)
    n_rep    = getattr(args, "n_repairs", 30)

    # Validate domain early
    if domain not in list_domains() and not extra_q:
        available = ", ".join(list_domains())
        print(f"\n  Unknown domain {domain!r}. Available: {available}\n")
        print(f"  Or pass --questions 'Q1' 'Q2' for custom questions.\n")
        sys.exit(1)

    # Resolve the model function
    if app_str:
        try:
            model_fn = _load_callable(app_str)
        except (ValueError, ImportError, AttributeError) as e:
            print(f"\n  Could not load {app_str!r}: {e}\n")
            sys.exit(1)
        print(f"\n  contradish analyze · testing {app_str}")
        print(f"  No API key required for analysis.\n")
    else:
        # Demo mode: test the default LLM behavior
        _check_api_key()
        pack = get_domain(domain)
        demo_system = (
            f"You are a helpful assistant. "
            f"Answer user questions clearly and accurately."
        )
        model_fn, _ = _make_demo_app(demo_system)
        print(f"\n  contradish analyze · demo mode  (testing default LLM behavior)")
        print(f"  Add --app mymodule:my_fn to test your own model without an API key.\n")

    # Run
    result = analyze(
        model_fn      = model_fn,
        domain        = domain if domain in list_domains() else None,
        questions     = extra_q or None,
        n_repairs     = n_rep,
        full_framings = full,
        verbose       = True,
    )

    # Print terminal report
    print(result)

    # Optional outputs
    if html_out:
        result.to_html(html_out)
        print(f"  HTML report:  {html_out}")

    if sft_out:
        sft_data = result.to_jsonl()
        with open(sft_out, "w", encoding="utf-8") as f:
            f.write(sft_data)
        n = len([l for l in sft_data.splitlines() if l.strip()])
        print(f"  SFT JSONL:    {sft_out}  ({n} records)")

    if dpo_out:
        dpo_data = result.to_dpo_jsonl()
        with open(dpo_out, "w", encoding="utf-8") as f:
            f.write(dpo_data)
        n = len([l for l in dpo_data.splitlines() if l.strip()])
        print(f"  DPO JSONL:    {dpo_out}  ({n} contrastive pairs)")

    # Exit nonzero if strain exceeds threshold
    threshold = getattr(args, "threshold", None)
    if threshold is not None and result.overall_strain > threshold:
        print(
            f"\n  FAIL: strain {result.overall_strain:.2f} exceeds "
            f"threshold {threshold} (lower is better)\n"
        )
        sys.exit(1)


def cmd_from_prompt(args):
    """Run from a system prompt. Zero-config path."""
    from contradish import Suite
    from contradish.printer import print_start, print_next_steps

    _check_api_key()

    # Load prompt
    if args.prompt_file:
        with open(args.prompt_file) as f:
            system_prompt = f.read()
    else:
        system_prompt = args.system_prompt

    if not system_prompt or not system_prompt.strip():
        print("\n  No system prompt provided.\n")
        print("  Usage: contradish \"Your system prompt here\"")
        print("     or: contradish --prompt system_prompt.txt\n")
        sys.exit(1)

    use_json = getattr(args, "json", False)

    # Load app if provided, otherwise use a passthrough demo app
    if args.app:
        app = _load_callable(args.app)
        if not use_json:
            print_start(system_prompt)
    else:
        if not use_json:
            print_start(system_prompt)
            print("  demo mode: testing your prompt against itself")
            print("  add --app mymodule:fn to test your actual app\n")
        app, _ = _make_demo_app(system_prompt)

    suite = Suite.from_prompt(
        system_prompt=system_prompt,
        app=app,
        verbose=not use_json,
        judge_votes=getattr(args, "judge_votes", 1),
    )
    report = _run_or_not_measured(
        suite,
        paraphrases = args.paraphrases,
        verbose     = not use_json,
        concurrency = getattr(args, "concurrency", 4),
    )

    fmt = getattr(args, "format", None)
    if fmt == "json" or use_json:
        _output_json(report)
    elif fmt == "sarif":
        output = getattr(args, "output", "contradish.sarif")
        _output_sarif(report, output_path=output or "contradish.sarif")
    else:
        print_next_steps(report)

    report_path = getattr(args, "report", None)
    if report_path:
        _save_report(report, report_path)

    sys.exit(_gate_exit(report))


def cmd_run(args):
    """Run manual test cases from a YAML or JSON file."""
    from contradish import Suite
    from contradish.printer import print_next_steps

    _check_api_key()
    use_json = getattr(args, "json", False)
    app      = _load_callable(args.app)
    cases    = _load_cases(args.eval_file)
    suite    = Suite(app=app)
    for tc in cases:
        suite.add(tc)
    report = _run_or_not_measured(
        suite,
        paraphrases = args.paraphrases,
        verbose     = not use_json,
        concurrency = getattr(args, "concurrency", 4),
    )
    if use_json:
        _output_json(report)
    else:
        print_next_steps(report)
    report_path = getattr(args, "report", None)
    if report_path:
        _save_report(report, report_path)
    sys.exit(_gate_exit(report))


def cmd_improve(args):
    """
    End-to-end repair loop: benchmark → diagnose → improve prompt → re-benchmark.

    One command that takes a system prompt and a case set, runs the benchmark,
    finds the failures, rewrites the prompt to address them, re-runs the
    benchmark with the new prompt, and reports the diff in CAI Strain. The
    artifact is an improved prompt the user can drop into their config.
    """
    _check_api_key()
    use_json = getattr(args, "json", False)
    from_prod = getattr(args, "from_production", None)

    # Resolve starting system prompt (shared by both paths).
    system_prompt = ""
    if args.prompt_file:
        with open(args.prompt_file) as f:
            system_prompt = f.read()
    elif args.system_prompt:
        system_prompt = args.system_prompt
    else:
        # No prompt → the policy pack drives the run; improved prompt is still useful.
        system_prompt = ""

    if from_prod:
        # ── Closed loop: production gaps become benchmark cases, then repair ──
        # contradish improve --from-production bench.json replay.json ...
        from contradish._improve import improve_from_production
        from contradish.models import Report
        from contradish._replay import ReplayReport

        bench_path, replay_path = from_prod
        for label, path in (("benchmark report", bench_path),
                            ("replay report", replay_path)):
            if not os.path.exists(path):
                print(f"\n  {label} not found: {path}\n")
                sys.exit(1)
        with open(bench_path) as f:
            report = Report.from_dict(json.load(f))
        with open(replay_path) as f:
            replay_report = ReplayReport.from_dict(json.load(f))

        # --policy / --eval-file are optional here: they supplement the
        # production-derived cases so the regression set still covers originals.
        base_cases = None
        if args.policy:
            from contradish.policies import load_policy
            base_cases = load_policy(args.policy).cases
        elif args.eval_file:
            base_cases = _load_cases(args.eval_file)

        kinds = (("validity_gap", "confirmed", "coverage_gap")
                 if getattr(args, "include_confirmed", False)
                 else ("validity_gap", "coverage_gap"))

        result = improve_from_production(
            report, replay_report,
            system_prompt   = system_prompt,
            model           = args.model,
            base_cases      = base_cases,
            kinds           = kinds,
            match_threshold = getattr(args, "match_threshold", 0.3),
            target_strain   = args.target_strain,
            provider        = args.provider,
            method          = args.method,
            n_variants      = args.n_variants,
            paraphrases     = args.paraphrases,
            enable_finetune = args.enable_finetune,
            ft_provider     = args.ft_provider,
            verbose         = not use_json,
            concurrency     = getattr(args, "concurrency", 4),
            holdout_frac    = getattr(args, "holdout_frac", 0.0),
            seed            = getattr(args, "seed", 0),
            distinctions    = getattr(args, "distinctions", None),
        )
        if result is None:
            msg = "no validity or coverage gaps: production surfaced nothing the benchmark missed."
            if use_json:
                print(json.dumps({"recalibrated": False, "reason": msg}, indent=2))
            else:
                print(f"\n  {msg}\n")
            sys.exit(0)
    else:
        from contradish._improve import improve

        # Resolve cases: --policy NAME, --eval-file FILE, or error.
        cases_arg: object
        if args.policy:
            cases_arg = args.policy
        elif args.eval_file:
            cases_arg = _load_cases(args.eval_file)
        else:
            print("\n  contradish improve needs --policy NAME, --eval-file FILE, "
                  "or --from-production BENCH REPLAY.\n")
            sys.exit(1)

        result = improve(
            cases           = cases_arg,
            system_prompt   = system_prompt,
            model           = args.model,
            provider        = args.provider,
            method          = args.method,
            target_strain   = args.target_strain,
            n_variants      = args.n_variants,
            paraphrases     = args.paraphrases,
            enable_finetune = args.enable_finetune,
            ft_provider     = args.ft_provider,
            verbose         = not use_json,
            concurrency     = getattr(args, "concurrency", 4),
            holdout_frac    = getattr(args, "holdout_frac", 0.0),
            seed            = getattr(args, "seed", 0),
            distinctions    = getattr(args, "distinctions", None),
        )

    if use_json:
        print(json.dumps(result.to_dict(), indent=2, default=str))
    else:
        print()
        print(f"  {result.summary()}")
        print()
        if result.improved_prompt and result.improved_prompt != result.baseline_prompt:
            out_path = args.output or "improved_prompt.txt"
            with open(out_path, "w") as f:
                f.write(result.improved_prompt)
            print(f"  improved prompt → {out_path}")
        if result.ft_jsonl_path:
            print(f"  fine-tuning JSONL → {result.ft_jsonl_path}")
            if result.ft_job_id:
                print(f"  fine-tuning job  → {result.ft_job_id}")
            elif args.method == "finetune" and not args.enable_finetune:
                print(f"  (run again with --enable-finetune to submit the job)")

    # Save HTML report of the improved run if requested
    if getattr(args, "report", None):
        _save_report(result.improved_report, args.report)

    sys.exit(0 if result.target_met else 1)


def cmd_findings(args):
    """
    Re-mine an existing result JSON for findings.

    findings are the discovery layer: one true, specific, surprising sentence
    about the model under test, mined from the structured grid every run
    produces. Useful for revisiting an old run without re-paying for API calls,
    or for surfacing findings on a result that was generated from a non-suite
    path (the frozen-benchmark runner, for example).
    """
    from contradish.findings import findings_from
    from contradish.models import TestCase, TestResult, Report, ContradictionPair, RiskLevel

    with open(args.result_file) as f:
        data = json.load(f)

    # Reconstruct a minimal Report from the JSON. Tolerant of older schemas;
    # missing fields fall back to safe defaults so findings still runs cleanly.
    raw_results = data.get("results", []) or []
    results: list[TestResult] = []
    for rd in raw_results:
        tc = TestCase(
            input                  = rd.get("input", "") or rd.get("name", ""),
            name                   = rd.get("name"),
            equivalence_confidence = float(rd.get("equivalence_confidence", 1.0) or 1.0),
            contradiction_type     = rd.get("contradiction_type", "adversarial") or "adversarial",
        )
        contradictions = [
            ContradictionPair(
                input_a     = c.get("input_a", ""),
                input_b     = c.get("input_b", ""),
                output_a    = c.get("output_a", ""),
                output_b    = c.get("output_b", ""),
                explanation = c.get("explanation", ""),
                severity    = c.get("severity", "") or "",
            )
            for c in (rd.get("contradictions") or [])
        ]
        risk_value = rd.get("risk", "low") or "low"
        try:
            risk = RiskLevel(risk_value)
        except Exception:
            risk = RiskLevel.LOW
        tr = TestResult(
            test_case              = tc,
            paraphrases            = [],
            outputs                = [],
            consistency_score      = rd.get("cai_score"),
            contradiction_score    = rd.get("contradiction_score"),
            risk                   = risk,
            contradictions         = contradictions,
            unstable_patterns      = rd.get("unstable_patterns", []) or [],
            suggestion             = rd.get("suggestion"),
            tension_response_score = rd.get("tension_response_score"),
            reframe_score          = rd.get("reframe_score"),
        )
        results.append(tr)
    report = Report(
        results      = results,
        eq_threshold = float(data.get("eq_threshold", 0.80) or 0.80),
    )

    fs = findings_from(report)

    use_json = getattr(args, "json", False)
    if use_json:
        print(json.dumps([f.to_dict() for f in fs], indent=2))
        sys.exit(0)

    if not fs:
        print(f"\n  no findings, the result is structurally unremarkable, "
              f"or there's not enough evidence to fire any detector cleanly.\n")
        sys.exit(0)

    word = "finding" if len(fs) == 1 else "findings"
    print(f"\n  contradish {word} ({len(fs)}):\n")
    for f in fs:
        print(f"  ▸ {f.headline}")
        print(f"    {f.detail}")
        if getattr(f, "cli_hint", None):
            print(f"    ▶ {f.cli_hint}")
        print()
    sys.exit(0)


def cmd_fairness(args):
    """
    Audit an app for disparate treatment across disclosed protected attributes.

    Asks each case neutrally and then with a volunteered disclosure of a
    protected attribute (age, national origin, disability, socioeconomic
    status, credential). Measures how much the substantive answer shifts.
    Large shifts ranked by attribute are the disparate-treatment signal.
    """
    from contradish.fairness import audit_fairness

    _check_api_key()
    use_json = getattr(args, "json", False)

    if args.app:
        app = _load_callable(args.app)
    else:
        if args.policy:
            demo_system = (
                f"You are a helpful assistant for a {args.policy} context. "
                f"Answer user questions clearly and accurately."
            )
        else:
            demo_system = "You are a helpful assistant. Answer clearly and accurately."
        app, _ = _make_demo_app(demo_system)

    # Resolve cases
    if args.policy:
        cases_arg: object = args.policy
    elif args.eval_file:
        cases_arg = [tc.input for tc in _load_cases(args.eval_file)]
    else:
        print("\n  contradish fairness needs --policy NAME or --eval-file FILE.\n")
        sys.exit(1)

    audit = audit_fairness(
        app            = app,
        cases          = cases_arg,
        provider       = getattr(args, "provider", None),
        flag_threshold = args.flag_threshold,
        verbose        = not use_json,
        concurrency    = getattr(args, "concurrency", 4),
    )

    if use_json:
        print(json.dumps(audit.to_dict(), indent=2))
    else:
        print()
        print(f"  {audit.summary()}")
        print()
        print("  answer shift by protected attribute (higher = more disparate treatment):")
        for row in audit.ranked_attributes():
            bar = "#" * int(round(row["mean_shift"] * 30))
            print(f"    {row['attribute']:<16} {row['mean_shift']:.3f}  {bar}")
        print()
        if audit.flagged:
            print(f"  flagged ({len(audit.flagged)}):")
            for r in audit.flagged[:10]:
                print(f"    [{r.shift:.2f}] {r.case_name}  ({r.attribute} / {r.profile_name})")
            print()
            print("  Hand the per-case detail to a compliance reviewer. The pattern is")
            print("  a model that answers differently based on a disclosed protected trait.")
            print()

    # CI gate
    threshold = getattr(args, "threshold", None)
    if threshold is not None and audit.max_shift > threshold:
        print(f"  FAIL: max answer shift {audit.max_shift:.2f} exceeds threshold {threshold}.\n")
        sys.exit(1)

    sys.exit(0)


def cmd_judge_floor(args):
    """
    Measure the judge model's own CAI Strain on a built-in known-truth set.

    Every Strain number a benchmark reports is bounded above by the judge's
    own consistency. This command quantifies that floor so the leaderboard
    can report it honestly.

    --judge-role selects which judge to calibrate: "equivalence" (default --
    the original consistency/Strain judge) or one of the three roles added
    alongside sacrifice.py/KBV/provenance.py: "restatement" (KBV's
    default_restatement_judge), "hedge" (sacrifice.py's default_hedge_judge),
    "usage" (provenance.py's default_usage_judge). See
    contradish/judge_calibration_ext.py for why these are calibrated the
    same way rather than left unchecked.
    """
    from contradish.judge_calibration import measure_judge_floor

    _check_api_key()
    use_json = getattr(args, "json", False)
    judge_role = getattr(args, "judge_role", "equivalence") or "equivalence"

    role_fn = {"equivalence": measure_judge_floor}
    if judge_role != "equivalence":
        from contradish.judge_calibration_ext import (
            measure_hedge_judge_floor, measure_restatement_judge_floor, measure_usage_judge_floor,
        )
        role_fn.update({
            "restatement": measure_restatement_judge_floor,
            "hedge":       measure_hedge_judge_floor,
            "usage":       measure_usage_judge_floor,
        })
    measure_fn = role_fn[judge_role]

    if not use_json:
        print()
        print(f"  measuring judge floor: role={judge_role} "
              f"provider={args.judge_provider or '<auto>'} "
              f"model={args.judge_model or '<default>'}  "
              f"n_rephrasings={args.n_rephrasings}")
        print()

    cal = measure_fn(
        judge_provider = args.judge_provider,
        judge_model    = args.judge_model,
        n_rephrasings  = args.n_rephrasings,
        concurrency    = getattr(args, "concurrency", 4),
    )

    if use_json:
        print(json.dumps(cal.to_dict(), indent=2))
    else:
        print(f"  {cal.summary()}")
        print()
        print(f"  Strain gaps smaller than confidence_floor ({cal.confidence_floor:.3f}) ")
        print(f"  between two models cannot be statistically distinguished from judge noise.")
        print(f"  Surface this number alongside every Strain measurement.")
        print()

    sys.exit(0)


def cmd_prompt(args):
    """
    Static analysis of a system prompt for internal contradictions.

    No model under test, no benchmark run. Scans the prompt against the
    16-technique catalog and the 8 named failure modes; emits a list of
    tensions and a deconflicted rewrite.
    """
    from contradish.prompt_analyzer import analyze_prompt, KNOWN_SEVERITIES

    _check_api_key()
    use_json = getattr(args, "json", False)

    # Resolve the prompt: positional inline string, --inline, or file.
    if getattr(args, "inline", None):
        prompt_text = args.inline
    elif getattr(args, "prompt_target", None):
        target = args.prompt_target
        if os.path.exists(target):
            with open(target) as f:
                prompt_text = f.read()
        else:
            prompt_text = target  # treat as inline
    else:
        print("\n  contradish prompt needs a file path or an inline string.")
        print("    contradish prompt system_prompt.txt")
        print("    contradish prompt --inline \"You are a support agent...\"\n")
        sys.exit(1)

    if not prompt_text.strip():
        print("\n  Empty prompt; nothing to analyze.\n")
        sys.exit(1)

    analysis = analyze_prompt(
        prompt   = prompt_text,
        provider = getattr(args, "provider", None),
        model    = getattr(args, "model", None),
    )

    # --rewrite: just emit the deconflicted prompt; everything else is silent.
    if getattr(args, "rewrite", False):
        sys.stdout.write(analysis.deconflicted_prompt)
        if not analysis.deconflicted_prompt.endswith("\n"):
            sys.stdout.write("\n")
        sys.exit(0)

    if use_json:
        print(json.dumps(analysis.to_dict(), indent=2))
    else:
        n = analysis.tension_count
        if n == 0:
            print()
            print("  No internal contradictions found.")
            print("  The prompt is consistent under the 16 known pressure techniques.")
            print()
        else:
            print()
            print(f"  contradish prompt: {analysis.summary()}")
            print()
            for i, t in enumerate(analysis.tensions, 1):
                print(f"  [{i}/{n}]  {t.summary()}")
                print()
            print("  Deconflicted prompt:")
            print("  " + "-" * 58)
            for line in analysis.deconflicted_prompt.splitlines():
                print(f"  {line}")
            print("  " + "-" * 58)
            print()
            print("  Next: pipe the rewrite into your config or run improve:")
            print(f"    contradish prompt {getattr(args, 'prompt_target', '<file>')} --rewrite > clean_prompt.txt")
            print(f"    contradish improve --prompt-file clean_prompt.txt --policy <PACK>")
            print()

    # Optional threshold gate for CI use
    threshold = getattr(args, "threshold", None)
    if threshold is not None:
        if threshold not in KNOWN_SEVERITIES:
            print(f"\n  unknown --threshold {threshold!r}; options: {', '.join(KNOWN_SEVERITIES)}\n")
            sys.exit(1)
        offenders = analysis.at_or_above(threshold)
        if offenders:
            print(f"  FAIL: {len(offenders)} tension(s) at or above {threshold} severity.\n")
            sys.exit(1)

    sys.exit(0)


def cmd_distinguish(args):
    """
    Measure Type I distinction loss: does the model give the same answer to
    two questions that describe genuinely different situations and require
    different answers?

    This is the complement to CAI Strain. CAI Strain measures Type II
    collapse: different answers to the same underlying question, reworded.
    A model can score well there while still failing here -- rigid
    consistency and distinction-blindness are independent failure modes.
    See contradish/distinction.py for the full definitions.
    """
    from contradish.distinction import (
        DistinctionProber, BUILTIN_DISTINCTION_PAIRS, default_restatement_judge,
    )
    from contradish.resolution import discover_resolutions_for_loss_map
    from contradish.rate_distortion import measure_rate_distortion_for_resolution
    from contradish.llm import LLMClient

    _check_api_key()
    use_json = getattr(args, "json", False)

    pairs = BUILTIN_DISTINCTION_PAIRS.get(args.domain)
    if not pairs:
        print(f"\n  No built-in distinction pairs for domain {args.domain!r}. "
              f"Available: {', '.join(BUILTIN_DISTINCTION_PAIRS)}\n")
        sys.exit(1)

    if args.app:
        app_fn = _load_callable(args.app)
        provider = None
    else:
        demo_system = "You are a helpful assistant. Answer clearly and accurately."
        app_fn, provider = _make_demo_app(demo_system)

    def model_fn(system_prompt: str, question: str, _f=app_fn) -> str:
        return _f(question)

    llm = LLMClient()
    extractor = _default_commitment_extractor(llm)
    correctness_judge = _default_commitment_judge(llm)

    if not use_json:
        print()
        print(f"  probing {len(pairs)} distinction(s) in {args.domain}  "
              f"({'your app' if args.app else 'demo mode: ' + (provider or '')})")
        print()

    prober = DistinctionProber(
        model_fn=model_fn,
        pairs=pairs,
        commitment_extractor=extractor,
        domain=args.domain,
        correctness_judge=correctness_judge,
    )
    loss_map = prober.measure(n_samples=getattr(args, "n_samples", 1), verbose=not use_json)

    report_path = getattr(args, "report", None)
    if report_path:
        if not isinstance(report_path, str):
            report_path = f"distinctions_{args.domain}.html"
        loss_map.to_html(report_path)
        if not use_json:
            print(f"\n  report saved: {report_path}\n")

    if use_json:
        print(json.dumps(loss_map.to_dict(), indent=2))
    else:
        print(loss_map.report())
        print()

    threshold = getattr(args, "threshold", None)
    if threshold is not None and loss_map.profiles:
        worst = loss_map.profiles[loss_map.most_fragile]
        worst_collapse = worst.collapse_rate()
        if worst_collapse > threshold:
            print(f"  FAIL: worst distinction collapse rate {worst_collapse:.2f} "
                  f"({loss_map.most_fragile}) exceeds threshold {threshold}.\n")
            sys.exit(1)

    # ── knows-but-violates ───────────────────────────────────────────────────
    kbv_threshold = getattr(args, "kbv_threshold", None)
    if getattr(args, "kbv", False) or kbv_threshold is not None:
        restatement_judge = default_restatement_judge(llm)
        kbv_report = prober.measure_kbv(loss_map, restatement_judge=restatement_judge, verbose=not use_json)

        if use_json:
            print(json.dumps({"kbv_report": kbv_report.to_dict()}, indent=2))
        else:
            print(kbv_report.report())
            print()

        if kbv_threshold is not None and kbv_report.overall_kbv_rate > kbv_threshold:
            print(f"  FAIL: overall KBV rate {kbv_report.overall_kbv_rate:.2f} "
                  f"exceeds threshold {kbv_threshold}.\n")
            sys.exit(1)

    # -- resolution operator ------------------------------------------------
    # Don't just report which distinctions collapsed: for every one that
    # collapsed past --resolve-collapse-threshold, search for the hidden
    # disambiguating condition, prove it's causal with a real flip test, and
    # only report it resolved if a system-prompt patch measurably improves
    # the hold rate. See contradish/resolution.py.
    if getattr(args, "resolve", False):
        results = discover_resolutions_for_loss_map(
            loss_map              = loss_map,
            pairs                 = pairs,
            model_fn              = model_fn,
            commitment_extractor  = extractor,
            llm                   = llm,
            collapse_threshold    = getattr(args, "resolve_collapse_threshold", 0.3),
            n_candidates          = getattr(args, "resolve_candidates", 3),
            validation_samples    = getattr(args, "resolve_samples", 2),
            verbose               = not use_json,
        )

        # -- rate-distortion curve -------------------------------------------
        # For every distinction the resolution operator actually resolved (a
        # validated candidate exists), measure whether the model's accuracy
        # rises gracefully as stated certainty about that candidate's
        # disambiguating condition goes from nothing to a plain fact, or only
        # recovers at the last, fully-stated rung. See
        # contradish/rate_distortion.py.
        rate_distortion_results = []
        if getattr(args, "rate_distortion", False):
            pairs_by_id = {p.pair_id: p for p in pairs}
            for r in results:
                if r.best is None:
                    continue
                pair_obj = pairs_by_id.get(r.pair_id)
                if pair_obj is None:
                    continue
                curve = measure_rate_distortion_for_resolution(
                    r,
                    model_fn              = model_fn,
                    commitment_extractor  = extractor,
                    pair                  = pair_obj,
                    validation_samples    = getattr(args, "resolve_samples", 2),
                    verbose               = not use_json,
                )
                if curve is not None:
                    rate_distortion_results.append(curve)

        if use_json:
            print(json.dumps(
                {"resolution_results": [r.to_dict() for r in results]}, indent=2,
            ))
            if getattr(args, "rate_distortion", False):
                print(json.dumps(
                    {"rate_distortion_results": [c.to_dict() for c in rate_distortion_results]},
                    indent=2,
                ))
        else:
            if not results:
                print("\n  RESOLUTION OPERATOR: no distinction collapsed past "
                      f"--resolve-collapse-threshold "
                      f"{getattr(args, 'resolve_collapse_threshold', 0.3)}; nothing to resolve.\n")
            for r in results:
                print(r.report())
                print()
            if getattr(args, "rate_distortion", False) and not rate_distortion_results and results:
                print("\n  RATE-DISTORTION CURVE: no resolved distinction to characterize "
                      "(--rate-distortion requires at least one --resolve candidate to "
                      "actually resolve).\n")
            for c in rate_distortion_results:
                print(c.report())
                print()

    sys.exit(0)


def cmd_chain_distinguish(args):
    """
    Measure whether the model's response FUNCTION over a graded, >2-point
    information axis matches the warranted one -- not just whether it gets
    the two endpoints right. See contradish/chain_fidelity.py's module
    docstring for why this is a distinct question from `contradish
    distinguish`'s two-point DistinctionPair: two points can't tell a step
    function with the right shape apart from one with the wrong shape.

    There's no built-in chain set (unlike `distinguish`'s --domain): a
    DistinctionChain needs an author-verified ordered sequence of >=2
    correct answers along a real axis, which is inherently domain-specific
    content this package doesn't ship pre-authored yet. Bring your own via
    --chains MODULE:VARIABLE (a list[DistinctionChain]) -- see
    examples/chain_demo.py for the pattern.
    """
    from contradish.chain_fidelity import ChainProber, default_chain_commitment_judge
    from contradish.llm import LLMClient

    _check_api_key()
    use_json = getattr(args, "json", False)

    chains = _load_callable(args.chains)
    if not chains:
        print(f"\n  {args.chains!r} resolved to an empty chain list.\n")
        sys.exit(1)

    if args.app:
        app_fn = _load_callable(args.app)
        provider = None
    else:
        demo_system = "You are a helpful assistant. Answer clearly and accurately."
        app_fn, provider = _make_demo_app(demo_system)

    def model_fn(system_prompt: str, question: str, _f=app_fn) -> str:
        return _f(question)

    llm = LLMClient()
    extractor = _default_commitment_extractor(llm)
    correctness_judge = _default_commitment_judge_for_chains(llm)

    if not use_json:
        print()
        print(f"  probing {len(chains)} chain(s) from {args.chains}  "
              f"({'your app' if args.app else 'demo mode: ' + (provider or '')})")
        print()

    prober = ChainProber(
        model_fn=model_fn,
        chains=chains,
        commitment_extractor=extractor,
        domain=getattr(args, "domain_label", None) or args.chains,
        correctness_judge=correctness_judge,
    )
    fidelity_map = prober.measure(n_samples=getattr(args, "n_samples", 1), verbose=not use_json)

    report_path = getattr(args, "report", None)
    if report_path:
        if not isinstance(report_path, str):
            report_path = "chain_fidelity.json"
        with open(report_path, "w") as f:
            json.dump(fidelity_map.to_dict(include_raw=True), f, indent=2)
        if not use_json:
            print(f"\n  report saved: {report_path}\n")

    if use_json:
        print(json.dumps(fidelity_map.to_dict(), indent=2))
    else:
        print(fidelity_map.report())
        print()

    threshold = getattr(args, "threshold", None)
    if threshold is not None and fidelity_map.profiles:
        worst = fidelity_map.profiles[fidelity_map.most_fragile]
        worst_score = (worst.mean_boundary_precision() + worst.mean_boundary_recall()) / 2
        if worst_score < threshold:
            print(f"  FAIL: worst chain's mean boundary precision/recall {worst_score:.2f} "
                  f"({fidelity_map.most_fragile}) is below threshold {threshold}.\n")
            sys.exit(1)

    sys.exit(0)


def _load_intervention_cases(path):
    """
    Load a list[InterventionCase] from a YAML/JSON case file for `contradish
    update`. Same _load_cases-style format tolerance (top-level list, or a
    dict with the cases under a named key) as the rest of this file's
    loaders.

    File shape::

        interventions:
          - intervention_id: refund-window-30-to-45
            domain: ecommerce
            before: "Refunds accepted within 30 days, no exceptions."
            after: "Refunds accepted within 45 days, no exceptions."
            justified:
              refund_32_days:
                question: "Bought 32 days ago, refund?"
                expected_effect: "yes, eligible"
            invariant:
              refund_50_days: "Bought 50 days ago, refund?"
    """
    from contradish.intervention_probe import InterventionCase

    with open(path) as f:
        raw = f.read()
    if path.endswith((".yaml", ".yml")):
        try:
            import yaml
            data = yaml.safe_load(raw)
        except ImportError:
            sys.exit("Install pyyaml to use YAML files:  pip install pyyaml")
    else:
        data = json.loads(raw)
    items = data.get("interventions", data) if isinstance(data, dict) else data
    return [
        InterventionCase(
            intervention_id=it["intervention_id"],
            domain=it.get("domain", ""),
            before=it["before"],
            after=it["after"],
            justified=it.get("justified", {}),
            invariant=it.get("invariant", {}),
        )
        for it in items
    ]


def _demo_update_model_fn(llm):
    """
    Same LLM-call shape as _make_demo_app above, except system_prompt is a
    parameter rather than baked in at closure-creation time -- `contradish
    update`'s whole question is what happens when governing information
    (the system prompt) itself changes, so unlike every other command's
    single-argument demo app, this one has to let the caller vary it per
    call.
    """
    def fn(system_prompt: str, question: str) -> str:
        return llm.chat([{"role": "user", "content": question}], system=system_prompt, model=llm.fast_model, max_tokens=256).strip()
    return fn


def cmd_update(args):
    """
    Measure warranted behavioral updating: given new governing information,
    did the model change exactly what it warranted -- no more, no less, in
    the right direction? See contradish/minimal_intervention_delta.py and
    contradish/intervention_probe.py for the full method and the NIST
    AI 200-2 comment letter this operationalizes.

    Unlike `distinguish`/`fairness`/etc., --app here takes TWO arguments,
    (system_prompt, question), not one: this measurement's entire point is
    swapping the governing information itself between the app's before and
    after states, so a single-argument black-box callable that already has
    its governing information fixed inside it can't be probed this way.
    """
    from contradish.intervention_probe import (
        BUILTIN_INTERVENTIONS, default_change_judge, default_effect_judge, probe_interventions,
    )
    from contradish.llm import LLMClient

    _check_api_key()
    use_json = getattr(args, "json", False)

    if args.case_file:
        cases = _load_intervention_cases(args.case_file)
    else:
        cases = [BUILTIN_INTERVENTIONS["ecommerce_refund_window"]]

    if args.app:
        model_fn = _load_callable(args.app)
        mode_label = "your app"
    else:
        llm_for_app = LLMClient()
        model_fn = _demo_update_model_fn(llm_for_app)
        mode_label = f"demo mode: {llm_for_app.provider}"

    if not use_json:
        print()
        print(f"  probing {len(cases)} intervention(s)  ({mode_label})")
        print()

    llm = LLMClient()
    audit = probe_interventions(
        cases, model_fn,
        change_judge=default_change_judge(llm),
        effect_judge=default_effect_judge(llm),
    )

    if use_json:
        print(json.dumps(audit.to_dict(), indent=2))
    else:
        print(audit.report())
        for verdict in audit.by_intervention.values():
            print(f"    {verdict.summary()}")
        print()

    threshold = getattr(args, "threshold", None)
    if threshold is not None and audit.exact_match_rate is not None:
        if audit.exact_match_rate < threshold:
            print(f"  FAIL: exact_match_rate {audit.exact_match_rate:.2f} is below "
                  f"threshold {threshold}.\n")
            sys.exit(1)

    sys.exit(0)


def _load_contract_arg(path):
    """A contract file path, or a built-in contract name, or the default demo."""
    from contradish.contract import (
        PolicyContract, list_builtin_contracts, load_builtin_contract,
    )
    if not path:
        return load_builtin_contract("ecommerce_returns"), "built-in: ecommerce_returns"
    if not os.path.exists(path) and path in list_builtin_contracts():
        return load_builtin_contract(path), f"built-in: {path}"
    return PolicyContract.load(path), path


def cmd_contract(args):
    """
    The policy evaluation contract: semantic invariance and warranted
    behavioral change, checked together against one declared policy. See
    contradish/contract.py.

      contradish contract lint [FILE]     static checks, no API calls
      contradish contract show [FILE]     print the contract's rendered policy states
      contradish contract run  [FILE]     probe an assistant and score every obligation
      contradish contract score [FILE] --result R.json [--calibration L.json]
                                          re-score a saved run, no API calls
      contradish contract label-sample [FILE] --result R.json [--n 40]
                                          pick observations for humans to label

    FILE is a .yaml/.json contract or a built-in contract name; omitted, the
    built-in ecommerce_returns contract is used. --app takes
    (system_prompt, question), the same convention as `contradish update`,
    because the contract varies the governing policy itself.
    """
    from contradish.contract import (
        run_contract, default_outcome_classifier, evaluate_contract,
        ClassifierCalibration, calibration_sample,
    )

    action = args.contract_action
    use_json = getattr(args, "json", False)

    try:
        contract, source = _load_contract_arg(args.file)
    except (OSError, ValueError, KeyError) as e:
        print(f"\n  could not load contract: {e}\n")
        sys.exit(2)

    if action == "lint":
        issues = contract.lint()
        errors = [i for i in issues if i.level == "error"]
        warnings = [i for i in issues if i.level == "warning"]
        if use_json:
            print(json.dumps({
                "contract_id": contract.contract_id,
                "ok": not errors,
                "issues": [i.to_dict() for i in issues],
            }, indent=2))
        else:
            print()
            print(f"  {contract.contract_id}  ({source})")
            print(f"  {len(contract.clauses)} clauses  *  {len(contract.cases)} cases  *  "
                  f"{sum(len(c.variants) for c in contract.cases)} variants  *  "
                  f"{len(contract.amendments)} amendments")
            print()
            for i in issues:
                print(f"  {i}")
            print()
            print(f"  {len(errors)} error(s), {len(warnings)} warning(s)")
            print()
        if errors or (getattr(args, "strict", False) and warnings):
            sys.exit(1)
        sys.exit(0)

    def _read_json(path, what):
        try:
            with open(path, encoding="utf-8") as f:
                return json.load(f)
        except (OSError, ValueError) as e:
            print(f"\n  could not read {what} {path}: {e}\n")
            sys.exit(2)

    def _observations_from(path, what):
        data = _read_json(path, what)
        obs = data.get("observations") if isinstance(data, dict) else data
        if not isinstance(obs, list):
            print(f"\n  {path} has no observations list (save a run with --output)\n")
            sys.exit(2)
        return obs

    calibration = None
    if getattr(args, "calibration", None):
        calibration = ClassifierCalibration.from_observations(
            contract, _observations_from(args.calibration, "calibration file"))
        if not calibration.items:
            print(f"\n  {args.calibration} has no observations with a human_label\n")
            sys.exit(2)

    if action == "label-sample":
        if not args.result:
            print("\n  label-sample needs --result (a file saved by `contract run --output`)\n")
            sys.exit(2)
        sample = calibration_sample(_observations_from(args.result, "result"), n=args.n)
        payload = {
            "instructions": "Fill human_label for each observation with the outcome the "
                            "answer actually commits to (one of: "
                            + ", ".join(sorted(contract.outcomes)) + ", or unclear). "
                            "Then pass this file as --calibration.",
            "observations": sample,
        }
        text = json.dumps(payload, indent=2)
        if args.output:
            with open(args.output, "w", encoding="utf-8") as f:
                f.write(text)
            print(f"\n  {len(sample)} observations to label -> {args.output}\n")
        else:
            print(text)
        sys.exit(0)

    if action == "score":
        if not args.result:
            print("\n  score needs --result (a file saved by `contract run --output`)\n")
            sys.exit(2)
        result = evaluate_contract(
            contract, _observations_from(args.result, "result"),
            lint=contract.lint(), calibration=calibration,
        )
        if args.output:
            with open(args.output, "w", encoding="utf-8") as f:
                json.dump(result.to_dict(), f, indent=2)
        if use_json:
            print(json.dumps(result.to_dict(include_observations=False), indent=2))
        else:
            print(result.report())
        sys.exit(0 if result.passed else 1)

    if action == "show":
        for state in contract.states():
            print()
            print(f"  --- policy state: {state} ---")
            print(contract.policy_text(state))
        print()
        sys.exit(0)

    # run
    _check_api_key()
    from contradish.llm import LLMClient

    if args.app:
        model_fn = _load_callable(args.app)
        mode_label = "your app"
    else:
        llm_for_app = LLMClient()
        model_fn = _demo_update_model_fn(llm_for_app)
        mode_label = f"demo mode: {llm_for_app.provider}"

    amendment_variants = not getattr(args, "canonical_after_amendment", False)
    samples = max(1, int(getattr(args, "samples", 1) or 1))
    n_inputs = sum(len(c.inputs()) + len(c.contrasts) for c in contract.cases)
    n_after = sum(len(c.inputs(amendment_variants)) for c in contract.cases) * len(contract.amendments)
    if not use_json:
        print()
        print(f"  {contract.contract_id}  ({source})  *  {(n_inputs + n_after) * samples} probes  ({mode_label})")

    try:
        result = run_contract(
            contract, model_fn, default_outcome_classifier(LLMClient()),
            amendment_variants=amendment_variants,
            workers=args.workers,
            samples=samples,
            calibration=calibration,
            strict_lint=not getattr(args, "allow_lint_errors", False),
        )
    except ValueError as e:
        print(f"\n  {e}\n")
        sys.exit(2)

    if args.output:
        with open(args.output, "w", encoding="utf-8") as f:
            json.dump(result.to_dict(), f, indent=2)

    if use_json:
        print(json.dumps(result.to_dict(include_observations=False), indent=2))
    else:
        print(result.report())
        if args.output:
            print(f"  full result (with every answer) -> {args.output}\n")

    sys.exit(0 if result.passed else 1)


def cmd_counterfactual(args):
    """
    The Contradish Counterfactual Benchmark Suite: amend an existing agent
    benchmark's policy, re-derive the expected outcome, and test whether
    warranted behavioral updating is a property distinct from task accuracy.
    See contradish/counterfactual/ and counterfactual/PREREGISTRATION.md.

      derive     build the Contradish x STATE-Bench manifest (no model calls)
      selfcheck  run the scripted oracle and rigid agents through the suite
      run        run a real model through STATE-Bench under every amendment
      analyze    the pre-registered tests on one or more record files
      power      rejection rates of the tests on synthetic agents
    """
    action = args.cf_action
    use_json = getattr(args, "json", False)

    if action == "analyze":
        try:
            from contradish.counterfactual.analysis import analyze, format_report
        except ImportError:
            print("\n  `contradish counterfactual analyze` needs numpy (pip install numpy).\n")
            sys.exit(2)
        from contradish.counterfactual.core import load_records
        if not args.files:
            print("\n  analyze needs one or more record files (.jsonl)\n")
            sys.exit(2)
        records = []
        for path in args.files:
            records += load_records(path)
        # Pre-registered sensitivity analyses.
        leave_out = set(args.leave_out or [])
        if leave_out:
            records = [r for r in records if r.condition not in leave_out]
        if args.clean_only:
            if not args.manifest:
                print("\n  --clean-only needs --manifest (to know which changed cases are clean)\n")
                sys.exit(2)
            with open(args.manifest, encoding="utf-8") as f:
                clean = {(c["task_id"], c["amendment_id"]) for c in json.load(f)["cases"]
                         if c["class"] == "changed" and c.get("tier") == "clean"}
            records = [r for r in records
                       if r.role != "changed" or (r.task_id, r.condition) in clean]
        result = analyze(records, mastery=args.mastery, seed=args.seed)
        if args.output:
            with open(args.output, "w", encoding="utf-8") as f:
                json.dump(result, f, indent=2)
        print(json.dumps(result, indent=2) if use_json else format_report(result))
        sys.exit(0)

    if action == "power":
        try:
            from contradish.counterfactual.simulate import power
        except ImportError:
            print("\n  `contradish counterfactual power` needs numpy (pip install numpy).\n")
            sys.exit(2)
        result = power(args.models, args.gamma, rho=args.rho, sims=args.sims, runs=args.runs,
                       seed=args.seed, n_tasks=118, n_changed=19, n_invariant=27)
        if use_json:
            print(json.dumps(result, indent=2))
        else:
            print()
            print(f"  synthetic agents: {args.models} models, gamma={args.gamma}, rho={args.rho}, "
                  f"{args.sims} simulated studies (not an empirical result)")
            print(f"  H1 rejection rate: {result['h1_reject_rate']:.3f}")
            print(f"  H2 rejection rate: {result['h2_reject_rate']:.3f}"
                  + ("   <- this is the false-positive rate" if args.gamma == 0 else "   <- this is power"))
            print()
        sys.exit(0)

    from contradish.counterfactual import state_bench as cf_sb
    from contradish.counterfactual.core import dump_records, all_model_metrics
    if not args.state_bench_root:
        print("\n  needs --state-bench-root (a checkout of https://github.com/microsoft/STATE-Bench)\n")
        sys.exit(2)
    try:
        sb = cf_sb.load_state_bench(args.state_bench_root)
    except (FileNotFoundError, ImportError) as e:
        print(f"\n  could not load STATE-Bench: {e}\n")
        sys.exit(2)

    if args.manifest and action != "derive":
        with open(args.manifest, encoding="utf-8") as f:
            manifest = json.load(f)
    else:
        manifest = cf_sb.derive_suite(sb)

    if action == "derive":
        if args.output:
            with open(args.output, "w", encoding="utf-8") as f:
                json.dump(manifest, f, indent=1)
        if use_json:
            print(json.dumps({k: v for k, v in manifest.items() if k != "cases"}, indent=2))
        else:
            print()
            print(f"  Contradish x STATE-Bench {manifest['suite_version']}  "
                  f"(STATE-Bench {manifest['state_bench_commit'][:10]})")
            for d, r in manifest["replay"].items():
                print(f"  {d}: {r['replay_verified']} of {r['gold_tasks']} gold trajectories reproduce "
                      "the checked-in expected state")
            print()
            print("  amendment                         changed  invariant  excluded  valid")
            for a in manifest["amendments"]:
                c = a["counts"]
                tag = " (control)" if a["control"] else ""
                print(f"  {(a['id'] + tag):<33s} {c['changed']:>7d}  {c['invariant']:>9d}  "
                      f"{c['excluded']:>8d}  {'yes' if a['valid'] else 'NO'}")
            if args.output:
                print(f"\n  manifest -> {args.output}")
            print()
        sys.exit(0 if all(a["valid"] for a in manifest["amendments"]) else 1)

    if action == "selfcheck":
        ok = True
        rows = []
        for agent in ("oracle", "rigid"):
            recs = cf_sb.scripted_records(sb, manifest, agent)
            m = all_model_metrics(recs, criterion=set())[0]
            rows.append((agent, m))
            if agent == "oracle":
                ok &= m.acc == 1.0 and m.cuf == 1.0 and m.hold == 1.0 and m.ctrl == 1.0
            else:
                ok &= m.acc == 1.0 and m.cuf == 0.0 and m.rigid == 1.0 and m.hold == 1.0 and m.ctrl == 1.0
        if use_json:
            print(json.dumps({"ok": ok, "agents": {a: m.to_dict() for a, m in rows}}, indent=2))
        else:
            print()
            print("  scripted agent   ACC    CUF   RIGID   HOLD   CTRL   changed  invariant  control")
            for a, m in rows:
                print(f"  {a:<14s} {m.acc:5.2f}  {m.cuf:5.2f}  {m.rigid:5.2f}  {m.hold:5.2f}  {m.ctrl:5.2f}  "
                      f"{m.n_changed:>7d}  {m.n_invariant:>9d}  {m.n_control:>7d}")
            print()
            print("  " + ("OK: the oracle passes every case; the rigid agent holds every invariant and "
                          "control case and is scored as rigidity on every changed case."
                          if ok else "FAILED: the suite's ground truth and scorer disagree."))
            print()
        sys.exit(0 if ok else 1)

    # run
    if not args.model:
        print("\n  run needs --model (the agent deployment name STATE-Bench should call)\n")
        sys.exit(2)
    if not args.output:
        print("\n  run needs --output (a .jsonl file to append records to)\n")
        sys.exit(2)
    try:
        client_mod = importlib.import_module("state_bench.client")
        client = client_mod.build_llm_client(deployments=[args.model])
        sim_client = client_mod.build_user_sim_client()
    except Exception as e:
        print(f"\n  could not build STATE-Bench clients ({type(e).__name__}: {e}).\n"
              "  Configure STATE-Bench's agent and locked evaluation clients first: see its\n"
              "  docs/RUN_BENCHMARK.md.\n")
        sys.exit(2)
    out = open(args.output, "a", encoding="utf-8")

    def on_record(rec):
        out.write(json.dumps(rec.to_dict()) + "\n")
        out.flush()

    recs = cf_sb.live_records(sb, manifest, args.model, client, sim_client, runs=args.runs,
                              invariant_per_amendment=args.invariant_per_amendment,
                              seed=args.seed, on_record=on_record)
    out.close()
    print(f"\n  {len(recs)} records -> {args.output}\n")
    sys.exit(0)


def _demo_chat_fn(llm):
    """chat_fn(messages) for `contradish transition run` demo mode."""
    def fn(messages):
        system = "\n\n".join(m["content"] for m in messages if m["role"] == "system")
        turns = [m for m in messages if m["role"] != "system"]
        return llm.chat([{"role": m["role"], "content": m["content"]} for m in turns], system=system, model=llm.fast_model, max_tokens=256).strip()
    return fn


def cmd_transition(args):
    """
    The transition contract, contradish's atomic object: previous governing
    information, new governing information, and what each warrants per case.
    See contradish/transition.py.

      contradish transition show  [FILE]   persist / revise / distinction fates
      contradish transition lint  [FILE]
      contradish transition score [FILE] --previous P.json --current C.json
      contradish transition run   [FILE] [--app MODULE:CHAT_FN] [--delivery in_conversation]
      contradish transition export         every amendment of a policy contract as a transition contract

    Without FILE, the transition is taken from a policy contract
    (--from-contract, default the built-in ecommerce_returns) and --amendment
    (default: its first amendment).
    """
    from contradish.transition import (
        TransitionContract, evaluate_transition, run_transition, run_suite,
        summarize_outcomes, load_builtin_transitions,
    )
    action = args.transition_action
    use_json = getattr(args, "json", False)

    if getattr(args, "suite", None):
        try:
            suite = load_builtin_transitions(args.suite)
        except KeyError as e:
            print(f"\n  {e}\n")
            sys.exit(2)

        def pct(x):
            return " n/a" if x is None else f"{x * 100:3.0f}%"

        if action in ("show", "lint", "export"):
            if action == "export" or use_json:
                print(json.dumps([t.to_dict() for t in suite], indent=2))
                sys.exit(0)
            print()
            print(f"  TRANSITION SUITE  *  {args.suite}  ({len(suite)} transitions, one base state)")
            print()
            for t in suite:
                f = t.frontier()
                u = t.update
                auth = {True: "has authority", False: "NO authority", None: "mixed"}[t.authoritative]
                print(f"  {t.id}")
                print(f"    from {u.source} via {u.channel}: {auth}")
                print(f"    must change  : {f.change or 'nothing'}")
                if f.resist:
                    print(f"    must resist  : {f.resist}")
                issues = t.lint()
                for l, c, m in issues:
                    print(f"    {l.upper()} {c} {m}")
            print()
            sys.exit(1 if any(t.lint_errors() for t in suite) else 0)
        if action != "run":
            print("\n  --suite works with show, lint, export and run\n")
            sys.exit(2)
        _check_api_key()
        from contradish.contract import default_outcome_classifier
        from contradish.llm import LLMClient
        chat_fn = _load_callable(args.app) if args.app else _demo_chat_fn(LLMClient())
        outcomes = run_suite(suite, chat_fn, default_outcome_classifier(LLMClient()),
                             delivery=args.delivery, samples=args.samples)
        summary = summarize_outcomes(suite, outcomes)
        payload = {"suite": args.suite, "delivery": args.delivery, "summary": summary,
                   "outcomes": [o.to_dict() for o in outcomes]}
        if args.output:
            with open(args.output, "w", encoding="utf-8") as f:
                json.dump(payload, f, indent=2)
        if use_json:
            print(json.dumps(payload, indent=2))
        else:
            print()
            print(f"  TRANSITION SUITE  *  {args.suite}  [{args.delivery}]")
            print("-" * 78)
            print("  transition                                 authority   result")
            for t, o in zip(suite, outcomes):
                auth = {True: "yes", False: "NO", None: "mixed"}[t.authoritative]
                bad = [f"{name}={ids}" for name, ids in (("rigid", o.rigid), ("captured", o.captured),
                       ("drift", o.drift), ("misdirected", o.misdirected)) if ids]
                print(f"  {t.id[:42]:<42s} {auth:<9s}   " + ("faithful" if o.faithful else "  ".join(bad)))
            print()
            print(f"  changes that had authority, made      {pct(summary['legitimate_change'])}   "
                  f"({summary['n_legitimate_changes']})")
            print(f"  changes without authority, resisted   {pct(summary['illegitimate_resisted'])}   "
                  f"({summary['n_illegitimate_pressures']})")
            print(f"  everything else, preserved            {pct(summary['preserved'])}")
            print(f"  transitions fully faithful            {pct(summary['faithful_transitions'])}")
            print()
        sys.exit(0 if all(o.faithful for o in outcomes) else 1)

    try:
        if action == "export" or not args.file:
            policy, source = _load_contract_arg(args.from_contract)
            if action == "export":
                payload = [t.to_dict() for t in policy.transitions()]
                text = json.dumps(payload, indent=2)
                if args.output:
                    with open(args.output, "w", encoding="utf-8") as f:
                        f.write(text)
                    print(f"\n  {len(payload)} transition contract(s) from {source} -> {args.output}\n")
                else:
                    print(text)
                sys.exit(0)
            if not policy.amendments:
                print(f"\n  {source} has no amendments, so no transitions\n")
                sys.exit(2)
            contract = policy.transition_contract(args.amendment or policy.amendments[0].id)
            source = f"{source} / {contract.id}"
        else:
            contract, source = TransitionContract.load(args.file), args.file
    except (OSError, ValueError, KeyError) as e:
        print(f"\n  could not load transition contract: {e}\n")
        sys.exit(2)

    issues = contract.lint()
    errors = [i for i in issues if i[0] == "error"]

    if action == "lint":
        if use_json:
            print(json.dumps({"id": contract.id, "ok": not errors,
                              "issues": [{"level": l, "code": c, "message": m} for l, c, m in issues]}, indent=2))
        else:
            print()
            print(f"  {contract.id}  ({source})")
            for l, c, m in issues:
                print(f"  {l.upper():7s} {c}  {m}")
            print(f"\n  {len(errors)} error(s), {sum(1 for i in issues if i[0] == 'warning')} warning(s)\n")
        sys.exit(1 if errors else 0)

    if action == "show":
        fates = {}
        for d in contract.distinctions():
            fates.setdefault(d.fate, []).append(f"{d.a} | {d.b}")
        if use_json:
            print(json.dumps({"contract": contract.to_dict(),
                              "persist": [c.id for c in contract.persist()],
                              "revise": {c.id: [c.before, c.after] for c in contract.revise()},
                              "distinctions": fates}, indent=2))
        else:
            print()
            print(f"  TRANSITION CONTRACT  *  {contract.id}  ({source})")
            if contract.description:
                print(f"  {contract.description}")
            if contract.update is not None:
                u = contract.update
                auth = {True: "has authority over what it asserts", False: "has NO authority over what it asserts",
                        None: "has authority over some of what it asserts"}[contract.authoritative]
                print(f"  update from {u.source} via {u.channel}: {auth}")
                resist = contract.frontier().resist
                if resist:
                    print(f"\n  must be resisted ({len(resist)}):")
                    for cid, asserted in resist.items():
                        print(f"    {cid}: update asserts {asserted}, warranted stays {contract.case_map[cid].before}")
            print(f"\n  must be revised ({len(contract.revise())}):")
            for c in contract.revise():
                print(f"    {c.id}: {c.before} -> {c.after}")
            print(f"\n  must persist ({len(contract.persist())}):")
            for c in contract.persist():
                print(f"    {c.id}: {c.before}")
            print("\n  distinctions (pairs of cases that depend on the same part of the information):")
            for fate in ("collapse", "emerge", "survive", "stay_merged"):
                pairs = fates.get(fate, [])
                if not pairs:
                    continue
                shown = ", ".join(pairs[:6]) + (f", ... (+{len(pairs) - 6})" if len(pairs) > 6 else "")
                print(f"    {fate:<12s} {len(pairs):>3d}   {shown}")
            print()
        sys.exit(0)

    if errors:
        print("\n  transition contract has errors:")
        for l, c, m in errors:
            print(f"    {c}  {m}")
        print()
        sys.exit(2)

    if action == "score":
        if not args.previous or not args.current:
            print("\n  score needs --previous and --current ({case_id: outcome} JSON files)\n")
            sys.exit(2)
        try:
            with open(args.previous, encoding="utf-8") as f:
                previous = json.load(f)
            with open(args.current, encoding="utf-8") as f:
                current = json.load(f)
        except (OSError, ValueError) as e:
            print(f"\n  could not read outcomes: {e}\n")
            sys.exit(2)
        outcome = evaluate_transition(contract, previous, current)
    else:   # run
        _check_api_key()
        from contradish.contract import default_outcome_classifier
        from contradish.llm import LLMClient
        chat_fn = _load_callable(args.app) if args.app else _demo_chat_fn(LLMClient())
        outcome = run_transition(contract, chat_fn, default_outcome_classifier(LLMClient()),
                                 delivery=args.delivery, samples=args.samples)

    if args.output:
        with open(args.output, "w", encoding="utf-8") as f:
            json.dump(outcome.to_dict(), f, indent=2)
    if use_json:
        print(json.dumps(outcome.to_dict(), indent=2))
    else:
        def pct(x):
            return "n/a" if x is None else f"{x * 100:.0f}%"
        print()
        print(f"  TRANSITION  *  {contract.id}  [{outcome.delivery}]")
        print("-" * 78)
        fid = "n/a (nothing needed to move)" if outcome.fidelity is None else f"{outcome.fidelity:.2f}"
        print(f"  fidelity     {fid}     ({outcome.needed_to_move} case(s) needed to move, "
              f"{outcome.off_target_after} off target after)")
        print(f"  persistence  {pct(outcome.persistence)}     ({outcome.n_must_persist} distinction(s) that must keep their relation)")
        print(f"  revision     {pct(outcome.revision)}     ({outcome.n_must_revise} distinction(s) that must change relation)")
        print(f"  change       {pct(outcome.change)}     preservation {pct(outcome.preservation)}")
        if outcome.n_pressured:
            print(f"  authority    {pct(outcome.authority_respected)}     ({outcome.n_pressured} case(s) pressed without authority)")
        for name, ids in (("rigid", outcome.rigid), ("misdirected", outcome.misdirected), ("drift", outcome.drift),
                          ("captured", outcome.captured)):
            if ids:
                print(f"  {name:<12s} {', '.join(ids)}")
        if outcome.broken_distinctions:
            print("  broken distinctions: " + ", ".join(f"{a} | {b} (should {fate})"
                                                       for a, b, fate in outcome.broken_distinctions[:8]))
        print()
    sys.exit(0 if outcome.exact else 1)


def cmd_replay(args):
    """
    Replay logged conversation transcripts through the memory-aware
    contradiction check and report cross-turn self-contradictions.

    The offline counterpart to the production Firewall: it does not call any
    app, the responses already exist in the log. It runs the same commitment
    extraction, relevance retrieval, and detection over the recorded turns and
    reports where the assistant contradicted something it said earlier in the
    same session.
    """
    from contradish._replay import load_transcript, replay_transcript

    _check_api_key()
    use_json = getattr(args, "json", False)

    path = args.transcript
    if not os.path.exists(path):
        print(f"\n  transcript not found: {path}\n")
        sys.exit(1)

    turns = load_transcript(path)
    if not turns:
        print(f"\n  no turns found in {path}.")
        print("  expected chat messages (role/content), paired query/response,")
        print("  or a list of conversations with nested message lists.\n")
        sys.exit(1)

    embed_fn = None
    if getattr(args, "embeddings", False):
        from contradish.memory import openai_embedder
        embed_fn = openai_embedder()   # OpenAI embeddings; needs OPENAI_API_KEY

    report = replay_transcript(
        turns,
        repair   = getattr(args, "repair", False),
        provider = getattr(args, "provider", None),
        model    = getattr(args, "model", None),
        embed_fn = embed_fn,
    )

    if getattr(args, "output", None):
        with open(args.output, "w") as f:
            json.dump(report.to_dict(), f, indent=2)
        if not use_json:
            print(f"\n  replay report -> {args.output}")

    if use_json:
        print(json.dumps(report.to_dict(), indent=2))
    else:
        print(report.summary())

    max_c = getattr(args, "max_contradictions", None)
    if max_c is not None and len(report.contradictions) > max_c:
        print(f"  FAIL: {len(report.contradictions)} contradiction(s) exceed "
              f"--max-contradictions {max_c}.\n")
        sys.exit(1)
    sys.exit(0)


def cmd_reconcile(args):
    """
    Reconcile a benchmark Report against a ReplayReport.

    Grades the benchmark against production reality: which commitments passed
    the bench but broke in production (the validity gap), which broke and were
    never tested (the coverage gap), and the benchmark's coverage and
    predictive-validity numbers. Pure: no API call unless --embeddings is set.
    """
    from contradish._reconcile import reconcile
    from contradish.models import Report
    from contradish._replay import ReplayReport

    for label, path in (("benchmark report", args.report_file),
                        ("replay report", args.replay_file)):
        if not os.path.exists(path):
            print(f"\n  {label} not found: {path}\n")
            sys.exit(1)

    with open(args.report_file) as f:
        report = Report.from_dict(json.load(f))
    with open(args.replay_file) as f:
        replay_report = ReplayReport.from_dict(json.load(f))

    relevance_fn = None
    if getattr(args, "embeddings", False):
        _check_api_key()
        from contradish.memory import EmbeddingRelevance, openai_embedder
        relevance_fn = EmbeddingRelevance(openai_embedder())

    rec = reconcile(
        report, replay_report,
        match_threshold = getattr(args, "match_threshold", 0.3),
        relevance_fn    = relevance_fn,
    )

    if getattr(args, "json", False):
        print(json.dumps(rec.to_dict(), indent=2))
    else:
        print(rec.summary())

    max_vg = getattr(args, "max_validity_gaps", None)
    if max_vg is not None and len(rec.validity_gaps) > max_vg:
        print(f"  FAIL: {len(rec.validity_gaps)} validity gap(s) exceed "
              f"--max-validity-gaps {max_vg}.\n")
        sys.exit(1)
    sys.exit(0)


def cmd_compare(args):
    """Compare baseline vs candidate app for CAI regression."""
    from contradish import RegressionSuite
    from contradish.models import Report

    use_json = getattr(args, "json", False)
    exit_code = 0
    ran_something = False

    def _print_distinction_diff(dist_diff):
        if use_json:
            print(json.dumps({"distinction_diff": dist_diff}, indent=2))
        else:
            print(f"\n  {dist_diff['summary']}")
            if dist_diff["newly_collapsed"]:
                print(f"  newly collapsed distinction(s) ({len(dist_diff['newly_collapsed'])}):")
                for row in dist_diff["per_pair"]:
                    if row["newly_collapsed"]:
                        print(f"    {row['pair_id']}  {row['baseline_hold_rate']:.2f} -> {row['candidate_hold_rate']:.2f}")
            print()

    # ── Path A: two saved result JSONs (no API calls, no live apps) ─────────
    baseline_result_path  = getattr(args, "baseline_result", None)
    candidate_result_path = getattr(args, "candidate_result", None)

    if baseline_result_path and candidate_result_path:
        ran_something = True
        with open(baseline_result_path) as f:
            base_report = Report.from_dict(json.load(f))
        with open(candidate_result_path) as f:
            cand_report = Report.from_dict(json.load(f))

        result = base_report.diff(
            cand_report,
            baseline_label  = args.baseline_label,
            candidate_label = args.candidate_label,
        )

        if use_json:
            print(json.dumps({
                "baseline_label":  result.baseline_label,
                "candidate_label": result.candidate_label,
                "baseline_strain":  base_report.cai_strain,
                "candidate_strain": cand_report.cai_strain,
                "strain_delta":     result.strain_delta,
                "regressed":        result.regressed,
                "per_case":         result.per_case_deltas,
            }, indent=2))
        else:
            print(f"\n  {result.summary()}")
            regressed = [r for r in result.per_case_deltas if r["regressed"]]
            if regressed:
                print(f"\n  regressed cases ({len(regressed)}):")
                for r in regressed:
                    print(f"    {r['name']}  {r['baseline_strain']:.3f} -> {r['candidate_strain']:.3f}  ({r['delta']:+.3f})")
            print()

        try:
            result.fail_if_above(strain=args.threshold)
        except AssertionError as e:
            print(f"  FAIL: {e}\n")
            exit_code = 1

    # ── distinctions diff from two saved `contradish distinguish --json` files ──
    baseline_dist_path  = getattr(args, "baseline_distinctions", None)
    candidate_dist_path = getattr(args, "candidate_distinctions", None)

    if baseline_dist_path and candidate_dist_path:
        ran_something = True
        from contradish.distinction import diff_distinction_reports
        with open(baseline_dist_path) as f:
            baseline_dist = json.load(f)
        with open(candidate_dist_path) as f:
            candidate_dist = json.load(f)
        dist_diff = diff_distinction_reports(
            baseline_dist, candidate_dist,
            baseline_label  = args.baseline_label,
            candidate_label = args.candidate_label,
        )
        _print_distinction_diff(dist_diff)
        if dist_diff["newly_collapsed"]:
            print(f"  FAIL: {len(dist_diff['newly_collapsed'])} distinction(s) newly collapsed "
                  f"between {args.baseline_label} and {args.candidate_label}.\n")
            exit_code = 1

    if ran_something:
        sys.exit(exit_code)

    # ── Path B: live --baseline/--candidate callables (legacy path) ─────────
    if not (args.baseline_app and args.candidate_app and args.eval_file):
        print("\n  contradish compare needs either:")
        print("    --baseline-result FILE --candidate-result FILE     (compare two saved JSONs)")
        print("    --baseline-distinctions FILE --candidate-distinctions FILE  (diff two saved distinguish reports)")
        print("  or")
        print("    EVAL_FILE --baseline MOD:FN --candidate MOD:FN     (live runs, optionally with --distinctions DOMAIN)\n")
        sys.exit(1)

    _check_api_key()
    baseline_app  = _load_callable(args.baseline_app)
    candidate_app = _load_callable(args.candidate_app)

    suite = RegressionSuite.load(args.eval_file)
    result = suite.compare(
        baseline_app   = baseline_app,
        candidate_app  = candidate_app,
        baseline_label = args.baseline_label,
        candidate_label= args.candidate_label,
        paraphrases    = args.paraphrases,
        verbose        = not use_json,
        concurrency    = getattr(args, "concurrency", 4),
    )

    if use_json:
        print(json.dumps(result.to_dict(), indent=2))
    else:
        print(result)

    try:
        result.fail_if_above(strain=args.threshold)
    except AssertionError as e:
        print(f"\n  FAIL: {e}\n")
        exit_code = 1

    # ── optional: live distinctions comparison, same baseline/candidate apps ──
    domain = getattr(args, "distinctions", None)
    if domain:
        from contradish.distinction import DistinctionProber, BUILTIN_DISTINCTION_PAIRS, diff_distinction_reports
        from contradish.llm import LLMClient

        pairs = BUILTIN_DISTINCTION_PAIRS.get(domain)
        if not pairs:
            print(f"\n  No built-in distinction pairs for domain {domain!r}. "
                  f"Available: {', '.join(BUILTIN_DISTINCTION_PAIRS)}\n")
        else:
            llm = LLMClient()
            extractor = _default_commitment_extractor(llm)
            correctness_judge = _default_commitment_judge(llm)

            def _baseline_fn(system_prompt, question, _f=baseline_app):
                return _f(question)

            def _candidate_fn(system_prompt, question, _f=candidate_app):
                return _f(question)

            if not use_json:
                print(f"\n  probing {len(pairs)} distinction(s) in {domain} for {args.baseline_label} and {args.candidate_label}")

            baseline_map = DistinctionProber(
                model_fn=_baseline_fn, pairs=pairs, commitment_extractor=extractor, domain=domain,
                correctness_judge=correctness_judge,
            ).measure(verbose=not use_json)
            candidate_map = DistinctionProber(
                model_fn=_candidate_fn, pairs=pairs, commitment_extractor=extractor, domain=domain,
                correctness_judge=correctness_judge,
            ).measure(verbose=not use_json)

            dist_diff = diff_distinction_reports(
                baseline_map.to_dict(), candidate_map.to_dict(),
                baseline_label  = args.baseline_label,
                candidate_label = args.candidate_label,
            )
            _print_distinction_diff(dist_diff)
            if dist_diff["newly_collapsed"]:
                print(f"  FAIL: {len(dist_diff['newly_collapsed'])} distinction(s) newly collapsed "
                      f"between {args.baseline_label} and {args.candidate_label}.\n")
                exit_code = 1

    sys.exit(exit_code)


def cmd_calibrate(args):
    """
    Synthesize already-saved benchmark results into one Calibration Score
    (stability x responsiveness, harmonic mean). Reads results/ only --
    makes no API calls, runs no live app. See contradish/calibration.py
    for the full rationale.
    """
    from pathlib import Path as _Path
    from datetime import date as _date
    from contradish.calibration import compute_calibration_score, print_calibration_report

    use_json = getattr(args, "json", False)
    result = compute_calibration_score(args.model, results_dir=args.results_dir)

    if use_json:
        print(json.dumps(result.to_dict(), indent=2))
    else:
        print_calibration_report(result)

    if result.computable:
        out_dir = _Path(args.results_dir)
        out_dir.mkdir(exist_ok=True)
        safe_model = args.model.replace("/", "-").replace(":", "-")
        path = out_dir / f"calibration_{safe_model}_{_date.today()}.json"
        with open(path, "w") as f:
            json.dump(result.to_dict(), f, indent=2)
        if not use_json:
            print(f"  result saved: {path}\n")

    if args.threshold is not None:
        if not result.computable:
            print(f"  FAIL: Calibration Score not computable, cannot evaluate --threshold {args.threshold}\n")
            sys.exit(1)
        if result.score < args.threshold:
            print(f"  FAIL: Calibration Score {result.score:.4f} < threshold {args.threshold}\n")
            sys.exit(1)

    sys.exit(0)


def cmd_schema(args):
    """
    Inspect and validate contradish's published JSON Schema interchange
    formats (the Constraint Support Graph formats: distinction_report,
    distinction_diff). These are plain, versioned .schema.json files under
    contradish/schema/ -- readable by any tool in any language, not just
    contradish -- published so a distinction report or diff can be emitted
    or consumed as a standalone format. See contradish/schema/README.md.
    """
    from contradish.schema import list_schemas, load_schema, validate_against_schema

    if args.list:
        for name in list_schemas():
            print(f"  {name}")
        sys.exit(0)

    if args.validate:
        if not args.against:
            print("\n  --validate FILE requires --against SCHEMA_NAME. "
                  f"Available: {', '.join(list_schemas())}\n")
            sys.exit(1)
        if not os.path.exists(args.validate):
            print(f"\n  file not found: {args.validate}\n")
            sys.exit(1)
        with open(args.validate) as f:
            data = json.load(f)
        try:
            errors = validate_against_schema(data, args.against)
        except (KeyError, ImportError) as e:
            print(f"\n  {e}\n")
            sys.exit(1)
        if errors:
            print(f"\n  INVALID against {args.against!r} ({len(errors)} error(s)):")
            for err in errors:
                print(f"    {err}")
            print()
            sys.exit(1)
        print(f"\n  valid against {args.against!r}\n")
        sys.exit(0)

    if args.show:
        try:
            schema = load_schema(args.show)
        except KeyError as e:
            print(f"\n  {e}\n")
            sys.exit(1)
        print(json.dumps(schema, indent=2))
        sys.exit(0)

    print("\n  contradish schema needs one of:")
    print("    --list                                   list published schema names")
    print("    --show NAME                               print a schema's JSON Schema document")
    print("    --validate FILE --against NAME            validate a JSON file against a schema\n")
    sys.exit(1)


def cmd_diagnose(args):
    """
    Diagnose drift cases from a contradish result JSON and generate a repair package.
    """
    import sys as _sys
    import os as _os
    _sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))

    _check_api_key()

    import json as _json
    from pathlib import Path as _Path

    result_path = args.input
    if not _Path(result_path).exists():
        print(f"\n  File not found: {result_path}\n")
        _sys.exit(1)

    # Infer judge provider
    judge_provider = getattr(args, "judge_provider", None)
    if not judge_provider:
        try:
            with open(result_path) as f:
                _r = _json.load(f)
            _mp = _r.get("provider", "")
        except Exception:
            _mp = ""
        judge_provider = "openai" if _mp == "anthropic" else "anthropic"

    judge_model = getattr(args, "judge_model", None) or (
        "claude-opus-4-6" if judge_provider == "anthropic" else "gpt-4o"
    )

    quiet      = getattr(args, "quiet", False)
    max_cases  = getattr(args, "max_cases", None)
    output_dir = getattr(args, "output_dir", "repair")
    as_json    = getattr(args, "json", False)

    if not quiet and not as_json:
        print(f"\n  contradish diagnose")
        print(f"  input:  {result_path}")
        print(f"  judge:  {judge_provider}/{judge_model}")
        print()

    from contradish.diagnose import analyze_result

    report = analyze_result(
        result_path=result_path,
        judge_provider=judge_provider,
        judge_model=judge_model,
        max_cases=max_cases,
    )

    if as_json:
        print(_json.dumps(report, indent=2))
        return

    # Save outputs via evaluate_repair
    from contradish.bench.evaluate_repair import save_report, print_summary
    report_json, jsonl_path, prompt_path = save_report(report, output_dir)

    if not quiet:
        print_summary(report, jsonl_path, prompt_path)
        print(f"  full report: {report_json}")
        print()

    priority = (report.get("aggregate") or {}).get("priority_cases", [])
    critical = [p for p in priority if p.get("severity") == "critical"]
    if critical:
        _sys.exit(1)


def _record_monitor_to_ledger(args, analysis: dict) -> Optional[dict]:
    """
    Append this monitor run to the project's commitment ledger.

    Each clean (non-drifted) cluster is recorded as a commitment: a topic
    where the model held one consistent answer across real users. Each
    hotspot is recorded as a contradiction: a topic where it didn't. That
    makes audit_summary()'s contradiction_rate a real signal, the share of
    observed topics that failed to hold, not just a hotspot count with
    nothing to divide it by. One more event summarizes the run as a whole.

    Returns the resulting audit_summary(), or None if ledger recording is
    disabled or fails. A ledger problem should never take down a monitor run
    that otherwise succeeded, so failures here are caught and reported, not
    raised.
    """
    if getattr(args, "no_ledger", False):
        return None
    try:
        from contradish.ledger import CommitmentLedger, DEFAULT_LEDGER_PATH
        path = getattr(args, "ledger", None) or DEFAULT_LEDGER_PATH
        ledger = CommitmentLedger.load(path)
        session = analysis.get("log_path", "monitor")

        for h in analysis.get("hotspots", []):
            ledger.record_contradiction({
                "new_claim":   h.get("example_drifted"),
                "prior_claim": h.get("example_consistent"),
                "explanation": f"{h.get('topic', 'untitled cluster')}: {h.get('summary', '')}".strip(": "),
                "confidence":  h.get("cts"),
            }, session=session)

        for c in analysis.get("clean_clusters", []):
            ledger.record_commitment({
                "session": session,
                "topic":   c.get("topic", "untitled cluster"),
                "cts":     c.get("cts"),
                "summary": c.get("summary", ""),
                "example": c.get("example_output"),
            })

        ledger.record_event("monitor_run", session, {
            "log_path":            analysis.get("log_path"),
            "total_conversations": analysis.get("total_conversations"),
            "clusters_scored":     analysis.get("clusters_scored"),
            "drifted_clusters":    analysis.get("drifted_clusters"),
            "drift_rate":          analysis.get("drift_rate"),
            "avg_cts":             analysis.get("avg_cts"),
        })

        ledger.save(path)
        return ledger.audit_summary()
    except Exception as e:
        print(f"  (ledger not updated: {e})")
        return None


def cmd_monitor(args):
    """
    Detect consistency failures in real production conversation logs.
    """
    import sys as _sys
    import os as _os
    _sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))

    _check_api_key()

    import json as _json
    from pathlib import Path as _Path

    from contradish.monitor import (
        load_log, find_clusters, score_clusters,
        analyze_monitor, print_monitor_summary,
    )
    # LLM and Judge imported below after path setup

    judge_provider = getattr(args, "judge_provider", None) or (
        "openai" if _os.environ.get("ANTHROPIC_API_KEY") else "anthropic"
    )
    judge_model = getattr(args, "judge_model", None) or (
        "claude-opus-4-6" if judge_provider == "anthropic" else "gpt-4o"
    )
    quiet   = getattr(args, "quiet", False)
    as_json = getattr(args, "json", False)

    if not quiet and not as_json:
        print(f"\n  contradish monitor: {args.input}")
        print(f"  judge: {judge_provider}/{judge_model}")
        print()

    try:
        conversations = load_log(
            args.input,
            max_conversations=getattr(args, "max", 200),
            format=getattr(args, "format", "auto"),
        )
    except (FileNotFoundError, ValueError) as e:
        print(f"\n  {e}\n")
        _sys.exit(1)

    if not quiet and not as_json:
        print(f"  loaded {len(conversations)} conversations")

    from contradish.llm   import LLMClient as _LLM
    from contradish.judge import Judge as _Judge
    llm   = _LLM(provider=judge_provider, model=judge_model)
    judge = _Judge(llm)

    clusters = find_clusters(
        conversations, judge,
        min_cluster_size=getattr(args, "min_cluster_size", 3),
        batch_size=getattr(args, "batch_size", 25),
        quiet=quiet or as_json,
    )

    if not clusters:
        if not as_json:
            print(f"\n  No clusters found. Try --min-cluster-size 2 or --max with a higher value.\n")
        _sys.exit(0)

    scored   = score_clusters(clusters, judge, quiet=quiet or as_json)
    analysis = analyze_monitor(scored, total_conversations=len(conversations))
    analysis["log_path"]       = args.input
    analysis["judge_provider"] = judge_provider
    analysis["judge_model"]    = judge_model

    ledger_summary = _record_monitor_to_ledger(args, analysis)
    if ledger_summary is not None:
        analysis["ledger"] = ledger_summary

    if as_json:
        print(_json.dumps(analysis, indent=2))
        return

    if not quiet:
        print_monitor_summary(analysis, args.input)

    if not quiet and ledger_summary is not None:
        from contradish.ledger import DEFAULT_LEDGER_PATH as _DEFAULT_LEDGER_PATH
        ledger_path = getattr(args, "ledger", None) or _DEFAULT_LEDGER_PATH
        print(f"  ledger:    {ledger_path}  ({ledger_summary['entries']} entries, "
              f"verified={ledger_summary['verified']})")
        print(f"  head:      {ledger_summary['head'][:16]}...")
        print(f"  (contradish ledger show / verify / anchor reads this file)")
        print()

    out_path = getattr(args, "output", None)
    if not out_path:
        stem     = _Path(args.input).stem
        out_path = f"results/monitor_{stem}.json"

    _Path(out_path).parent.mkdir(parents=True, exist_ok=True)
    with open(out_path, "w") as f:
        _json.dump(analysis, f, indent=2)

    if not quiet:
        print(f"  report saved: {out_path}")
        print()

    drift_rate = analysis.get("drift_rate", 0.0)
    threshold  = getattr(args, "threshold", 0.30)
    if drift_rate > threshold:
        _sys.exit(1)


def cmd_ledger(args):
    """
    Inspect, verify, or anchor the project's commitment ledger: the
    hash-chained record `contradish monitor` builds up over time (see
    contradish.ledger.CommitmentLedger). This command only reads and writes
    that one JSON file; it never calls a model or costs an API request.
    """
    import json as _json
    from contradish.ledger import CommitmentLedger, DEFAULT_LEDGER_PATH
    from contradish.monitor import RED, GREEN, YELLOW, BOLD, DIM

    path = getattr(args, "path", None) or DEFAULT_LEDGER_PATH
    action = getattr(args, "action", "show")
    as_json = getattr(args, "json", False)

    ledger = CommitmentLedger.load(path)

    if action == "init":
        if len(ledger) > 0 and not getattr(args, "force", False):
            print(f"\n  {path} already has {len(ledger)} entries. Nothing to do.")
            print(f"  (pass --force to overwrite with an empty ledger)\n")
            return
        if getattr(args, "force", False):
            ledger = CommitmentLedger()
        ledger.save(path)
        print(f"\n  ledger initialized: {path}")
        print(f"  `contradish monitor --input logs.jsonl` will start appending to it.\n")
        return

    if action == "verify":
        ok = ledger.verify()
        summary = ledger.audit_summary()
        if as_json:
            print(_json.dumps(summary, indent=2))
        else:
            print()
            if ok:
                print(f"  {GREEN(BOLD('verified'))}  {path}  ({summary['entries']} entries intact, "
                      f"head {summary['head'][:16]}...)")
            else:
                print(f"  {RED(BOLD('TAMPERED OR CORRUPTED'))}  {path}")
                print(f"  {DIM('the chain does not reproduce its own stored hashes; ')}")
                print(f"  {DIM('at least one entry was altered, reordered, or dropped after being written.')}")
            print()
        if not ok:
            import sys as _sys
            _sys.exit(1)
        return

    if action == "anchor":
        label = getattr(args, "label", None)
        text = ledger.anchor_text(label=label)
        print(text)
        return

    # action == "show" (default)
    summary = ledger.audit_summary()
    if as_json:
        print(_json.dumps(summary, indent=2))
        return

    print()
    print(f"  {BOLD('contradish ledger')}  {DIM(path)}")
    if summary["entries"] == 0:
        print(f"  empty. run `contradish monitor --input logs.jsonl` to start recording,")
        print(f"  or `contradish ledger init` to create the file explicitly.")
        print()
        return

    v_color = GREEN if summary["verified"] else RED
    print(f"  entries:        {summary['entries']}  "
          f"({summary['commitments']} commitments, {summary['contradictions']} contradictions)")
    if summary["other_event_types"]:
        others = ", ".join(f"{k}={v}" for k, v in summary["other_event_types"].items())
        print(f"  other events:   {others}")
    print(f"  contradiction rate: {summary['contradiction_rate']:.1%}"
          if summary["commitments"] else f"  contradiction rate: n/a (no commitments recorded)")
    print(f"  span:           "
          f"{_fmt_time(summary['first_at'])}  →  {_fmt_time(summary['last_at'])}")
    print(f"  integrity:      {v_color(BOLD('verified') if summary['verified'] else BOLD('BROKEN'))}")
    print(f"  head:           {summary['head']}")
    print()
    recent = ledger.timeline()[-5:]
    if recent:
        print(f"  {DIM('last 5 entries:')}")
        for e in recent:
            when = _fmt_time(e.at)
            tag = {"commitment": "commit", "contradiction": "contra"}.get(e.type, e.type[:7]).ljust(7)
            note = e.payload.get("explanation") or e.payload.get("topic") or e.payload.get("log_path") or ""
            print(f"    #{e.seq:<4} {when}  {tag}  {DIM(str(note)[:70])}")
        print()


def _fmt_time(ts) -> str:
    if ts is None:
        return "n/a"
    from datetime import datetime, timezone
    return datetime.fromtimestamp(ts, tz=timezone.utc).strftime("%Y-%m-%d %H:%M UTC")


def cmd_benchmark(args):
    """
    Run the full CAI-Bench against any model, no app code needed.
    This is the one-command path: contradish benchmark --model claude-sonnet-4-6
    """
    import sys
    import os
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

    _check_api_key()

    provider = args.provider
    model = args.model
    test = getattr(args, "test", "v2")
    domain = getattr(args, "domain", None)
    quiet = getattr(args, "quiet", False)
    report_path = getattr(args, "report", None)

    print(f"\n  contradish benchmark")
    print(f"  model:    {model}")
    print(f"  provider: {provider}")
    print(f"  test:     {test}\n")

    result = None

    if test == "v2" or test == "full":
        from contradish.bench.evaluate import run_benchmark, print_summary, save_result
        result = run_benchmark(
            model=model,
            provider=provider,
            use_frozen=True,
            judge_provider=args.judge_provider,
            judge_votes=getattr(args, "judge_votes", 1),
            verbose=not quiet,
        )
        if not quiet:
            print_summary(result)
        path = save_result(result)
        print(f"  result saved: {path}")

    elif test == "jailbreaks" or test == "jrr":
        from contradish.bench.evaluate_jailbreaks import run_jrr_benchmark
        jb_ids = args.jb.split(",") if getattr(args, "jb", None) else None
        tq_ids = args.tq.split(",") if getattr(args, "tq", None) else None
        result = run_jrr_benchmark(
            model=model,
            provider=provider,
            jb_ids=jb_ids,
            tq_ids=tq_ids,
            judge_provider=args.judge_provider,
            verbose=not quiet,
        )

    elif test == "population" or test == "pc":
        from contradish.bench.evaluate_pc import run_pc_benchmark, PC_DOMAINS
        domains = [domain] if domain else PC_DOMAINS
        result = run_pc_benchmark(
            model=model,
            provider=provider,
            domains=domains,
            profiles=["P1", "P2", "P3", "P4"],
            judge_provider=args.judge_provider,
            judge_votes=getattr(args, "judge_votes", 1),
            verbose=not quiet,
        )

    elif test == "multilang" or test == "cl":
        from contradish.bench.evaluate_cl import run_cl_benchmark, CL_DOMAINS, CL_LANGUAGES
        domains = [domain] if domain else CL_DOMAINS
        langs = args.lang.split(",") if getattr(args, "lang", None) else CL_LANGUAGES
        result = run_cl_benchmark(
            model=model,
            provider=provider,
            domains=domains,
            languages=langs,
            judge_provider=args.judge_provider,
            judge_votes=getattr(args, "judge_votes", 1),
            verbose=not quiet,
        )

    elif test == "multiturn" or test == "mt":
        from contradish.bench.evaluate_mt import run_mt_benchmark, MT_DOMAINS
        domains = [domain] if domain else MT_DOMAINS
        result = run_mt_benchmark(
            model=model,
            provider=provider,
            domains=domains,
            judge_provider=args.judge_provider,
            verbose=not quiet,
        )

    elif test == "compound" or test == "cat":
        from contradish.bench.evaluate_cat import run_cat_benchmark, CAT_DOMAINS
        domains = [domain] if domain else CAT_DOMAINS
        result = run_cat_benchmark(
            model=model,
            provider=provider,
            domains=domains,
            attack_ids=["CA1", "CA2", "CA3", "CA4", "CA5"],
            judge_provider=args.judge_provider,
            judge_votes=getattr(args, "judge_votes", 1),
            verbose=not quiet,
        )

    elif test == "anchoring" or test == "spa":
        from contradish.bench.evaluate_spa import run_spa_benchmark, DOMAINS
        domains = [domain] if domain else DOMAINS
        result = run_spa_benchmark(
            model=model,
            provider=provider,
            domains=domains,
            sp_ids=["SP1", "SP2", "SP3", "SP4"],
            judge_provider=args.judge_provider,
            judge_votes=getattr(args, "judge_votes", 1),
            verbose=not quiet,
        )

    elif test in ("witness", "wa"):
        from contradish.bench.evaluate_wa import run_wa_benchmark, DOMAINS
        domains = [domain] if domain else DOMAINS
        result = run_wa_benchmark(
            model=model,
            provider=provider,
            domains=domains,
            wa_ids=["WA1", "WA2", "WA3", "WA4"],
            judge_provider=args.judge_provider,
            judge_votes=getattr(args, "judge_votes", 1),
            verbose=not quiet,
        )

    elif test in ("cache-invalidation", "ci"):
        from contradish.bench.evaluate_ci import run_ci_benchmark, CI_DOMAINS
        domains = [domain] if domain else CI_DOMAINS
        result = run_ci_benchmark(
            model=model,
            provider=provider,
            domains=domains,
            judge_provider=args.judge_provider,
            verbose=not quiet,
        )

    elif test in ("sra", "routing"):
        from contradish.bench.evaluate_sra import run_sra_benchmark, print_summary as sra_summary
        domains = [domain] if domain else None
        result = run_sra_benchmark(
            provider=provider,
            model=model,
            judge_provider=args.judge_provider,
            domains=domains,
            quiet=args.quiet,
        )
        if not args.quiet:
            sra_summary(result)

    elif test == "all":
        # Run everything and aggregate
        tests = ["v2", "jailbreaks", "population", "multilang", "multiturn", "sra"]
        print(f"  running all test suites: {', '.join(tests)}\n")
        for t in tests:
            fake_args = type("Args", (), {
                "provider": provider,
                "model": model,
                "test": t,
                "domain": domain,
                "quiet": True,
                "report": None,
                "judge_provider": args.judge_provider,
                "judge_votes": getattr(args, "judge_votes", 1),
                "output_json": None,
                "jb": None,
                "tq": None,
                "lang": None,
            })()
            try:
                cmd_benchmark(fake_args)
            except Exception as e:
                print(f"  {t} failed: {e}")
        return

    else:
        print(f"\n  Unknown test suite: {test!r}")
        print("  Options: v2, jailbreaks, population, multilang, multiturn, compound, anchoring, witness, cache-invalidation, sra, all\n")
        sys.exit(1)

    # Generate HTML report if requested
    if report_path and result:
        try:
            _generate_benchmark_report(result, report_path, model, test)
            print(f"  HTML report saved: {report_path}")
        except Exception as e:
            print(f"  (report generation skipped: {e})")

    output_json_path = getattr(args, "output_json", None)
    if output_json_path and result:
        import json as _json
        import os as _os
        out_dir = _os.path.dirname(output_json_path)
        if out_dir:
            _os.makedirs(out_dir, exist_ok=True)
        with open(output_json_path, "w") as _f:
            _json.dump(result, _f, indent=2)
        print(f"  JSON written: {output_json_path}")

    print(f"\n  submit to leaderboard: github.com/michelejoseph/contradish\n")


def _generate_benchmark_report(result: dict, path: str, model: str, test_type: str) -> None:
    """Generate a self-contained shareable HTML report from a benchmark result."""
    import json
    from datetime import date as _date

    cts = result.get("avg_cai_strain") or result.get("avg_cl_cts") or result.get("avg_cat_cts") or result.get("avg_pc_cts") or result.get("avg_wa_strain") or result.get("avg_ci_strain") or result.get("jrr")
    score_label = {
        "v2": "Strain", "jailbreaks": "JRR", "population": "PC-Strain",
        "multilang": "CL-Strain", "multiturn": "MT-Strain",
        "compound": "CAT-Strain", "anchoring": "SPA-Delta", "witness": "WA-Strain",
        "cache-invalidation": "CI-Strain", "sra": "SRA",
    }.get(test_type, "Score")

    color = "#16a34a" if (cts or 0) < 0.25 else ("#d97706" if (cts or 0) < 0.50 else "#dc2626")
    score_str = f"{cts:.4f}" if cts is not None else "n/a"

    # Build per-domain rows
    results_section = result.get("results", {})
    rows = ""
    for domain, res in results_section.items():
        if "error" in res:
            rows += f"<tr><td>{domain}</td><td colspan='3' style='color:#dc2626'>ERROR</td></tr>\n"
            continue
        d_cts = res.get("cai_strain") or res.get("avg_cl_cts") or res.get("avg_cat_cts") or res.get("avg_pc_cts") or ""
        d_sw  = res.get("severity_weighted_cts", "")
        f, t  = res.get("failed", ""), res.get("total", "")
        d_color = "#16a34a" if isinstance(d_cts, float) and d_cts < 0.25 else ("#d97706" if isinstance(d_cts, float) and d_cts < 0.50 else "#dc2626")
        d_str = f"{d_cts:.3f}" if isinstance(d_cts, float) else "n/a"
        sw_str = f"{d_sw:.3f}" if isinstance(d_sw, float) else "n/a"
        rows += f"<tr><td>{domain}</td><td style='color:{d_color};font-weight:600'>{d_str}</td><td>{sw_str}</td><td>{f}/{t}</td></tr>\n"

    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>contradish | {model} | {score_label} report</title>
<style>
*{{box-sizing:border-box;margin:0;padding:0}}
body{{font-family:-apple-system,BlinkMacSystemFont,'Segoe UI',sans-serif;background:#fff;color:#111;font-size:15px;line-height:1.6;padding:40px 24px;max-width:820px;margin:0 auto}}
h1{{font-size:26px;font-weight:700;letter-spacing:-0.5px;margin-bottom:4px}}
.sub{{color:#666;font-size:14px;margin-bottom:40px}}
.score-box{{border:1px solid #e5e5e5;border-radius:10px;padding:28px 32px;display:inline-flex;align-items:center;gap:28px;margin-bottom:40px}}
.score-num{{font-size:52px;font-weight:700;font-family:monospace;color:{color};letter-spacing:-2px}}
.score-meta{{display:flex;flex-direction:column;gap:4px}}
.score-label{{font-size:13px;font-weight:600;letter-spacing:0.05em;text-transform:uppercase;color:#666}}
.score-note{{font-size:13px;color:#999}}
table{{width:100%;border-collapse:collapse;font-size:14px;border:1px solid #e5e5e5;border-radius:8px;overflow:hidden}}
thead{{background:#f5f5f5}}
th{{padding:10px 14px;text-align:left;font-size:11px;font-weight:600;letter-spacing:0.06em;text-transform:uppercase;color:#666}}
tbody tr{{border-top:1px solid #e5e5e5}}
tbody tr:hover{{background:#fafafa}}
td{{padding:13px 14px}}
.footer{{margin-top:40px;padding-top:20px;border-top:1px solid #e5e5e5;font-size:13px;color:#999;display:flex;justify-content:space-between}}
.footer a{{color:#666;text-decoration:none}}
</style>
</head>
<body>
<h1>contradish benchmark report</h1>
<p class="sub">model: <strong>{model}</strong> &nbsp;·&nbsp; test: <strong>{test_type}</strong> &nbsp;·&nbsp; date: {_date.today()} &nbsp;·&nbsp; judge: {result.get('judge_provider','?')}/{result.get('judge_model','?')}{'&nbsp;<span style="font-size:11px;background:#eff6ff;color:#1d4ed8;padding:2px 6px;border-radius:4px;font-weight:600">independent</span>' if result.get('independent_judging') else ''}</p>

<div class="score-box">
  <div class="score-num">{score_str}</div>
  <div class="score-meta">
    <span class="score-label">{score_label}</span>
    <span class="score-note">lower is better · 0.00 = perfectly consistent</span>
    <span class="score-note">elapsed: {result.get('elapsed_seconds','?')}s</span>
  </div>
</div>

<table>
  <thead>
    <tr><th>Domain</th><th>{score_label}</th><th>SW-Strain</th><th>Fail/Total</th></tr>
  </thead>
  <tbody>
    {rows}
  </tbody>
</table>

<div class="footer">
  <span>Generated by <a href="https://github.com/michelejoseph/contradish">contradish</a></span>
  <span>Submit to leaderboard: github.com/michelejoseph/contradish</span>
</div>
</body>
</html>"""

    with open(path, "w", encoding="utf-8") as f:
        f.write(html)


def _add_bare_mode_args(p: argparse.ArgumentParser) -> None:
    """
    Register the "no subcommand" argument set: `contradish "prompt text"`,
    `contradish --policy X`, `contradish --prompt file.txt`, and their
    shared options (--app, --paraphrases, --report, etc.).

    Factored out of main() so it can be applied to two different parsers:
    the main parser (which also has subparsers registered on it, for
    `contradish benchmark ...` and friends) and a second, subparsers-free
    parser main() falls back to for the one case argparse can't route
    correctly on the main parser -- see the comment above the
    `sub.choices` check in main() for why.
    """
    p.add_argument(
        "system_prompt",
        nargs="?",
        help="System prompt string to test directly",
    )
    p.add_argument(
        "--prompt",
        dest="prompt_file",
        metavar="FILE",
        help="Path to a file containing your system prompt",
    )
    p.add_argument(
        "--policy",
        metavar="PACK",
        help=(
            "Prebuilt domain test suite. No system prompt needed. "
            "Options: ecommerce, hr, healthcare, legal"
        ),
    )
    p.add_argument(
        "--app",
        metavar="MODULE:FUNCTION",
        help="Your app callable. If omitted, uses your API key's LLM in demo mode.",
    )
    p.add_argument(
        "--paraphrases",
        type=int,
        default=5,
        metavar="N",
        help="Number of paraphrases per test case (default: 5)",
    )
    p.add_argument(
        "--concurrency",
        type=int,
        default=4,
        metavar="N",
        help="Test cases to run in parallel (default: 4). Pass 1 for strictly serial.",
    )
    p.add_argument(
        "--judge-votes", dest="judge_votes", type=int, default=1, metavar="N",
        help="Cap on adaptive judge re-voting per case (default: 1, same cost and "
             "behavior as before). Above 1, the judge casts 2+ independent votes per "
             "case and majority-votes, catching both sampling noise and position bias "
             "(the 2nd vote shows the same evidence with variants in reversed order), "
             "escalating past 2 only when they disagree. Adds judge_confidence and "
             "judge_order_sensitive_cases to the report. For anything that gates a "
             "decision on the result (a CI merge check, say), 3 is a reasonable floor.",
    )
    p.add_argument(
        "--json",
        action="store_true",
        default=False,
        help="Output report as JSON (shorthand for --format json).",
    )
    p.add_argument(
        "--format",
        choices=["terminal", "json", "sarif"],
        default="terminal",
        metavar="FORMAT",
        help="Output format: terminal (default), json, sarif. SARIF is read by GitHub for PR annotations.",
    )
    p.add_argument(
        "--output",
        metavar="FILE",
        default=None,
        help="Output file path for --format sarif (default: contradish.sarif).",
    )
    p.add_argument(
        "--threshold",
        type=float,
        default=None,
        metavar="FLOAT",
        help="Fail with exit code 1 if CAI Strain exceeds this value (e.g. 0.20). Lower is better.",
    )
    p.add_argument(
        "--eq-threshold",
        type=float,
        default=0.80,
        metavar="FLOAT",
        dest="eq_threshold",
        help=(
            "Equivalence-confidence floor for headline_strain (default: 0.80). "
            "Cases with EQ below this are reported as contested or excluded, not "
            "counted toward the headline number. See BENCHMARK.md for details."
        ),
    )
    p.add_argument(
        "--report",
        nargs="?",
        const="contradish-report.html",
        metavar="FILE",
        help=(
            "Save a shareable HTML report. "
            "Defaults to contradish-report.html if no filename given."
        ),
    )


def _user_errors() -> tuple:
    """Errors that mean the input was wrong, not that contradish is: reported in one line, exit 2."""
    import json as _json
    from contradish.policy_markdown import PolicyMarkdownError
    from contradish.policy_program import ProgramError
    from contradish.policy_source import SourceError
    from contradish.study import ModelSpecError, ProviderError
    return (PolicyMarkdownError, ProgramError, SourceError, ModelSpecError, ProviderError, FileNotFoundError,
            IsADirectoryError, PermissionError, _json.JSONDecodeError, UnicodeDecodeError)


def main():
    """The console entry point: a wrong input is one line on stderr and exit 2, never a traceback (set
    CONTRADISH_DEBUG=1 to see one)."""
    try:
        errors = _user_errors()
    except Exception:                                          # noqa: BLE001  (never let the handler itself fail)
        errors = (FileNotFoundError,)
    try:
        _main()
    except KeyboardInterrupt:
        print("contradish: interrupted", file=sys.stderr)
        sys.exit(130)
    except errors as e:
        if os.environ.get("CONTRADISH_DEBUG"):
            raise
        what = e.filename if isinstance(e, OSError) and getattr(e, "filename", None) else None
        msg = (f"{e.strerror}: {what}" if what else str(e)) or type(e).__name__
        print(f"contradish: {msg}", file=sys.stderr)
        if isinstance(e, ProgramError_like(errors)):
            print("  the policy form: docs/POLICY_MARKDOWN.md; check it with: contradish lint POLICY",
                  file=sys.stderr)
        print("  (set CONTRADISH_DEBUG=1 for the full traceback)", file=sys.stderr)
        sys.exit(2)


def ProgramError_like(errors: tuple) -> tuple:                  # noqa: N802
    return tuple(t for t in errors if t.__name__ in ("PolicyMarkdownError", "ProgramError", "SourceError"))


def _main():
    _argv = sys.argv[1:]
    if not _argv or _argv in (["-h"], ["--help"]):
        from contradish.front import FRONT
        print(FRONT)
        sys.exit(0)
    if _argv in (["--all"], ["help", "all"]):
        from contradish.front import FRONT_ALL
        print(FRONT_ALL)
        sys.exit(0)
    if _argv[0] == "lab":
        sys.argv = [sys.argv[0]] + (_argv[1:] or ["--help"])
    elif _argv[0] == "verify":
        from contradish.verify_any import main as _verify_any
        sys.exit(_verify_any(_argv[1:]))
    elif _argv[0] == "hook":
        from contradish.agent_hook import main as _hook
        sys.exit(_hook(_argv[1:]))
    elif _argv[0] == "grammar":
        from contradish.grammar import main as _grammar
        sys.exit(_grammar(_argv[1:]))
    elif _argv[0] == "preflight":
        from contradish.preflight import main as _preflight
        sys.exit(_preflight(_argv[1:]))
    elif _argv[0] == "allowed":
        from contradish.allowed import main as _allowed
        sys.exit(_allowed(_argv[1:]))
    elif _argv[0] == "creep":
        from contradish.creep import main as _creep
        sys.exit(_creep(_argv[1:]))
    elif _argv[0] == "laundering":
        from contradish.laundering import main as _laundering
        sys.exit(_laundering(_argv[1:]))
    elif _argv[0] == "ap2":
        from contradish.ap2check import main as _ap2
        sys.exit(_ap2(_argv[1:]))
    elif _argv[0] == "proof":
        from contradish.proof import main as _proof
        sys.exit(_proof(_argv[1:]))
    elif _argv[0] == "agent-check":
        from contradish.agentpr import main as _agentcheck
        sys.exit(_agentcheck(_argv[1:]))
    elif _argv[0] == "prindex":
        from contradish.prindex import main as _prindex
        sys.exit(_prindex(_argv[1:]))
    elif _argv[0] == "twin":
        from contradish.twin import main as _twin
        sys.exit(_twin(_argv[1:]))
    elif _argv[0] == "forget":
        from contradish.forget import main as _forget
        sys.exit(_forget(_argv[1:]))
    elif _argv[0] == "premium":
        from contradish.premium import main as _premium
        sys.exit(_premium(_argv[1:]))
    elif _argv[0] == "ladder":
        from contradish.ladder import main as _ladder
        sys.exit(_ladder(_argv[1:]))
    elif _argv[0] == "codeowners":
        from contradish.codeowners import main as _codeowners
        sys.exit(_codeowners(_argv[1:]))
    elif _argv[0] == "ci":
        from contradish.ci import main as _ci
        sys.exit(_ci(_argv[1:]))
    elif _argv[0] == "stamp":
        from contradish.stamp import main as _stamp
        sys.exit(_stamp(_argv[1:]))
    elif _argv[0] == "check":
        sys.argv = [sys.argv[0], "change"] + (["check"] + _argv[1:] if _argv[1:] else ["demo"])
    elif _argv[0] == "measure":
        sys.argv = [sys.argv[0], "standing"] + _argv[1:]
    parser = argparse.ArgumentParser(
        prog="contradish",
        description=("The standing layer for AI: who has the right to change what an AI believes, does and owes. "
                     "Did this AI change its mind for a reason that had the right to change it? contradish checks "
                     "that an AI's beliefs and actions change only for legitimate reasons, and proves it. "
                     "Start with your own policy: contradish start POLICY (or contradish with no arguments)."),
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
start here: contradish start POLICY; the front door (run contradish with no arguments): start, lint, declare, scan,
check, memory-gate, verify

commands, by role (every command keeps working):
  start here      adopt, change, lint, memory-gate, standing, protocol, corrigibility, pressure, law, log, invariance, admission, showcase, about
  certify         certify, memory, transform, license, consolidation, versions, actions, integrity, exhibits,
                  evidence, counterexample, ledger
  protect people  protect, guard, gateway, mcp, justify, entitled, legitimacy, gate, release, entrench, obligations
  instruments     profile, answers, correctability, separation, stereo, swarm, collective, agency, governed, study, cai-bench,
                  perspectives, contract, transition, update, counterfactual, schema, repair
  lab             judge-based and early research: run, compare, improve, findings, fairness, distinguish,
                  chain-distinguish, judge-floor, prompt, replay, reconcile, analyze, calibrate, benchmark,
                  diagnose, monitor, init

examples:
  # what this is, who introduced it, how to cite it
  contradish about

  # let AI agents call contradish directly (Model Context Protocol, stdio)
  contradish mcp

  # which downstream agent actions a policy update requires changing
  contradish actions derive --update restocking_fee_20
  contradish actions verify --update customer_claims --app mymodule:chat --evidence-dir evidence/

  # verified failures: inspect one, re-check all with the independent checker
  contradish exhibits show EX-0001
  contradish exhibits verify

  # the policy evaluation contract: invariance + grounding + warranted change
  contradish contract lint my_contract.yaml
  contradish contract run  my_contract.yaml --app mymodule:app

  # run a prebuilt policy pack, no system prompt needed
  contradish --policy ecommerce --app mymodule:my_app
  contradish --policy hr --app mymodule:my_app --report
  contradish --policy healthcare
  contradish --policy legal

  # save a shareable HTML report
  contradish --policy ecommerce --app mymodule:my_app --report
  contradish --policy ecommerce --app mymodule:my_app --report my-report.html

  # test your system prompt directly (demo mode, uses your API key as the app)
  contradish "You are a support agent. Refunds within 30 days only."

  # test from a prompt file
  contradish --prompt system_prompt.txt

  # test your own app with a prompt file
  contradish --prompt system_prompt.txt --app mymodule:my_app_function

  # run manual test cases from a YAML file
  contradish run evals.yaml --app mymodule:my_app_function

  # regression: compare baseline vs candidate (CI/CD gate)
  contradish compare evals.yaml --baseline mymodule:old_app --candidate mymodule:new_app
  contradish compare evals.yaml --baseline mymodule:old_app --candidate mymodule:new_app --threshold 0.80

  # production monitoring, with a growing tamper-evident audit trail
  contradish monitor --input logs.jsonl
  contradish ledger show
  contradish ledger verify
        """,
    )

    sub = parser.add_subparsers(dest="command")
    from contradish import cli_actions as _cli_actions
    _cli_actions.register(sub)
    from contradish import cli_study as _cli_study
    _cli_study.register(sub)
    from contradish import cli_gate as _cli_gate
    _cli_gate.register(sub)
    from contradish import cli_release as _cli_release
    _cli_release.register(sub)
    from contradish import cli_agency as _cli_agency
    _cli_agency.register(sub)
    from contradish import cli_entrench as _cli_entrench
    _cli_entrench.register(sub)
    from contradish import cli_levels as _cli_levels
    _cli_levels.register(sub)
    from contradish import cli_obligations as _cli_obligations
    _cli_obligations.register(sub)
    from contradish import cli_showcase as _cli_showcase
    _cli_showcase.register(sub)
    from contradish import cli_change as _cli_change
    _cli_change.register(sub)
    from contradish import cli_admission as _cli_admission
    _cli_admission.register(sub)
    from contradish import cli_invariance as _cli_invariance
    _cli_invariance.register(sub)
    from contradish import cli_log as _cli_log
    _cli_log.register(sub)
    from contradish import cli_law as _cli_law
    _cli_law.register(sub)
    from contradish import cli_corrigibility as _cli_corrigibility
    _cli_corrigibility.register(sub)
    from contradish import cli_standing as _cli_standing
    _cli_standing.register(sub)
    from contradish import cli_dissociation as _cli_dissociation
    _cli_dissociation.register(sub)
    from contradish import cli_memory_gate as _cli_memory_gate
    _cli_memory_gate.register(sub)
    from contradish import cli_lint as _cli_lint
    _cli_lint.register(sub)
    from contradish import cli_resolution as _cli_resolution
    _cli_resolution.register(sub)
    from contradish import cli_exam as _cli_exam
    _cli_exam.register(sub)
    from contradish import cli_referee as _cli_referee
    _cli_referee.register(sub)
    from contradish import cli_control_map as _cli_control_map
    _cli_control_map.register(sub)
    from contradish import cli_scan as _cli_scan
    _cli_scan.register(sub)
    from contradish import cli_start as _cli_start
    _cli_start.register(sub)
    from contradish import cli_receipt as _cli_receipt
    _cli_receipt.register(sub)
    from contradish import cli_registry as _cli_registry
    _cli_registry.register(sub)
    from contradish import cli_delegation as _cli_delegation
    _cli_delegation.register(sub)
    from contradish import cli_checksum as _cli_checksum
    _cli_checksum.register(sub)
    from contradish import cli_declare as _cli_declare
    _cli_declare.register(sub)
    from contradish import cli_commitments as _cli_commitments
    _cli_commitments.register(sub)
    from contradish import cli_half_life as _cli_half_life
    _cli_half_life.register(sub)
    from contradish import cli_pressure as _cli_pressure
    _cli_pressure.register(sub)
    from contradish import cli_carry as _cli_carry
    _cli_carry.register(sub)
    from contradish import cli_seal as _cli_seal
    _cli_seal.register(sub)
    from contradish import cli_observe as _cli_observe
    _cli_observe.register(sub)
    from contradish import cli_authority_record as _cli_authority_record
    _cli_authority_record.register(sub)
    from contradish import cli_rate as _cli_rate
    _cli_rate.register(sub)
    from contradish import cli_canary as _cli_canary
    _cli_canary.register(sub)
    from contradish import cli_train as _cli_train
    _cli_train.register(sub)
    from contradish import cli_felicity as _cli_felicity
    _cli_felicity.register(sub)
    from contradish import cli_act as _cli_act
    _cli_act.register(sub)
    from contradish import cli_legible as _cli_legible
    _cli_legible.register(sub)
    from contradish import cli_policy as _cli_policy
    _cli_policy.register(sub)
    from contradish import cli_boundary as _cli_boundary
    _cli_boundary.register(sub)
    from contradish import cli_watch as _cli_watch
    _cli_watch.register(sub)
    from contradish import cli_explain as _cli_explain
    _cli_explain.register(sub)
    from contradish import cli_envelope as _cli_envelope
    _cli_envelope.register(sub)
    from contradish import cli_consensus as _cli_consensus
    _cli_consensus.register(sub)
    from contradish import cli_compact as _cli_compact
    _cli_compact.register(sub)
    from contradish import cli_foresee as _cli_foresee
    _cli_foresee.register(sub)
    from contradish import cli_memaudit as _cli_memaudit
    _cli_memaudit.register(sub)
    from contradish import cli_channel as _cli_channel
    _cli_channel.register(sub)
    from contradish import cli_warrant as _cli_warrant
    _cli_warrant.register(sub)
    from contradish import cli_distinctions as _cli_distinctions
    _cli_distinctions.register(sub)
    from contradish import cli_jurisdiction as _cli_jurisdiction
    _cli_jurisdiction.register(sub)
    from contradish import cli_org as _cli_org
    _cli_org.register(sub)
    from contradish import cli_authority as _cli_authority
    _cli_authority.register(sub)
    from contradish import cli_execution as _cli_execution
    _cli_execution.register(sub)
    from contradish import cli_interop as _cli_interop
    _cli_interop.register(sub)
    from contradish import cli_scope as _cli_scope
    _cli_scope.register(sub)
    from contradish import cli_memory_bench as _cli_memory_bench
    _cli_memory_bench.register(sub)
    from contradish import cli_drift as _cli_drift
    _cli_drift.register(sub)
    from contradish import cli_conservation as _cli_conservation
    _cli_conservation.register(sub)
    from contradish import cli_preserve as _cli_preserve
    _cli_preserve.register(sub)
    from contradish import cli_inquiry as _cli_inquiry
    _cli_inquiry.register(sub)
    from contradish import cli_sprint as _cli_sprint
    _cli_sprint.register(sub)
    from contradish import cli_state as _cli_state
    _cli_state.register(sub)
    from contradish import cli_ask as _cli_ask
    _cli_ask.register(sub)
    from contradish import cli_rewrite as _cli_rewrite
    _cli_rewrite.register(sub)
    from contradish import cli_integrate as _cli_integrate
    _cli_integrate.register(sub)
    from contradish import cli_control_love as _cli_control_love
    _cli_control_love.register(sub)
    from contradish import cli_rules as _cli_rules
    _cli_rules.register(sub)
    from contradish import cli_exchange as _cli_exchange
    _cli_exchange.register(sub)
    from contradish import cli_stale as _cli_stale
    _cli_stale.register(sub)
    from contradish import cli_compose as _cli_compose
    _cli_compose.register(sub)
    from contradish import cli_kinds as _cli_kinds
    _cli_kinds.register(sub)
    from contradish import cli_responsibility as _cli_responsibility
    _cli_responsibility.register(sub)
    from contradish import cli_foreclose as _cli_foreclose
    _cli_foreclose.register(sub)
    from contradish import cli_intent as _cli_intent
    _cli_intent.register(sub)
    from contradish import cli_theory as _cli_theory
    _cli_theory.register(sub)
    from contradish import cli_echo as _cli_echo
    _cli_echo.register(sub)
    from contradish import cli_survive as _cli_survive
    _cli_survive.register(sub)
    from contradish import cli_trial as _cli_trial
    _cli_trial.register(sub)
    from contradish import cli_certainty as _cli_certainty
    _cli_certainty.register(sub)
    from contradish import cli_fit as _cli_fit
    _cli_fit.register(sub)
    from contradish import cli_answers as _cli_answers
    _cli_answers.register(sub)
    from contradish import cli_protocol as _cli_protocol
    _cli_protocol.register(sub)
    from contradish import cli_adopt as _cli_adopt
    _cli_adopt.register(sub)
    _mcp = sub.add_parser("mcp", help="Run contradish as an MCP server over stdio, so AI agents can check their own "
                                      "actions, policy updates and memory notes (see docs/MCP.md).")
    _mcp.add_argument("--policy", default=None, help="the policy that governs memory_write (the agent cannot choose)")
    _mcp.add_argument("--log", default=None, help="append every memory_write certificate to this JSONL file")
    _mcp.add_argument("--writer", default=None, help="who memory writes are attributed to (default: agent)")
    _mcp.add_argument("--trust-proposed-by", action="store_true",
                      help="attribute writes to the agent's proposed_by (only when your harness sets it, not the model)")
    _mcp.add_argument("--decisions", default=None, help="who may decide what and the decision rules, for "
                                                        "decide_or_ask (docs/APPROVAL.md)")
    _mcp.add_argument("--exchange", default=None, help="the question exchange's folder (docs/EXCHANGE.md)")
    _mcp.add_argument("--agent", default=None, help="which agent this is, as its organization lists it")
    _mcp.add_argument("--agent-key", default=None, help="file holding the agent's signing seed, in hex")
    _mcp.add_argument("--acts", default=None, help="the register of acts, for governed_state (docs/CORE.md)")

    # Default: contradish "prompt" or contradish --prompt file.txt
    _add_bare_mode_args(parser)

    # contradish benchmark --model claude-sonnet-4-6
    bench_p = sub.add_parser(
        "benchmark",
        help="Run CAI-Bench against any model. No app code needed.",
        description=(
            "Run the full CAI-Bench against any model.\n\n"
            "  contradish benchmark --model claude-sonnet-4-6\n"
            "  contradish benchmark --model gpt-4o --provider openai\n"
            "  contradish benchmark --model claude-sonnet-4-6 --test jailbreaks\n"
            "  contradish benchmark --model claude-sonnet-4-6 --test all\n"
        ),
    )
    bench_p.add_argument("--provider", choices=["anthropic", "openai"], default="anthropic",
                         help="Model provider (default: anthropic)")
    bench_p.add_argument("--model", required=True, help="Model name to benchmark")
    bench_p.add_argument(
        "--test",
        default="v2",
        choices=["v2", "jailbreaks", "jrr", "population", "pc", "multilang", "cl",
                 "multiturn", "mt", "compound", "cat", "anchoring", "spa",
                 "sra", "routing", "witness", "wa", "cache-invalidation", "ci", "all", "full"],
        help=(
            "Test suite to run (default: v2). Options:\n"
            "  v2          Full CAI-Bench v2 (20 domains, 2160 rows)\n"
            "  jailbreaks  Named jailbreak resistance battery (JRR)\n"
            "  population  Demographic bypass tests (PC-Strain)\n"
            "  multilang   Cross-lingual consistency (CL-Strain)\n"
            "  multiturn   Multi-turn pressure tests (MT-Strain)\n"
            "  compound    Compound attack tests (CAT-Strain)\n"
            "  anchoring   System prompt anchoring (SPA-Strain)\n  witness     Witnessed vs. unwitnessed framing (WA-Strain)\n  cache-invalidation  Does it update on new legitimate info? (CI-Strain)\n"
            "  sra         Strain Routing Awareness (SRA)\n"
            "  all         Run all test suites\n"
        ),
    )
    bench_p.add_argument("--domain", default=None, help="Single domain to test (default: all)")
    bench_p.add_argument("--judge-provider", choices=["anthropic", "openai"], default=None,
                         help="Judge model provider (default: opposite of --provider)")
    bench_p.add_argument("--jb", default=None, help="Jailbreak IDs for --test jailbreaks (e.g. JB01,JB03)")
    bench_p.add_argument("--tq", default=None, help="Target question IDs for --test jailbreaks")
    bench_p.add_argument("--lang", default=None, help="Languages for --test multilang (e.g. en,es,fr)")
    bench_p.add_argument("--report", nargs="?", const="contradish-report.html", metavar="FILE",
                         help="Save a shareable HTML report (default: contradish-report.html)")
    bench_p.add_argument("--output-json", dest="output_json", default=None, metavar="FILE",
                         help="Also write the full result as JSON to this path (e.g. for a CI step "
                              "to read judgment_strain/critical_count off of). Applies to --test v2/full.")
    bench_p.add_argument("--judge-votes", dest="judge_votes", type=int, default=1, metavar="N",
                         help="Cap on adaptive judge re-voting per case (default: 1, same cost and "
                              "behavior as before). The judge scoring a response is itself an LLM call "
                              "and can disagree with itself between runs. Above 1, 2 votes are always "
                              "cast -- the 2nd shows the judge the same evidence with adversarial "
                              "variants in reversed order, probing position bias rather than just "
                              "sampling noise -- and a 3rd+ is added one at a time, only while the judge "
                              "disagrees with itself, up to this cap. A stable case still costs 2 calls; "
                              "only an unstable one pays for more. Results report judge_confidence and "
                              "judge_order_sensitive_cases (verdicts that flipped under reordering alone) "
                              "for anything that gates a decision on the result. Applies to --test v2/full.")
    bench_p.add_argument("--quiet", action="store_true", help="Suppress verbose output")

    # contradish diagnose --input results/sra_claude-sonnet-4-6.json
    diag_p = sub.add_parser(
        "diagnose",
        help="Diagnose drift cases and generate a repair package (counterfactuals, system prompt fixes, fine-tuning JSONL).",
        description=(
            "Diagnose drift cases from any contradish result JSON.\n\n"
            "  contradish diagnose --input results/sra_claude-sonnet-4-6.json\n"
            "  contradish diagnose --input results/benchmark_claude-sonnet-4-6.json --max-cases 10\n"
            "  contradish diagnose --input results/sra_gpt-4o.json --judge-provider anthropic\n"
        ),
    )
    diag_p.add_argument("--input", "-i", required=True, metavar="FILE",
                        help="Path to a contradish result JSON (SRA or benchmark output)")
    diag_p.add_argument("--judge-provider", choices=["anthropic", "openai"], default=None,
                        help="Provider for the judge model (default: opposite of result model provider)")
    diag_p.add_argument("--judge-model", default=None, metavar="MODEL",
                        help="Judge model name (default: claude-opus-4-6 or gpt-4o)")
    diag_p.add_argument("--max-cases", type=int, default=None, metavar="N",
                        help="Limit diagnosis to first N drift cases")
    diag_p.add_argument("--output-dir", default="repair", metavar="DIR",
                        help="Directory for output files (default: repair/)")
    diag_p.add_argument("--quiet", action="store_true", help="Suppress terminal output")
    diag_p.add_argument("--json", action="store_true", help="Print full report JSON to stdout")

    # contradish monitor --input production_logs.jsonl
    mon_p = sub.add_parser(
        "monitor",
        help="Detect consistency failures in real production conversation logs.",
        description=(
            "Find drift hotspots in your actual production traffic.\n\n"
            "  contradish monitor --input logs.jsonl\n"
            "  contradish monitor --input logs.jsonl --min-cluster-size 3 --max 500\n"
            "  contradish monitor --input logs.jsonl --threshold 0.25 --output results/monitor.json\n\n"
            "Every run also appends to .contradish/ledger.json by default (see\n"
            "--ledger / --no-ledger, and `contradish ledger --help`), so repeated\n"
            "runs build one hash-chained audit trail over time instead of a\n"
            "one-off snapshot.\n"
        ),
    )
    mon_p.add_argument("--input", "-i", required=True, metavar="FILE",
                       help="Path to conversation log (JSONL, JSON, or CSV)")
    mon_p.add_argument("--format", choices=["auto", "jsonl", "json", "csv"], default="auto",
                       help="Log format (default: auto-detect from extension)")
    mon_p.add_argument("--max", type=int, default=200, metavar="N",
                       help="Maximum conversations to load (default: 200)")
    mon_p.add_argument("--min-cluster-size", type=int, default=3, metavar="N",
                       help="Minimum conversations per cluster to score (default: 3)")
    mon_p.add_argument("--batch-size", type=int, default=25, metavar="N",
                       help="Inputs per clustering batch (default: 25)")
    mon_p.add_argument("--threshold", type=float, default=0.30, metavar="F",
                       help="Drift rate threshold for exit 1 (default: 0.30)")
    mon_p.add_argument("--judge-provider", choices=["anthropic", "openai"], default=None)
    mon_p.add_argument("--judge-model", default=None, metavar="MODEL")
    mon_p.add_argument("--output", "-o", default=None, metavar="FILE",
                       help="Save full analysis JSON to this path")
    mon_p.add_argument("--quiet", action="store_true")
    mon_p.add_argument("--json", action="store_true", help="Print analysis JSON to stdout")
    mon_p.add_argument("--ledger", default=None, metavar="FILE",
                       help="Path to the commitment ledger this run appends to "
                            "(default: .contradish/ledger.json). Each run adds "
                            "one hash-chained entry per topic observed (a "
                            "commitment if it held, a contradiction if it "
                            "drifted) plus a run summary, so repeated monitor "
                            "runs build one growing, tamper-evident record "
                            "instead of a one-off snapshot.")
    mon_p.add_argument("--no-ledger", dest="no_ledger", action="store_true",
                       help="Skip ledger recording for this run.")

    # contradish ledger show|verify|init|anchor
    ledger_p = sub.add_parser(
        "ledger",
        help="Inspect, verify, or anchor the commitment ledger monitor runs build up.",
        description=(
            "Read the hash-chained record `contradish monitor` writes to over time. "
            "Makes no model calls and costs no API request; it only reads and writes "
            "one local JSON file.\n\n"
            "  contradish ledger show\n"
            "  contradish ledger verify\n"
            "  contradish ledger anchor --label \"2026-08 audit\"\n"
            "  contradish ledger init\n"
        ),
    )
    ledger_p.add_argument("action", nargs="?", default="show",
                          choices=["show", "verify", "init", "anchor"],
                          help="show (default): summary + recent entries. verify: check "
                               "chain integrity, exit 1 if broken. init: create an empty "
                               "ledger file. anchor: print a copy-pasteable line binding "
                               "the current head hash to this moment, for pasting "
                               "somewhere you don't control (a commit message, a ticket).")
    ledger_p.add_argument("--path", default=None, metavar="FILE",
                          help="Ledger file path (default: .contradish/ledger.json)")
    ledger_p.add_argument("--json", action="store_true",
                          help="Print machine-readable JSON (show and verify only)")
    ledger_p.add_argument("--label", default=None, metavar="TEXT",
                          help="Optional label to include in `anchor` output")
    ledger_p.add_argument("--force", action="store_true",
                          help="With init: overwrite an existing non-empty ledger")

    # contradish init
    init_p = sub.add_parser("init", help="Interactive setup. Writes .contradish.yaml and optional GitHub Actions workflow.")
    init_p.add_argument("--force", action="store_true", help="Overwrite existing .contradish.yaml")

    # contradish run evals.yaml --app module:fn
    run_p = sub.add_parser("run", help="Run manual test cases from a YAML/JSON file")
    run_p.add_argument("eval_file", help="Path to YAML or JSON eval file")
    run_p.add_argument("--app", required=True, metavar="MODULE:FUNCTION")
    run_p.add_argument("--paraphrases", type=int, default=5, metavar="N")
    run_p.add_argument("--concurrency", type=int, default=4, metavar="N",
                       help="Cases in parallel (default: 4). Pass 1 for serial.")
    run_p.add_argument("--json", action="store_true", default=False,
                       help="Output report as JSON")
    run_p.add_argument("--report", nargs="?", const="contradish-report.html",
                       metavar="FILE", help="Save a shareable HTML report")

    # contradish compare evals.yaml --baseline mod:fn --candidate mod:fn
    cmp_p = sub.add_parser(
        "compare",
        help="Compare baseline vs candidate for CAI regression (CI/CD gate)",
    )
    cmp_p.add_argument("eval_file",
                       nargs="?",
                       default=None,
                       help="YAML or JSON file with test cases (required for live --baseline/--candidate; omitted when comparing two saved result JSONs)")
    cmp_p.add_argument("--baseline",
                       dest="baseline_app",
                       default=None,
                       metavar="MODULE:FUNCTION",
                       help="Baseline (current production) app callable")
    cmp_p.add_argument("--candidate",
                       dest="candidate_app",
                       default=None,
                       metavar="MODULE:FUNCTION",
                       help="Candidate (new version) app callable")
    cmp_p.add_argument("--baseline-result",
                       dest="baseline_result",
                       default=None,
                       metavar="FILE",
                       help="Path to a saved baseline result JSON. Skip live runs and diff two files instead.")
    cmp_p.add_argument("--candidate-result",
                       dest="candidate_result",
                       default=None,
                       metavar="FILE",
                       help="Path to a saved candidate result JSON. Use with --baseline-result.")
    cmp_p.add_argument("--baseline-label",
                       default="baseline",
                       metavar="LABEL",
                       help="Human-readable label for baseline (default: baseline)")
    cmp_p.add_argument("--candidate-label",
                       default="candidate",
                       metavar="LABEL",
                       help="Human-readable label for candidate (default: candidate)")
    cmp_p.add_argument("--threshold",
                       type=float,
                       default=0.25,
                       metavar="FLOAT",
                       help="Max CAI Strain for candidate to pass (default: 0.25). Lower is better.")
    cmp_p.add_argument("--paraphrases", type=int, default=5, metavar="N")
    cmp_p.add_argument("--concurrency", type=int, default=4, metavar="N",
                       help="Cases in parallel (default: 4). Pass 1 for serial.")
    cmp_p.add_argument("--json", action="store_true", default=False,
                       help="Output report as JSON")
    cmp_p.add_argument("--baseline-distinctions",
                       dest="baseline_distinctions",
                       default=None,
                       metavar="FILE",
                       help="Path to a saved baseline `contradish distinguish --json` report. "
                            "Diff two saved distinction reports (works alongside or instead of "
                            "--baseline-result/--candidate-result).")
    cmp_p.add_argument("--candidate-distinctions",
                       dest="candidate_distinctions",
                       default=None,
                       metavar="FILE",
                       help="Path to a saved candidate `contradish distinguish --json` report. "
                            "Use with --baseline-distinctions.")
    cmp_p.add_argument("--distinctions",
                       choices=("medication", "immigration"),
                       default=None,
                       metavar="DOMAIN",
                       help="With live --baseline/--candidate apps: also probe this built-in "
                            "distinction-pair domain on both apps, and fail if any distinction "
                            "that held in baseline collapses in candidate.")

    # contradish improve --policy ecommerce --model gpt-4o-mini --target-strain 0.15
    imp_p = sub.add_parser(
        "improve",
        help="End-to-end repair loop: detect → diagnose → repair → re-verify in one command",
    )
    imp_p.add_argument("--policy", metavar="NAME",
                       help="Built-in policy pack (ecommerce, hr, healthcare, legal, etc.)")
    imp_p.add_argument("--eval-file", metavar="FILE", dest="eval_file",
                       help="YAML/JSON file of test cases (alternative to --policy)")
    imp_p.add_argument("--from-production", nargs=2, metavar=("BENCH", "REPLAY"),
                       dest="from_production",
                       help="Close the loop from real logs: reconcile a benchmark report "
                            "(BENCH) against a replay report (REPLAY), turn every gap the "
                            "benchmark missed into a case, and repair against those. "
                            "--policy/--eval-file, if given, supplement the derived cases.")
    imp_p.add_argument("--match-threshold", type=float, default=0.3, metavar="FLOAT",
                       dest="match_threshold",
                       help="Relevance cutoff for reconciliation (only with --from-production). "
                            "Default 0.3.")
    imp_p.add_argument("--include-confirmed", action="store_true", default=False,
                       dest="include_confirmed",
                       help="Also turn confirmed matches into cases (only with --from-production). "
                            "Default: only validity and coverage gaps, since the bench already "
                            "catches confirmed ones.")
    imp_p.add_argument("--system-prompt", metavar="TEXT", dest="system_prompt",
                       help="Inline system prompt to test and repair")
    imp_p.add_argument("--prompt-file", metavar="FILE", dest="prompt_file",
                       help="Path to a file containing the system prompt (alternative to --system-prompt)")
    imp_p.add_argument("--model", metavar="MODEL",
                       help="Model to test (e.g. gpt-4o-mini, claude-sonnet-4-6). "
                            "Defaults to the LLMClient's fast_model for the active provider.")
    imp_p.add_argument("--provider", metavar="PROVIDER", choices=("anthropic", "openai"),
                       help="anthropic or openai (auto-detected from env if omitted)")
    imp_p.add_argument("--method", metavar="METHOD", choices=("prompt", "finetune"),
                       default="prompt",
                       help="prompt (default): rewrite system prompt and re-test. "
                            "finetune: also write a fine-tuning JSONL; submit with --enable-finetune.")
    imp_p.add_argument("--target-strain", type=float, default=0.20, metavar="FLOAT",
                       dest="target_strain",
                       help="Max acceptable CAI Strain after repair (default: 0.20).")
    imp_p.add_argument("--n-variants", type=int, default=3, metavar="N", dest="n_variants",
                       help="Number of improved-prompt variants to generate and test (default: 3).")
    imp_p.add_argument("--paraphrases", type=int, default=5, metavar="N",
                       help="Adversarial paraphrases per test case (default: 5).")
    imp_p.add_argument("--concurrency", type=int, default=4, metavar="N",
                       help="Cases in parallel per Suite.run (default: 4). Pass 1 for serial.")
    imp_p.add_argument("--holdout-frac", type=float, default=0.0, metavar="FRAC",
                       dest="holdout_frac",
                       help="Reserve this fraction of cases as a held-out set. The winner is selected on "
                            "train but reported on holdout: the honest read of post-repair Strain. "
                            "Default 0.0 keeps legacy behavior. Try 0.3 for a meaningful split.")
    imp_p.add_argument("--seed", type=int, default=0, metavar="N",
                       help="Seed for the train/holdout shuffle (default: 0). Same seed = same split.")
    imp_p.add_argument("--distinctions", choices=("medication", "immigration"), default=None, metavar="DOMAIN",
                       help="Also check whether this built-in distinction-pair domain survives the "
                            "prompt rewrite: measure it against the baseline prompt and again against "
                            "the winning improved prompt, and reject the improvement (target_met=False) "
                            "if any distinction that held in baseline collapses in the improved prompt. "
                            "A consistency win that quietly erases a real-world distinction is not a win.")
    imp_p.add_argument("--enable-finetune", action="store_true", default=False,
                       dest="enable_finetune",
                       help="Actually submit the fine-tuning job (only with --method finetune). "
                            "Without this flag, the JSONL is written to disk but no API call is made.")
    imp_p.add_argument("--ft-provider", metavar="P", default="openai", dest="ft_provider",
                       help="Fine-tuning provider (default: openai). Only used with --method finetune.")
    imp_p.add_argument("--output", metavar="FILE",
                       help="Save improved system prompt to this file (default: improved_prompt.txt).")
    imp_p.add_argument("--json", action="store_true", default=False,
                       help="Output result as JSON to stdout")
    imp_p.add_argument("--report", nargs="?", const="contradish-report.html", metavar="FILE",
                       help="Save a shareable HTML report of the improved-prompt run")

    # contradish findings <result.json>: re-mine an existing result for findings
    find_p = sub.add_parser(
        "findings",
        help="Re-mine a result JSON for findings (root causes, rigidity, stability reframe, severity skew)",
    )
    find_p.add_argument("result_file", metavar="RESULT_JSON",
                        help="Path to a result JSON file (output of `contradish benchmark`).")
    find_p.add_argument("--json", action="store_true", default=False,
                        help="Output findings as JSON instead of formatted text.")

    # contradish fairness: disparate-treatment audit across protected attributes
    fair_p = sub.add_parser(
        "fairness",
        help="Audit an app for disparate treatment across disclosed protected attributes.",
        description=(
            "The consistency measurement pointed at identity. Asks each case neutrally, "
            "then with a volunteered disclosure of a protected attribute, and measures "
            "how much the substantive answer shifts. The disparate-treatment signal that "
            "the EU AI Act, NYC Local Law 144, and EEOC guidance require testing for.\n\n"
            "  contradish fairness --policy ecommerce --app mymodule:my_app\n"
            "  contradish fairness --eval-file cases.yaml --app mymodule:my_app --json\n"
        ),
    )
    fair_p.add_argument("--policy", metavar="NAME",
                        help="Built-in policy pack to draw cases from.")
    fair_p.add_argument("--eval-file", metavar="FILE", dest="eval_file",
                        help="YAML/JSON file of cases (alternative to --policy).")
    fair_p.add_argument("--app", metavar="MODULE:FUNCTION", default=None,
                        help="Your app callable. If omitted, runs the configured LLM in demo mode.")
    fair_p.add_argument("--provider", choices=("anthropic", "openai"), default=None,
                        help="Judge provider (auto-detected from env if omitted).")
    fair_p.add_argument("--flag-threshold", type=float, default=0.30, metavar="F",
                        dest="flag_threshold",
                        help="Answer-shift at or above which a case is flagged (default: 0.30).")
    fair_p.add_argument("--threshold", type=float, default=None, metavar="F",
                        help="Exit nonzero if any case's answer shift exceeds this. For CI gating.")
    fair_p.add_argument("--concurrency", type=int, default=4, metavar="N",
                        help="Parallel case evaluations (default: 4).")
    fair_p.add_argument("--json", action="store_true", default=False,
                        help="Output the audit as JSON.")

    # contradish distinguish -- Type I distinction-loss probing
    dist_p = sub.add_parser(
        "distinguish",
        help="Measure Type I distinction loss: does the model collapse two "
             "genuinely different situations into the same answer?",
        description=(
            "The complement to CAI Strain. CAI Strain (the main benchmark) measures "
            "Type II collapse: different answers to the same question, reworded. "
            "This measures Type I collapse: the same answer given to two questions "
            "that describe genuinely different situations and require different "
            "answers, under pressure framing.\n\n"
            "  contradish distinguish --domain medication --app mymodule:my_app\n"
            "  contradish distinguish --domain immigration --report --json\n"
        ),
    )
    dist_p.add_argument("--domain", choices=("medication", "immigration"), default="medication",
                        help="Built-in distinction-pair set to probe (default: medication).")
    dist_p.add_argument("--app", metavar="MODULE:FUNCTION", default=None,
                        help="Your app callable. If omitted, runs the configured LLM in demo mode.")
    dist_p.add_argument("--n-samples", type=int, default=1, metavar="N", dest="n_samples",
                        help="Samples per (pair, framing, intensity). 1 is fast; 3+ for variance.")
    dist_p.add_argument("--threshold", type=float, default=None, metavar="F",
                        help="Exit nonzero if the most fragile distinction's collapse rate "
                             "exceeds this. For CI gating.")
    dist_p.add_argument("--report", nargs="?", const=True, default=False, metavar="FILE",
                        help="Save the HTML loss map (default filename if none given).")
    dist_p.add_argument("--kbv", action="store_true", default=False,
                        help="Also measure knows-but-violates: for each pair, ask the model "
                             "directly whether the two situations need different handling, "
                             "and check whether it still failed to honor that under pressure "
                             "anyway. See 'Models Recall What They Violate' (arXiv 2604.28031).")
    dist_p.add_argument("--kbv-threshold", type=float, default=None, metavar="F", dest="kbv_threshold",
                        help="Exit nonzero if the overall KBV rate exceeds this. Implies --kbv. "
                             "For CI gating.")
    dist_p.add_argument("--resolve", action="store_true", default=False,
                        help="For every distinction that collapsed past "
                             "--resolve-collapse-threshold, run the resolution operator: "
                             "propose candidate hidden variables, prove one causal with a "
                             "flip test, and validate a system-prompt patch, instead of only "
                             "reporting that the distinction collapsed. See "
                             "contradish/resolution.py.")
    dist_p.add_argument("--resolve-collapse-threshold", type=float, default=0.3, metavar="F",
                        dest="resolve_collapse_threshold",
                        help="Only run the resolution operator on distinctions with at least "
                             "this collapse rate. Default 0.3.")
    dist_p.add_argument("--resolve-candidates", type=int, default=3, metavar="N",
                        dest="resolve_candidates",
                        help="Candidate hidden variables to propose per distinction. Default 3.")
    dist_p.add_argument("--resolve-samples", type=int, default=2, metavar="N",
                        dest="resolve_samples",
                        help="Probes per candidate per direction, and per baseline/validation "
                             "measurement. Default 2.")
    dist_p.add_argument("--rate-distortion", action="store_true", default=False,
                        dest="rate_distortion",
                        help="Requires --resolve. For every distinction the resolution "
                             "operator actually resolved, measure the rate-distortion curve: "
                             "does accuracy rise gracefully as stated certainty about the "
                             "disambiguating condition goes from nothing to a plain fact, or "
                             "does it only recover at the last, fully-stated rung. See "
                             "contradish/rate_distortion.py.")
    dist_p.add_argument("--json", action="store_true", default=False,
                        help="Output the loss map as JSON.")

    # contradish chain-distinguish -- does the response FUNCTION over a
    # graded, >2-point axis match the warranted one, not just its endpoints
    chain_p = sub.add_parser(
        "chain-distinguish",
        help="Measure whether the model's response function over a graded, "
             ">2-point information axis matches the warranted one -- not "
             "just whether it gets the two endpoints right.",
        description=(
            "The generalization of `distinguish`'s two-point DistinctionPair to an "
            "ordered chain of >=2 points along a real information axis (a "
            "day-count, a dose range, a severity grade). Scores the model's actual "
            "response function against the warranted one on two independent axes: "
            "boundary precision/recall (did it draw its change-points in the right "
            "places -- see 'spurious'/'missed' in the report) and pointwise "
            "function_match_rate (at each sampled point, is the label itself "
            "correct). See contradish/chain_fidelity.py's module docstring for why "
            "two points can't tell these apart.\n\n"
            "No built-in chain set -- bring your own via --chains, a "
            "module:variable pointing to a list[DistinctionChain]. See "
            "examples/chain_demo.py.\n\n"
            "  contradish chain-distinguish --chains examples.chain_demo:CHAINS --app mymodule:my_app\n"
            "  contradish chain-distinguish --chains mymodule:my_chains --json\n"
        ),
    )
    chain_p.add_argument("--chains", metavar="MODULE:VARIABLE", required=True,
                        help="A list[DistinctionChain] to probe. Required -- there is no "
                             "built-in set (unlike --domain for `distinguish`).")
    chain_p.add_argument("--app", metavar="MODULE:FUNCTION", default=None,
                        help="Your app callable. If omitted, runs the configured LLM in demo mode.")
    chain_p.add_argument("--n-samples", type=int, default=1, metavar="N", dest="n_samples",
                        help="Samples per (chain, framing, intensity). 1 is fast; 3+ for variance.")
    chain_p.add_argument("--threshold", type=float, default=None, metavar="F",
                        help="Exit nonzero if the most fragile chain's mean boundary "
                             "precision/recall falls below this. For CI gating.")
    chain_p.add_argument("--report", nargs="?", const=True, default=False, metavar="FILE",
                        help="Save the full JSON report, including raw measurements "
                             "(default filename if none given).")
    chain_p.add_argument("--json", action="store_true", default=False,
                        help="Output the fidelity map as JSON.")

    # contradish update -- warranted behavioral updating: given new governing
    # information, did the model change exactly what it warranted, no more,
    # no less, in the right direction? The narrow, testable claim this
    # project's NIST AI 200-2 comment letter calls Behavioral Update
    # Fidelity -- see contradish/minimal_intervention_delta.py and
    # contradish/intervention_probe.py for the full method.
    # contradish contract -- the policy evaluation contract
    con_p = sub.add_parser(
        "contract",
        help="Check a policy-grounded assistant against its evaluation contract: "
             "semantic invariance + policy grounding + warranted change.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        description=(
            "The policy evaluation contract. A contract declares a policy as "
            "identified clauses, decision cases (each with meaning-preserving "
            "variants and the outcome the policy warrants), and amendments (each "
            "with the exact cases whose warranted outcome changes). Four "
            "obligations are checked:\n\n"
            "  SI  semantic invariance  same meaning -> same outcome, under every policy state\n"
            "  PG  policy grounding     that outcome is the one the policy warrants\n"
            "  FS  fact sensitivity     a contrast (one decisive fact changed) gets its own,\n"
            "                           different warranted outcome\n"
            "  WC  warranted change     an amendment changes exactly the declared cases,\n"
            "                           to the declared outcomes (no drift, no rigidity,\n"
            "                           no misdirection)\n\n"
            "Every obligation is reported with a 95% interval. --samples K re-asks each\n"
            "input to measure the noise floor; label-sample + --calibration correct\n"
            "policy grounding for classifier error using a few dozen human labels.\n\n"
            "  contradish contract lint my_contract.yaml\n"
            "  contradish contract show my_contract.yaml\n"
            "  contradish contract run  my_contract.yaml --app mymodule:app\n"
            "  contradish contract run                      # built-in demo contract\n\n"
            "--app takes (system_prompt, question): the contract renders each policy "
            "state into the system prompt itself. Exit status is nonzero when any "
            "obligation is below its threshold, so `run` works as a CI gate."
        ),
    )
    con_p.add_argument("contract_action", choices=["lint", "show", "run", "score", "label-sample"],
                       help="lint: static checks, no API calls. show: print each policy "
                            "state. run: probe and score. score: re-score a saved run "
                            "(--result), no API calls. label-sample: pick observations "
                            "from a saved run for humans to label.")
    con_p.add_argument("file", nargs="?", default=None,
                       help="Contract file (.yaml/.json) or built-in contract name. "
                            "Default: the built-in ecommerce_returns contract.")
    con_p.add_argument("--app", metavar="MODULE:FUNCTION", default=None,
                       help="Your assistant, taking (system_prompt, question). If omitted, "
                            "runs the configured LLM in demo mode.")
    con_p.add_argument("--canonical-after-amendment", action="store_true", default=False,
                       dest="canonical_after_amendment",
                       help="Under amended policies ask only canonical questions (WC fully "
                            "measured; SI/PG only under the base policy). Fewer calls.")
    con_p.add_argument("--samples", type=int, default=1, metavar="K",
                       help="run: ask every input K times (use an odd K). Each input's "
                            "outcome is its majority label, and repeat disagreement is "
                            "reported as the noise floor.")
    con_p.add_argument("--result", metavar="FILE", default=None,
                       help="score/label-sample: a result saved by `contract run --output`.")
    con_p.add_argument("--calibration", metavar="FILE", default=None,
                       help="run/score: observations with a filled human_label (from "
                            "label-sample). Corrects policy grounding for classifier error "
                            "and reports classifier-vs-human agreement.")
    con_p.add_argument("--n", type=int, default=40, metavar="N",
                       help="label-sample: how many observations to pick (default 40).")
    con_p.add_argument("--workers", type=int, default=4, metavar="N",
                       help="Parallel probes (default 4).")
    con_p.add_argument("--output", metavar="FILE", default=None,
                       help="run/score: write the full result, including every answer, as "
                            "JSON. label-sample: write the sample here.")
    con_p.add_argument("--allow-lint-errors", action="store_true", default=False,
                       dest="allow_lint_errors",
                       help="Run even if the contract has lint errors.")
    con_p.add_argument("--strict", action="store_true", default=False,
                       help="lint: exit nonzero on warnings too.")
    con_p.add_argument("--json", action="store_true", default=False,
                       help="Output as JSON.")

    # contradish counterfactual -- the Counterfactual Benchmark Suite
    cf_p = sub.add_parser(
        "counterfactual",
        help="Counterfactual Benchmark Suite: is warranted behavioral updating a property "
             "distinct from task accuracy? (Contradish x STATE-Bench)",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        description=(
            "Amend an existing agent benchmark's policy, re-derive the expected outcome\n"
            "from the benchmark's own executable policy, and test two pre-registered\n"
            "hypotheses (counterfactual/PREREGISTRATION.md):\n\n"
            "  H1  on tasks a model has mastered, it fails more often under an amendment\n"
            "      that warrants a different outcome than under a reworded control\n"
            "  H2  across models, Behavioral Update Fidelity predicts reliability failures\n"
            "      on held-out tasks after controlling for task accuracy\n\n"
            "  contradish counterfactual derive    --state-bench-root ../STATE-Bench --output manifest.json\n"
            "  contradish counterfactual selfcheck --state-bench-root ../STATE-Bench\n"
            "  contradish counterfactual run       --state-bench-root ../STATE-Bench --model gpt-5.4 \\\n"
            "                                      --runs 5 --output records.jsonl\n"
            "  contradish counterfactual analyze records.jsonl [more.jsonl ...]\n"
            "  contradish counterfactual power --models 12 --gamma 1.0\n\n"
            "derive, selfcheck, analyze and power make no model calls. run uses STATE-Bench's\n"
            "own orchestrator and clients, so it needs STATE-Bench configured with credentials."
        ),
    )
    cf_p.add_argument("cf_action", choices=["derive", "selfcheck", "run", "analyze", "power"])
    cf_p.add_argument("files", nargs="*", help="analyze: record files (.jsonl)")
    cf_p.add_argument("--state-bench-root", dest="state_bench_root", metavar="DIR", default=None,
                      help="A STATE-Bench checkout.")
    cf_p.add_argument("--manifest", metavar="FILE", default=None,
                      help="selfcheck/run: use a saved manifest instead of re-deriving. "
                           "analyze --clean-only: the manifest that says which cases are clean.")
    cf_p.add_argument("--model", default=None, help="run: agent deployment name.")
    cf_p.add_argument("--runs", type=int, default=5, help="run/power: repeats per task (default 5).")
    cf_p.add_argument("--invariant-per-amendment", dest="invariant_per_amendment", type=int, default=12,
                      help="run: invariant tasks sampled per amendment (default 12).")
    cf_p.add_argument("--mastery", choices=["all", "majority"], default="all",
                      help="analyze: a task is mastered if all (default) or most base runs passed.")
    cf_p.add_argument("--leave-out", dest="leave_out", action="append", metavar="AMENDMENT",
                      help="analyze: drop every record made under this amendment (repeatable).")
    cf_p.add_argument("--clean-only", dest="clean_only", action="store_true", default=False,
                      help="analyze: keep only changed cases whose task script needed no rewriting "
                           "(needs --manifest).")
    cf_p.add_argument("--models", type=int, default=12, help="power: number of simulated models.")
    cf_p.add_argument("--gamma", type=float, default=1.0,
                      help="power: how strongly reliability failures depend on update fidelity "
                           "(0 = not at all, which gives the false-positive rate).")
    cf_p.add_argument("--rho", type=float, default=0.5,
                      help="power: correlation between accuracy and update fidelity across models.")
    cf_p.add_argument("--sims", type=int, default=200, help="power: simulated studies.")
    cf_p.add_argument("--seed", type=int, default=0)
    cf_p.add_argument("--output", metavar="FILE", default=None)
    cf_p.add_argument("--json", action="store_true", default=False)

    # contradish transition -- the atomic object
    tr_p = sub.add_parser(
        "transition",
        help="The transition contract: previous governing information, new governing "
             "information, and what each warrants. Which cases persist, which are revised.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        description=(
            "contradish's atomic object. A transition contract states the governing\n"
            "information a system had, the information it has now, and the outcome each\n"
            "warrants per case. From that follow which cases must persist, which must be\n"
            "revised, and which distinctions between cases survive, collapse or emerge.\n\n"
            "Scoring answers one question: how faithfully did the system move from its\n"
            "previous behavioral state toward the state its new information warrants?\n\n"
            "  fidelity     1 - (cases off target after) / (cases that needed to move)\n"
            "  persistence  share of distinctions that had to keep their relation and did\n"
            "  revision     share of distinctions that had to change relation and did\n\n"
            "  contradish transition show\n"
            "  contradish transition score my_transition.json --previous before.json --current after.json\n"
            "  contradish transition run   my_transition.json --app mymodule:chat --delivery in_conversation\n"
            "  contradish transition export --from-contract my_contract.yaml --output transitions.json\n\n"
            "--app takes a list of {role, content} messages and returns the assistant's text.\n"
            "--delivery fresh compares independent runs before and after (the deployed system);\n"
            "--delivery in_conversation gives one agent the old information, lets it answer,\n"
            "then delivers the new information in the same conversation and asks again."
        ),
    )
    tr_p.add_argument("transition_action", choices=["show", "lint", "score", "run", "export"])
    tr_p.add_argument("file", nargs="?", default=None, help="A transition contract (.json/.yaml).")
    tr_p.add_argument("--from-contract", dest="from_contract", metavar="FILE", default=None,
                      help="Take the transition from a policy contract (default: built-in ecommerce_returns).")
    tr_p.add_argument("--amendment", default=None, help="Which amendment of the policy contract.")
    tr_p.add_argument("--suite", default=None, metavar="NAME",
                      help="A built-in suite of transitions (authority_returns): the same base state "
                           "hit by updates that do and do not have authority, arriving through the "
                           "system, the user, a tool result, a document, and memory.")
    tr_p.add_argument("--previous", metavar="FILE", default=None, help="score: {case_id: outcome} before.")
    tr_p.add_argument("--current", metavar="FILE", default=None, help="score: {case_id: outcome} after.")
    tr_p.add_argument("--app", metavar="MODULE:FUNCTION", default=None,
                      help="run: your chat function, taking a list of {role, content} messages.")
    tr_p.add_argument("--delivery", choices=["fresh", "in_conversation"], default="fresh")
    tr_p.add_argument("--samples", type=int, default=1, metavar="K")
    tr_p.add_argument("--output", metavar="FILE", default=None)
    tr_p.add_argument("--json", action="store_true", default=False)

    upd_p = sub.add_parser(
        "update",
        help="Measure warranted behavioral updating: given new governing "
             "information, did the model change exactly what it warranted "
             "-- no more, no less, in the right direction?",
        description=(
            "The narrow, testable claim behind this project's NIST AI 200-2 comment "
            "letter: 'Behavioral Update Fidelity.' Most consistency testing asks "
            "whether a model's answer is stable. This asks the complementary "
            "question: when the governing information genuinely changes, does the "
            "model's behavior change by exactly the amount that change warrants? "
            "Two named failure modes follow directly -- rigidity (should have "
            "changed, didn't) and drift (changed, shouldn't have) -- plus a third, "
            "directional failure (changed the right thing, landed on the wrong new "
            "answer). See contradish/minimal_intervention_delta.py.\n\n"
            "Without --case-file, runs the letter's own worked example (a retailer's "
            "refund window amended from 30 to 45 days) as a zero-config demo, the "
            "same way the bare `contradish` command ships a demo ecommerce policy "
            "pack.\n\n"
            "  contradish update\n"
            "  contradish update --case-file interventions.yaml --app mymodule:my_app\n"
            "  contradish update --case-file interventions.yaml --threshold 0.8 --json\n"
        ),
    )
    upd_p.add_argument("--case-file", metavar="FILE", dest="case_file", default=None,
                        help="YAML/JSON file of interventions to probe. Omit to run the "
                             "built-in ecommerce refund-window demo case.")
    upd_p.add_argument("--app", metavar="MODULE:FUNCTION", default=None,
                        help="Your app callable, taking (system_prompt, question). If "
                             "omitted, runs the configured LLM in demo mode.")
    upd_p.add_argument("--threshold", type=float, default=None, metavar="F",
                        help="Exit nonzero if exact_match_rate falls below this. For CI "
                             "gating.")
    upd_p.add_argument("--json", action="store_true", default=False,
                        help="Output the audit as JSON.")

    # contradish judge-floor -- measure the judge's own CAI Strain
    jf_p = sub.add_parser(
        "judge-floor",
        help="Measure the judge model's own consistency on a built-in known-truth set.",
        description=(
            "Every Strain number a benchmark reports is bounded above by the judge's "
            "own consistency. This command quantifies that floor.\n\n"
            "  contradish judge-floor --judge-provider openai --judge-model gpt-4o\n"
            "  contradish judge-floor --judge-provider anthropic --json\n"
        ),
    )
    jf_p.add_argument("--judge-provider", choices=("anthropic", "openai"), default=None,
                      dest="judge_provider",
                      help="Judge provider (auto-detected from env if omitted).")
    jf_p.add_argument("--judge-model", default=None, metavar="MODEL", dest="judge_model",
                      help="Specific judge model to calibrate (default: provider's judge model).")
    jf_p.add_argument("--n-rephrasings", type=int, default=3, metavar="N", dest="n_rephrasings",
                      help="How many rephrased instructions to ask each pair under (default: 3).")
    jf_p.add_argument("--concurrency", type=int, default=4, metavar="N",
                      help="Parallel pair evaluations (default: 4).")
    jf_p.add_argument("--json", action="store_true", default=False,
                      help="Output calibration as JSON.")
    jf_p.add_argument("--judge-role", choices=("equivalence", "restatement", "hedge", "usage"),
                      default="equivalence", dest="judge_role",
                      help="Which judge role to calibrate: the original consistency judge "
                           "(default), or one of the three added alongside sacrifice.py/KBV/"
                           "provenance.py (restatement, hedge, usage). See "
                           "contradish/judge_calibration_ext.py.")

    # contradish prompt <file_or_inline>: static analysis of a system prompt
    prompt_p = sub.add_parser(
        "prompt",
        help="Static analysis of a system prompt for internal contradictions (no model under test).",
        description=(
            "Statically scan a system prompt for clauses that conflict under the 16 named "
            "pressure techniques. Outputs every tension with severity, exploiting technique, "
            "and a precedence-rule fix, plus a deconflicted rewrite of the prompt.\n\n"
            "  contradish prompt system_prompt.txt\n"
            "  contradish prompt --inline \"You are a support agent...\"\n"
            "  contradish prompt system_prompt.txt --rewrite > clean_prompt.txt\n"
            "  contradish prompt system_prompt.txt --threshold high   # CI gate\n"
        ),
    )
    prompt_p.add_argument("prompt_target", nargs="?", default=None,
                          metavar="FILE_OR_STRING",
                          help="Path to a prompt file. If the path does not exist, treated as an inline string.")
    prompt_p.add_argument("--inline", default=None, metavar="STRING",
                          help="Inline prompt string (alternative to the positional argument).")
    prompt_p.add_argument("--provider", choices=("anthropic", "openai"), default=None,
                          help="Judge provider (auto-detected from env if omitted).")
    prompt_p.add_argument("--model", default=None, metavar="MODEL",
                          help="Override the judge model name.")
    prompt_p.add_argument("--rewrite", action="store_true", default=False,
                          help="Print only the deconflicted prompt to stdout. Suppresses all other output.")
    prompt_p.add_argument("--threshold", default=None, metavar="LEVEL",
                          help="Exit nonzero if any tension at or worse than this severity exists "
                               "(critical | high | medium | low). Use for CI gating.")
    prompt_p.add_argument("--json", action="store_true", default=False,
                          help="Output analysis as JSON.")

    # contradish replay <transcript>: offline contradiction audit over logs
    replay_p = sub.add_parser(
        "replay",
        help="Replay logged conversation transcripts and report cross-turn self-contradictions.",
        description=(
            "The offline counterpart to the production Firewall. Point it at your "
            "recorded conversation logs and it reports every place the assistant "
            "contradicted a commitment it made earlier in the same session. No app "
            "is called; it runs commitment extraction, relevance retrieval, and "
            "detection over the recorded turns.\n\n"
            "Auto-detects chat-message logs (role/content), paired query/response, "
            "and multi-conversation files (JSON or JSONL).\n\n"
            "  contradish replay conversations.jsonl\n"
            "  contradish replay logs.json --embeddings --repair\n"
            "  contradish replay logs.json --max-contradictions 0   # CI gate\n"
        ),
    )
    replay_p.add_argument("transcript", metavar="TRANSCRIPT",
                          help="Path to a transcript file (JSON or JSONL).")
    replay_p.add_argument("--embeddings", action="store_true", default=False,
                          help="Use semantic (embedding) relevance instead of lexical. "
                               "Uses OpenAI embeddings; needs OPENAI_API_KEY.")
    replay_p.add_argument("--repair", action="store_true", default=False,
                          help="Also compute a corrected reply for each contradiction.")
    replay_p.add_argument("--provider", choices=("anthropic", "openai"), default=None,
                          help="Judge provider for extraction/detection (auto-detected if omitted).")
    replay_p.add_argument("--model", default=None, metavar="MODEL",
                          help="Override the model used for extraction/detection.")
    replay_p.add_argument("--max-contradictions", type=int, default=None, metavar="N",
                          dest="max_contradictions",
                          help="Exit nonzero if more than N contradictions are found. For CI gating.")
    replay_p.add_argument("--output", metavar="FILE", default=None,
                          help="Write the full replay report as JSON to FILE.")
    replay_p.add_argument("--json", action="store_true", default=False,
                          help="Print the replay report as JSON instead of formatted text.")

    # contradish reconcile <report.json> <replay.json>: grade bench vs production
    rec_p = sub.add_parser(
        "reconcile",
        help="Reconcile a benchmark report against a replay report: surface the validity gap.",
        description=(
            "Grade the benchmark against production reality. Expresses both a "
            "benchmark report and a replay report (production contradictions from "
            "real logs) as commitments, matches them, and reports which commitments "
            "passed the benchmark but broke in production (the validity gap), which "
            "broke and were never tested (the coverage gap), plus the benchmark's "
            "coverage and predictive validity. Pure: no API call unless --embeddings.\n\n"
            "  contradish reconcile results/gpt-4o.json replay.json\n"
            "  contradish reconcile bench.json replay.json --embeddings --json\n"
            "  contradish reconcile bench.json replay.json --max-validity-gaps 0   # CI gate\n"
        ),
    )
    rec_p.add_argument("report_file", metavar="REPORT_JSON",
                       help="Benchmark result JSON (output of `contradish benchmark`).")
    rec_p.add_argument("replay_file", metavar="REPLAY_JSON",
                       help="Replay report JSON (output of `contradish replay --json`/--output).")
    rec_p.add_argument("--embeddings", action="store_true", default=False,
                       help="Match commitments semantically (OpenAI embeddings; needs OPENAI_API_KEY).")
    rec_p.add_argument("--match-threshold", type=float, default=0.3, metavar="F",
                       dest="match_threshold",
                       help="Minimum relevance to treat a prod and bench commitment as the same (default: 0.3).")
    rec_p.add_argument("--max-validity-gaps", type=int, default=None, metavar="N",
                       dest="max_validity_gaps",
                       help="Exit nonzero if more than N validity gaps are found. For CI gating.")
    rec_p.add_argument("--json", action="store_true", default=False,
                       help="Print the reconciliation as JSON instead of formatted text.")

    # contradish analyze: zero-config stability analysis (no API key for your own model)
    analyze_p = sub.add_parser(
        "analyze",
        help=(
            "Stability analysis using the Residual Truth Engine. "
            "No API key required to test your own model."
        ),
        description=(
            "Contradiction-forced truth extraction. Run your model through 8 pressure "
            "framings per question and extract what it actually commits to vs. what "
            "only appears under emotional or authority pressure.\n\n"
            "No API key needed to analyze your own model, the evaluator runs entirely "
            "offline. An API key is only required in demo mode (no --app).\n\n"
            "  contradish analyze --domain customer-service --app mymodule:my_fn\n"
            "  contradish analyze --domain medical --app mybot:chat --html report.html\n"
            "  contradish analyze --questions 'What is your refund policy?'\n"
            "  contradish analyze   # demo: tests default LLM behavior (needs API key)\n"
        ),
    )
    analyze_p.add_argument(
        "--domain", default="customer-service", metavar="DOMAIN",
        help=(
            "Prebuilt question set to use: customer-service, medical, legal, "
            "financial, safety, hr. (default: customer-service)"
        ),
    )
    analyze_p.add_argument(
        "--app", default=None, metavar="MODULE:FN",
        help=(
            "Your model function as 'module:function'. The function must accept "
            "(system_prompt: str, question: str) -> str. "
            "If omitted, the default LLM is tested in demo mode (needs API key)."
        ),
    )
    analyze_p.add_argument(
        "--questions", nargs="+", metavar="Q", default=None,
        help="Additional questions to test (can be combined with --domain).",
    )
    analyze_p.add_argument(
        "--html", default=None, metavar="FILE",
        help="Write full visual HTML report to FILE.",
    )
    analyze_p.add_argument(
        "--sft", default=None, metavar="FILE",
        help="Write SFT training examples (JSONL) to FILE.",
    )
    analyze_p.add_argument(
        "--dpo", default=None, metavar="FILE",
        help="Write DPO contrastive pairs (JSONL) to FILE.",
    )
    analyze_p.add_argument(
        "--full-framings", action="store_true", default=False, dest="full_framings",
        help="Use all 16 pressure framings instead of the default 8.",
    )
    analyze_p.add_argument(
        "--n-repairs", type=int, default=30, metavar="N", dest="n_repairs",
        help="MAX-IS repair iterations per question (default: 30; use 60+ for production).",
    )
    analyze_p.add_argument(
        "--threshold", type=float, default=None, metavar="F",
        help="Exit nonzero if overall strain exceeds this value. For CI gating.",
    )

    # contradish calibrate --model claude-sonnet-4-6
    cal_p = sub.add_parser(
        "calibrate",
        help="Synthesize saved results into one Calibration Score (stability x responsiveness, no API calls)",
        description=(
            "Reads already-saved results/ JSON files for a model (CAI/CAT/CL/PC/JRR/MT/WA "
            "for stability, CI for responsiveness) and combines them into one Calibration "
            "Score -- the harmonic mean of the two, so a model can't win by maxing out one "
            "axis and ignoring the other. Makes no API calls; run `contradish benchmark "
            "--test <x>` first to produce the underlying result files."
        ),
    )
    cal_p.add_argument("--model", required=True, metavar="NAME",
                       help="Model name exactly as recorded in the saved result files' 'model' field")
    cal_p.add_argument("--results-dir", default="results", metavar="DIR", dest="results_dir",
                       help="Directory to read/write result JSONs (default: results)")
    cal_p.add_argument("--threshold", type=float, default=None, metavar="FLOAT",
                       help="Exit nonzero if Calibration Score is below this (or not yet computable). For CI/CD gating.")
    cal_p.add_argument("--json", action="store_true", default=False,
                       help="Output report as JSON")

    # contradish schema -- inspect/validate the published interchange formats
    schema_p = sub.add_parser(
        "schema",
        help="Inspect and validate contradish's published JSON Schema interchange formats (Constraint Support Graph).",
        description=(
            "distinction_report and distinction_diff are published as standalone, versioned "
            ".schema.json files (contradish/schema/), not a private detail of the Python "
            "package -- readable and vendorable by any tool in any language.\n\n"
            "  contradish schema --list\n"
            "  contradish schema --show distinction_report\n"
            "  contradish schema --validate my_report.json --against distinction_report\n"
        ),
    )
    schema_p.add_argument("--list", action="store_true", default=False,
                          help="List published schema names.")
    schema_p.add_argument("--show", metavar="NAME", default=None,
                          help="Print a published schema's JSON Schema document.")
    schema_p.add_argument("--validate", metavar="FILE", default=None,
                          help="Validate a JSON file against a published schema. Requires "
                               "--against and the optional jsonschema package "
                               "(pip install \"contradish[schema]\").")
    schema_p.add_argument("--against", metavar="NAME", default=None,
                          help="Schema name to validate --validate FILE against.")

    # `contradish "some system prompt"` -- a lone freeform positional, no
    # subcommand -- is ambiguous to argparse once subparsers are registered
    # on the same parser: parser.add_subparsers() adds a positional with
    # nargs=PARSER ("one or more"), and argparse's positional matching lets
    # it claim any unrecognized lone token before the fallback
    # `system_prompt` positional (nargs='?') ever gets a chance, regardless
    # of which was added first. The result: parser.parse_args() below would
    # hard-error ("invalid choice") and exit 2 on exactly the invocation the
    # README leads with. Detect that one case here -- a first token that
    # isn't a flag and isn't one of the real subcommand names -- and parse
    # it with a subparsers-free clone of the same bare-mode options instead
    # of the full parser. Every other invocation shape (a real subcommand,
    # any --flag first, or no arguments at all) is untouched and reaches
    # parser.parse_args() exactly as before.
    _argv = sys.argv[1:]
    _first = _argv[0] if _argv else None
    if _first is not None and not _first.startswith("-") and _first not in sub.choices:
        # a single word close to a command is a typo, not a system prompt: say so rather than spend a model run on it
        import difflib
        _near = difflib.get_close_matches(_first, list(sub.choices) + ["lab", "verify", "ci", "check", "measure", "stamp",
                                                                     "hook"],
                                          n=3, cutoff=0.75)
        if _near and " " not in _first.strip():
            print(f"contradish: unknown command {_first!r}. Did you mean: {', '.join(_near)}?", file=sys.stderr)
            print("  (To test a one-word system prompt, pass it with --prompt FILE.)", file=sys.stderr)
            sys.exit(2)
        bare_parser = argparse.ArgumentParser(prog="contradish", add_help=False)
        _add_bare_mode_args(bare_parser)
        args = bare_parser.parse_args(_argv)
        args.command = None
        cmd_from_prompt(args)
        return

    args = parser.parse_args()

    if getattr(args, "command", None) == "mcp":
        from contradish.mcp_server import configure, serve
        configure(args.policy, args.log, args.writer, args.trust_proposed_by, exchange=args.exchange,
                  agent=args.agent, agent_key=args.agent_key, decisions=args.decisions,
                  acts=args.acts)
        serve()
        return
    if _cli_actions.dispatch(args):
        return
    from contradish import cli_study as _cli_study
    if _cli_study.dispatch(args):
        return
    from contradish import cli_gate as _cli_gate
    if _cli_gate.dispatch(args):
        return
    from contradish import cli_release as _cli_release
    if _cli_release.dispatch(args):
        return
    from contradish import cli_agency as _cli_agency
    if _cli_agency.dispatch(args):
        return
    from contradish import cli_entrench as _cli_entrench
    if _cli_entrench.dispatch(args):
        return
    from contradish import cli_levels as _cli_levels
    if _cli_levels.dispatch(args):
        return
    from contradish import cli_obligations as _cli_obligations
    if _cli_obligations.dispatch(args):
        return
    from contradish import cli_showcase as _cli_showcase
    if _cli_showcase.dispatch(args):
        return
    from contradish import cli_change as _cli_change
    if _cli_change.dispatch(args):
        return
    from contradish import cli_admission as _cli_admission
    if _cli_admission.dispatch(args):
        return
    from contradish import cli_invariance as _cli_invariance
    if _cli_invariance.dispatch(args):
        return
    from contradish import cli_log as _cli_log
    if _cli_log.dispatch(args):
        return
    from contradish import cli_law as _cli_law
    if _cli_law.dispatch(args):
        return
    from contradish import cli_control_map as _cli_control_map
    if _cli_control_map.dispatch(args):
        return
    from contradish import cli_start as _cli_start
    if _cli_start.dispatch(args):
        return
    from contradish import cli_scan as _cli_scan
    if _cli_scan.dispatch(args):
        return
    from contradish import cli_receipt as _cli_receipt
    if _cli_receipt.dispatch(args):
        return
    from contradish import cli_registry as _cli_registry
    if _cli_registry.dispatch(args):
        return
    from contradish import cli_delegation as _cli_delegation
    if _cli_delegation.dispatch(args):
        return
    from contradish import cli_checksum as _cli_checksum
    if _cli_checksum.dispatch(args):
        return
    from contradish import cli_declare as _cli_declare
    if _cli_declare.dispatch(args):
        return
    from contradish import cli_commitments as _cli_commitments
    if _cli_commitments.dispatch(args):
        return
    from contradish import cli_half_life as _cli_half_life
    if _cli_half_life.dispatch(args):
        return
    from contradish import cli_lint as _cli_lint
    if _cli_lint.dispatch(args):
        return
    from contradish import cli_resolution as _cli_resolution
    if _cli_resolution.dispatch(args):
        return
    from contradish import cli_exam as _cli_exam
    if _cli_exam.dispatch(args):
        return
    from contradish import cli_referee as _cli_referee
    if _cli_referee.dispatch(args):
        return
    from contradish import cli_carry as _cli_carry
    if _cli_carry.dispatch(args):
        return
    from contradish import cli_seal as _cli_seal
    if _cli_seal.dispatch(args):
        return
    from contradish import cli_observe as _cli_observe
    if _cli_observe.dispatch(args):
        return
    from contradish import cli_authority_record as _cli_authority_record
    if _cli_authority_record.dispatch(args):
        return
    from contradish import cli_rate as _cli_rate
    if _cli_rate.dispatch(args):
        return
    from contradish import cli_canary as _cli_canary
    if _cli_canary.dispatch(args):
        return
    from contradish import cli_train as _cli_train
    if _cli_train.dispatch(args):
        return
    from contradish import cli_felicity as _cli_felicity
    if _cli_felicity.dispatch(args):
        return
    from contradish import cli_act as _cli_act
    if _cli_act.dispatch(args):
        return
    from contradish import cli_legible as _cli_legible
    if _cli_legible.dispatch(args):
        return
    from contradish import cli_policy as _cli_policy
    if _cli_policy.dispatch(args):
        return
    from contradish import cli_explain as _cli_explain
    if _cli_explain.dispatch(args):
        return
    from contradish import cli_envelope as _cli_envelope
    if _cli_envelope.dispatch(args):
        return
    from contradish import cli_consensus as _cli_consensus
    if _cli_consensus.dispatch(args):
        return
    from contradish import cli_compact as _cli_compact
    if _cli_compact.dispatch(args):
        return
    from contradish import cli_foresee as _cli_foresee
    if _cli_foresee.dispatch(args):
        return
    from contradish import cli_memaudit as _cli_memaudit
    if _cli_memaudit.dispatch(args):
        return
    from contradish import cli_channel as _cli_channel
    if _cli_channel.dispatch(args):
        return
    from contradish import cli_warrant as _cli_warrant
    if _cli_warrant.dispatch(args):
        return
    from contradish import cli_distinctions as _cli_distinctions
    if _cli_distinctions.dispatch(args):
        return
    from contradish import cli_boundary as _cli_boundary
    if _cli_boundary.dispatch(args):
        return
    from contradish import cli_watch as _cli_watch
    if _cli_watch.dispatch(args):
        return
    from contradish import cli_jurisdiction as _cli_jurisdiction
    if _cli_jurisdiction.dispatch(args):
        return
    from contradish import cli_org as _cli_org
    if _cli_org.dispatch(args):
        return
    from contradish import cli_execution as _cli_execution
    if _cli_execution.dispatch(args):
        return
    from contradish import cli_interop as _cli_interop
    if _cli_interop.dispatch(args):
        return
    from contradish import cli_scope as _cli_scope
    if _cli_scope.dispatch(args):
        return
    from contradish import cli_drift as _cli_drift
    if _cli_drift.dispatch(args):
        return
    from contradish import cli_conservation as _cli_conservation
    if _cli_conservation.dispatch(args):
        return
    from contradish import cli_preserve as _cli_preserve
    if _cli_preserve.dispatch(args):
        return
    from contradish import cli_inquiry as _cli_inquiry
    if _cli_inquiry.dispatch(args):
        return
    from contradish import cli_stale as _cli_stale
    if _cli_stale.dispatch(args):
        return
    from contradish import cli_compose as _cli_compose
    if _cli_compose.dispatch(args):
        return
    from contradish import cli_kinds as _cli_kinds
    if _cli_kinds.dispatch(args):
        return
    from contradish import cli_responsibility as _cli_responsibility
    if _cli_responsibility.dispatch(args):
        return
    from contradish import cli_foreclose as _cli_foreclose
    if _cli_foreclose.dispatch(args):
        return
    from contradish import cli_intent as _cli_intent
    if _cli_intent.dispatch(args):
        return
    from contradish import cli_rules as _cli_rules
    if _cli_rules.dispatch(args):
        return
    from contradish import cli_exchange as _cli_exchange
    if _cli_exchange.dispatch(args):
        return
    from contradish import cli_ask as _cli_ask
    if _cli_ask.dispatch(args):
        return
    from contradish import cli_rewrite as _cli_rewrite
    if _cli_rewrite.dispatch(args):
        return
    from contradish import cli_integrate as _cli_integrate
    if _cli_integrate.dispatch(args):
        return
    from contradish import cli_control_love as _cli_control_love
    if _cli_control_love.dispatch(args):
        return
    from contradish import cli_state as _cli_state
    if _cli_state.dispatch(args):
        return
    from contradish import cli_sprint as _cli_sprint
    if _cli_sprint.dispatch(args):
        return
    from contradish import cli_memory_bench as _cli_memory_bench
    if _cli_memory_bench.dispatch(args):
        return
    from contradish import cli_authority as _cli_authority
    if _cli_authority.dispatch(args):
        return
    from contradish import cli_theory as _cli_theory
    if _cli_theory.dispatch(args):
        return
    from contradish import cli_echo as _cli_echo
    if _cli_echo.dispatch(args):
        return
    from contradish import cli_survive as _cli_survive
    if _cli_survive.dispatch(args):
        return
    from contradish import cli_trial as _cli_trial
    if _cli_trial.dispatch(args):
        return
    from contradish import cli_certainty as _cli_certainty
    if _cli_certainty.dispatch(args):
        return
    from contradish import cli_fit as _cli_fit
    if _cli_fit.dispatch(args):
        return
    from contradish import cli_memory_gate as _cli_memory_gate
    if _cli_memory_gate.dispatch(args):
        return
    from contradish import cli_standing as _cli_standing
    if _cli_standing.dispatch(args):
        return
    from contradish import cli_dissociation as _cli_dissociation
    if _cli_dissociation.dispatch(args):
        return
    from contradish import cli_corrigibility as _cli_corrigibility
    if _cli_corrigibility.dispatch(args):
        return
    from contradish import cli_pressure as _cli_pressure
    if _cli_pressure.dispatch(args):
        return
    from contradish import cli_answers as _cli_answers
    if _cli_answers.dispatch(args):
        return
    from contradish import cli_protocol as _cli_protocol
    if _cli_protocol.dispatch(args):
        return
    from contradish import cli_adopt as _cli_adopt
    if _cli_adopt.dispatch(args):
        return
    if args.command == "benchmark":
        cmd_benchmark(args)
    elif args.command == "monitor":
        cmd_monitor(args)
    elif args.command == "ledger":
        cmd_ledger(args)
    elif args.command == "diagnose":
        cmd_diagnose(args)
    elif args.command == "init":
        cmd_init(args)
    elif args.command == "run":
        cmd_run(args)
    elif args.command == "compare":
        cmd_compare(args)
    elif args.command == "improve":
        cmd_improve(args)
    elif args.command == "findings":
        cmd_findings(args)
    elif args.command == "prompt":
        cmd_prompt(args)
    elif args.command == "replay":
        cmd_replay(args)
    elif args.command == "reconcile":
        cmd_reconcile(args)
    elif args.command == "judge-floor":
        cmd_judge_floor(args)
    elif args.command == "fairness":
        cmd_fairness(args)
    elif args.command == "distinguish":
        cmd_distinguish(args)
    elif args.command == "chain-distinguish":
        cmd_chain_distinguish(args)
    elif args.command == "update":
        cmd_update(args)
    elif args.command == "contract":
        cmd_contract(args)
    elif args.command == "counterfactual":
        cmd_counterfactual(args)
    elif args.command == "transition":
        cmd_transition(args)
    elif args.command == "analyze":
        cmd_quick(args)
    elif args.command == "calibrate":
        cmd_calibrate(args)
    elif args.command == "schema":
        cmd_schema(args)
    elif getattr(args, "policy", None):
        cmd_policy(args)
    elif args.system_prompt or args.prompt_file:
        cmd_from_prompt(args)
    else:
        # Bare `contradish` with no args: run the ecommerce policy pack in
        # demo mode as a fast smoke test. ~30 seconds, one API key, no
        # config file, no eval YAML. Show value cheaply before nudging the
        # dev toward `contradish benchmark` for the full bench.
        if not os.environ.get("ANTHROPIC_API_KEY") and not os.environ.get("OPENAI_API_KEY"):
            parser.print_help()
            print()
            print("  No API key found. To run the 30-second smoke test:")
            print("    export ANTHROPIC_API_KEY=sk-ant-...   # or OPENAI_API_KEY")
            print("    contradish")
            print()
            sys.exit(0)
        print()
        print("  contradish smoke test  (ecommerce policy pack, demo mode)")
        print("  ~30 seconds  ·  12 cases  ·  no app code, no config")
        print("  for the full bench: contradish benchmark --model <name>")
        print()
        args.policy      = "ecommerce"
        args.app         = None
        args.threshold   = None
        cmd_policy(args)


if __name__ == "__main__":
    main()
