"""
contradish lint -- every contradiction inside a policy, found exactly, before it is deployed (docs/CONTRADICTIONS.md).

  contradish lint POLICY [--out LINT.json]   POLICY: a policy.json, or a built-in name (pharmacy, returns, ...)
  contradish lint policy.md                   a written policy in the exact form (docs/POLICY_MARKDOWN.md): no model
  contradish lint policy.md --model M         your WRITTEN policy: a model encodes it (one call, every rule quoting
                                              its sentence), then the search is exact; each finding quotes the
                                              sentences that collide
  contradish lint example                     a written returns policy, encoded in advance (no API key)
  contradish lint demo                        a returns handbook merged from two versions, with its own updates
  contradish lint verify LINT.json            re-check every finding independently (standard library)
  contradish lint POLICY --prefer C5:C4 ... [--write SETTLED.json]
                                              settle contradictions: C5 governs where both apply. The losing rule's
                                              condition gets "and not where the winner applies", the settled policy
                                              is linted again, and every changed situation is counted

Exit status 1 when there is an unresolved contradiction, so it can gate a CI job.
"""

from __future__ import annotations

import json
import os
import sys


def register(sub) -> None:
    p = sub.add_parser("lint", help="Find every contradiction in a policy, exactly: actions it requires together that "
                                    "exclude each other, rules that can never apply, updates that collide "
                                    "(docs/CONTRADICTIONS.md)")
    p.add_argument("target", nargs="?", help="a policy path or built-in name, 'demo', or 'verify'")
    p.add_argument("reports", nargs="*")
    p.add_argument("--out", default=None)
    p.add_argument("--prefer", action="append", default=[], metavar="WINNER:LOSER",
                   help="settle a contradiction: e.g. C5:C4 means C5 governs where both apply (repeatable)")
    p.add_argument("--write", default=None, metavar="SETTLED.json",
                   help="with --prefer: write the settled policy (conditions as written are kept beside the new ones)")
    p.add_argument("--model", default=None, help="for a written policy (.md, .txt): provider:model, e.g. "
                                                 "anthropic:claude-sonnet-4-5, openai:gpt-4.1, ollama:qwen2.5:7b")


def _exact_form(path: str) -> bool:
    from contradish.policy_markdown import looks_like
    try:
        with open(path, encoding="utf-8") as f:
            return looks_like(f.read())
    except OSError:
        return False


def dispatch(args) -> bool:
    if getattr(args, "command", None) != "lint":
        return False
    from contradish import lint as L
    t = args.target
    if not t:
        print(__doc__)
        return True
    if args.write and not args.prefer:
        print("--write needs --prefer: it writes the policy after the contradictions you settle")
        sys.exit(2)
    if t == "verify":
        from contradish import lint_check
        sys.exit(lint_check.main(args.reports))
    here = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "templates")
    if t == "demo":
        t = os.path.join(here, "lint_demo.json")
        print("A returns policy after two handbook versions were merged, with four updates waiting.\n")
    if t == "example":
        with open(os.path.join(here, "example_policy.md"), encoding="utf-8") as f:
            print("The policy, as written:\n\n" + "".join("    " + ln for ln in f) + "\n")
        with open(os.path.join(here, "example_policy.encoded.json"), encoding="utf-8") as f:
            t = json.load(f)
        print("Encoded in advance, every rule quoting its sentence (with --model, your own text is encoded live).\n")
    elif isinstance(t, str) and t.lower().endswith((".md", ".txt", ".markdown")) and not args.model and \
            _exact_form(t):
        # written in the exact form (docs/POLICY_MARKDOWN.md): read by grammar, no model
        from contradish.policy_markdown import PolicyMarkdownError, compile_markdown
        try:
            with open(t, encoding="utf-8") as f:
                t = compile_markdown(f.read())
        except PolicyMarkdownError as e:
            print(f"{args.target}: {e}")
            sys.exit(2)
        print("Read exactly: the policy is written in the exact form, so no model was used "
              "(docs/POLICY_MARKDOWN.md).\n")
    elif isinstance(t, str) and t.lower().endswith((".md", ".txt", ".markdown")):
        if not args.model:
            print("A written policy in free prose needs a model to encode it into rules (one call). Written in the\n"
                  "exact form instead (docs/POLICY_MARKDOWN.md), it is read with no model. With a model, e.g.\n"
                  f"  contradish lint {t} --model anthropic:claude-sonnet-4-5     (ANTHROPIC_API_KEY)\n"
                  f"  contradish lint {t} --model ollama:qwen2.5:7b               (local, free)\n"
                  "After that the search for contradictions is exact. To see it first: contradish lint example")
            sys.exit(2)
        from contradish.drafting import chat_for_model, encode_policy
        with open(t, encoding="utf-8") as f:
            text = f.read()
        spec, flags, uncovered = encode_policy(text, chat_for_model(args.model))
        bad = [m for lvl, where, m in flags if lvl == "error"]
        if bad:
            print("The encoding does not hold up against the text, so it is not linted:")
            for m in bad[:10]:
                print("  - " + m)
            sys.exit(2)
        if uncovered:
            print(f"Not encoded ({len(uncovered)} sentence{'s' * (len(uncovered) != 1)} no rule cites): "
                  + "; ".join(u[:60] for u in uncovered[:3]) + ("..." if len(uncovered) > 3 else "") + "\n")
        t = spec
        args.out = args.out or (os.path.splitext(args.target)[0] + ".lint.json")
    again = args.target + (f" --model {args.model}" if args.model else "")    # how to run this lint again
    if args.prefer:
        from contradish import settle as S
        try:
            s = S.settle(t, args.prefer)
        except S.SettleError as e:
            print(f"cannot settle: {e}")
            sys.exit(2)
        print(S.render(s))
        if s["after"] != "CONSISTENT":
            print(S.render_options(s["lint"]["findings"], again, args.prefer))
        if args.write:
            with open(args.write, "w", encoding="utf-8") as f:
                json.dump(s["spec"], f, indent=2, ensure_ascii=False)
                f.write("\n")
            print(f"\nsettled policy: {args.write}   (lint it, guard with it, certify against it: it is an ordinary "
                  f"policy; each decision is under \"resolutions\")")
        else:
            print("\nAdd --write SETTLED.json to keep the settled policy.")
        sys.exit(0 if s["after"] == "CONSISTENT" else 1)
    r = L.lint(t)
    print(L.render(r))
    from contradish.settle import render_options
    opts = render_options(r["findings"], again)
    if opts:
        print(opts)
    out = args.out or ({"demo": "lint-demo.json", "example": "lint-example.json"}.get(args.target))
    if out:
        with open(out, "w", encoding="utf-8") as f:
            json.dump(r, f, default=str)
        print(f"\nreport: {out}   (check it yourself: contradish lint verify {out})")
    sys.exit(0 if r["verdict"] == "CONSISTENT" else 1)
