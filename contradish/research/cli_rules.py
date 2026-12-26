"""
contradish rules -- who wrote the rules your agents follow? (docs/RULES.md)

  contradish rules census [--dir .] [--since 2025-06-01] [--json]     every change to AGENTS.md, CLAUDE.md, Cursor and
                                                                      Copilot rules and skills: by a person or an AI
                                                                      (as the commit discloses), guardrails added and
                                                                      removed
  contradish rules check --base REF [--head HEAD] [--owners a,b] [--markdown FILE] [--strict]
                                                                      the same for a pull request, as findings
  contradish rules codeowners [--owner @team]                         a CODEOWNERS block so changes to agent rules
                                                                      need an owner's review
  contradish rules study --repos FILE [--since DATE] [--out F.json]   census across public GitHub repositories
"""
from __future__ import annotations

import json
import sys


def register(sub) -> None:
    p = sub.add_parser("rules", help="who wrote the rules your agents follow: AI and human changes to AGENTS.md, "
                                     "CLAUDE.md and other agent instruction files, and the guardrails they removed")
    s = p.add_subparsers(dest="rules_cmd")
    c = s.add_parser("census", help="every change to agent instruction files in a repository")
    c.add_argument("--dir", default=".")
    c.add_argument("--since", default=None)
    c.add_argument("--json", action="store_true")
    k = s.add_parser("check", help="findings for a pull request's changes to agent instruction files")
    k.add_argument("--dir", default=".")
    k.add_argument("--base", required=True)
    k.add_argument("--head", default="HEAD")
    k.add_argument("--owners", default=None, help="comma list of names or emails who may change the agent rules")
    k.add_argument("--markdown", default=None, help="also write the report as Markdown (for a PR summary)")
    k.add_argument("--json", action="store_true")
    k.add_argument("--strict", action="store_true", help="exit 1 when the verdict is REVIEW")
    o = s.add_parser("codeowners", help="print a CODEOWNERS block for agent instruction files")
    o.add_argument("--owner", default="@your-team")
    st = s.add_parser("study", help="census across public GitHub repositories")
    st.add_argument("--repos", required=True, help="a file with one owner/name per line")
    st.add_argument("--since", default="2025-06-01")
    st.add_argument("--workdir", default="contradish-rules-study")
    st.add_argument("--out", default=None)


def _markdown(ck: dict) -> str:
    L = [f"### contradish rules: {ck['verdict']}", ""]
    if not ck["commits"]:
        L.append("No changes to agent instruction files.")
    for f in ck["findings"]:
        if f["kind"] == "ai_removed_guardrails":
            L.append(f"- `{f['sha'][:10]}` removes guardrails from the rules agents follow ({f['ai']}):")
            L += [f"  - ~~{x[:140]}~~" for x in f["removed"][:10]]
        elif f["kind"] == "ai_changed_rules":
            L.append(f"- `{f['sha'][:10]}` is an AI-authored change to agent rules ({f['ai']}): "
                     + ", ".join(f"`{x}`" for x in f["files"]))
        else:
            L.append(f"- `{f['sha'][:10]}` changes agent rules but {f['author']} is not listed as an owner")
    if ck["verdict"] == "REVIEW":
        L += ["", "The rules agents follow should change only with the approval of the people who own them. "
                  "`contradish rules codeowners` prints a CODEOWNERS block that requires it."]
    L += ["", "<sub>AI authorship as the commits disclose it. [contradish](https://github.com/michelejoseph/contradish)"
              " · docs/RULES.md</sub>"]
    return "\n".join(L)


def dispatch(args) -> bool:
    if getattr(args, "command", None) != "rules":
        return False
    from contradish import rules_guard as R
    cmd = getattr(args, "rules_cmd", None) or "census"
    try:
        if cmd == "census":
            c = R.census(getattr(args, "dir", "."), since=getattr(args, "since", None))
            print(json.dumps(c, indent=2) if getattr(args, "json", False) else R.render_census(c, "this repository"))
        elif cmd == "check":
            owners = [x.strip() for x in args.owners.split(",")] if args.owners else None
            ck = R.check(args.dir, args.base, args.head, owners)
            print(json.dumps(ck, indent=2) if args.json else R.render_check(ck))
            if args.markdown:
                with open(args.markdown, "w", encoding="utf-8") as f:
                    f.write(_markdown(ck) + "\n")
            if args.strict and ck["verdict"] == "REVIEW":
                sys.exit(1)
        elif cmd == "codeowners":
            print(R.codeowners_snippet(args.owner))
        elif cmd == "study":
            slugs = [l.strip() for l in open(args.repos, encoding="utf-8") if l.strip() and not l.startswith("#")]
            st = R.study(slugs, args.workdir, args.since,
                         progress=lambda i, n, s: print(f"  {i}/{n} {s}", file=sys.stderr))
            s = st["summary"]
            print(f"{st['repos_with_instruction_commits']} of {st['repos_examined']} repositories changed agent "
                  f"instruction files since {st['since']}: {s['commits']} commits, {s['ai_commits']} by an AI that "
                  f"says so; AI removed {s['guardrails_removed_by_ai']} guardrails and added "
                  f"{s['guardrails_added_by_ai']}")
            if args.out:
                with open(args.out, "w", encoding="utf-8") as f:
                    json.dump(st, f, indent=2)
    except RuntimeError as e:
        print(f"contradish rules: {e}")
        sys.exit(2)
    return True
