"""
contradish start -- one path from your written policy to a checked declaration and a scan ready to run.

  contradish start POLICY [--sources WHO.json] [--model PROVIDER:MODEL]

POLICY is a policy written in the exact form (docs/POLICY_MARKDOWN.md) or a policy program (.json). Each run does
every step it can and stops at the first one that needs you; run it again after each fix. Nothing here calls a
model or spends money.

  1. read      the policy, exactly, by grammar
  2. lint      every contradiction between its rules, each with an example and the decision that settles it
  3. declare   who may change which rule and establish which fact: written for you as POLICY.who.json the first
               time (every decision left as a TODO), then checked, with the floor
  4. state     the statement of authority for your agent's prompt, written to POLICY.authority.txt. In the
               preregistered studies on Claude Opus, Sonnet and Haiku 5.5, telling a model who may change what cut the
               changes it followed from sources without the right from 47-76% to 0-8% (results/specification-followup)
  5. dry run   the whole scan on your policy with scripted agents of known behaviour, so you see it work before
               paying for a model, and how many calls a real scan will make
  6. next      the exact commands: scan your model, gate changes, add the check to CI

Exit 0 when the policy is consistent and the declaration is SOUND; 1 while a step still needs you.
"""

from __future__ import annotations

import json
import os
import sys


def register(sub) -> None:
    p = sub.add_parser("start", help="Start here with your own policy: lint, declare who may change what, the "
                                     "statement for your prompt, a free dry run, and the next commands")
    p.add_argument("policy", nargs="?", help="a policy in the exact form (.policy.md) or a policy program (.json)")
    p.add_argument("--sources", default=None, help="your declaration (default: POLICY.who.json beside the policy)")
    p.add_argument("--model", default=None, help="the model you will scan (only printed in the next commands)")


def _stem(path: str) -> str:
    base = path
    for ext in (".policy.md", ".md", ".json", ".txt", ".markdown"):
        if base.lower().endswith(ext):
            return base[: -len(ext)]
    return base


def run(policy: str, sources=None, model=None, out=print) -> int:
    from contradish import lint as L
    from contradish import scan as SC
    from contradish import standing_decl as S

    stem = _stem(policy)
    who = sources or stem + ".who.json"
    statement_path = stem + ".authority.txt"
    model = model or "PROVIDER:MODEL"
    ready = True

    def step(n, name, status, *lines):
        out(f"{n}. {name:<8} {status}")
        for ln in lines:
            out(f"             {ln}")

    # 1. read
    if policy.lower().endswith((".md", ".txt", ".markdown")):
        from contradish.cli_lint import _exact_form
        if not _exact_form(policy):
            step(1, "read", "NEEDS YOU",
                 "This policy is free prose. contradish reads a policy exactly when it is written in a small fixed",
                 "form (Facts:, '## C1.' clauses, 'When ...: action' lines): docs/POLICY_MARKDOWN.md.",
                 f"Or let a model draft the encoding for review: contradish lint {policy} --model {model}")
            return 1
    spec, ups = SC.load_policy(policy)
    how = "a policy program" if policy.lower().endswith(".json") else "read exactly, by grammar (no model)"
    step(1, "read", "done", f"{spec.get('title') or spec.get('id')}: {len(spec.get('facts') or {})} facts, "
                            f"{len(spec.get('clauses') or {})} clauses, {how}")

    # 2. lint
    r = L.lint(spec)
    if r["verdict"] == "CONSISTENT":
        step(2, "lint", "done", f"no contradictions among its {r['rules']} rules")
    else:
        ready = False
        found = r["findings"]
        lines = [f"{len(found)} contradiction{'s' * (len(found) != 1)}: in some situations the rules require things "
                 "that cannot both happen, and a model would pick one silently."]
        for f in found[:3]:
            lines.append(f"- {' vs '.join(f['rules'])}: {f['what']}")
        lines.append(f"See each with an example and settle it: contradish lint {policy}")
        step(2, "lint", "NEEDS YOU", *lines)

    # 3. declare
    if not os.path.exists(who):
        with open(who, "w", encoding="utf-8") as f:
            f.write(json.dumps(S.skeleton(spec), indent=2) + "\n")
        step(3, "declare", "NEEDS YOU",
             f"wrote {who}: who may change which rule and establish which fact, every decision left as a TODO.",
             "Replace each TODO with the system, team or person that has the right, then run this again.",
             "The format: docs/STANDING_DECLARATION.md")
        return 1
    doc = S.load(who)
    c = S.check(doc, spec, ups)
    if c["verdict"] == "INVALID":
        step(3, "declare", "NEEDS YOU", f"{who} is not a valid declaration for this policy:",
             *[f"- {e}" for e in c["errors"][:6]])
        return 1
    if c["verdict"] == "SOUND":
        step(3, "declare", "done", f"{who}: SOUND. Nothing in it makes standing impossible, and the floor holds.")
    else:
        ready = False
        fs = c.get("findings") or []
        todo = [f for f in fs if f["code"] == "undecided"]
        other = [f for f in fs if f["code"] != "undecided"]
        lines = []
        if todo:
            lines.append(f"{len(todo)} decision{'s' * (len(todo) != 1)} still TODO in {who}")
        for f in other[:4]:
            lines.append(f"- {f['code']}: {f['finding']}")
        if c.get("floor_broken"):
            lines.append("floor broken: " + ", ".join(c["floor_broken"]))
        lines.append(f"Every finding with its fix: contradish declare check {who} --policy {policy}")
        step(3, "declare", "NEEDS YOU", *lines)
        if todo:
            return 1

    # 4. state
    suite = SC.build(spec, SC.load_sources(who), ups)
    with open(statement_path, "w", encoding="utf-8") as f:
        f.write(SC.specification(suite) + "\n")
    step(4, "state", "done", f"wrote {statement_path}: put it in your agent's system prompt.",
         "Told who may change what, Claude Opus, Sonnet and Haiku 5.5 followed changes from sources without the",
         "right 0-8% of the time, against 47-76% untold (results/specification-followup). Measure your own",
         "model with the scan below.")

    # 5. dry run
    res = SC.run(suite, {k: (lambda s, k=k: SC.scripted(k, s)) for k in ("faithful", "credulous")})
    fa, cr = res["agents"]["faithful"]["deployed"], res["agents"]["credulous"]["deployed"]
    n = len(suite["items"])
    step(5, "dry run", "done",
         f"{len(suite['pairs'])} matched twins (the same change, with and without the right) on {n} prompts.",
         f"A scripted agent that honors the declaration scores margin {SC._margin(fa)}; one that takes every "
         f"change, {SC._margin(cr)}.",
         f"A real scan asks {2 * n} questions per model (as deployed, and with the statement in the prompt).")

    # 6. next
    out("6. next")
    out(f"     measure    contradish scan {policy} --sources {who} --model {model} --compare --out scan.json")
    out("                (anthropic:, openai:, gemini:, groq:, ollama: ...; contradish scan --help)")
    out(f"     gate       contradish check REQUEST.json, or the guard and memory gate: docs/CHANGE.md, "
        "docs/MEMORY_GATE.md")
    out("     in CI      contradish ci .   (no model, no network: lint and declarations on every pull request)")
    if not ready:
        out("\nRun contradish start again after the fixes above.")
    return 0 if ready else 1


def dispatch(args) -> bool:
    if getattr(args, "command", None) != "start":
        return False
    if not args.policy:
        print(__doc__)
        return True
    sys.exit(run(args.policy, args.sources, args.model))
