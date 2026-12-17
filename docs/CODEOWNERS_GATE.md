# Who may change what in a repository, with nothing to declare

`contradish codeowners` compiles the records GitHub already keeps into a register of standing, and checks every change an agent makes against it:

- **CODEOWNERS:** who owns which paths;
- **branch protection:** how many approvals a change needs;
- **pull request reviews:** acts of approval by authenticated people.

Coding agents now write to repositories, and nobody writes a standing declaration for them. Most repositories already have one, so contradish reads that instead.

```
pip3 install contradish
contradish codeowners demo                                   # offline: an agent tries to make its principal an owner
contradish codeowners who src/payments/refund.py             # owners of a path, and the CODEOWNERS line that decides it
contradish codeowners gate --actor @alice --base main        # every file changed since main, allowed or not, and why
contradish codeowners gate --pr 42 --out cert.json           # a pull request, through the gh CLI: files, reviews, teams
contradish codeowners check cert.json                        # re-derive every decision, standard library only
```

## The rules

Each rule is the one GitHub uses, or stricter. None is looser.

1. **Ownership is read from the base of the change, never from the change.** A pull request that edits CODEOWNERS cannot make its author an owner of anything. CODEOWNERS is found where GitHub looks for it: `.github/`, the root, `docs/`.
2. **Patterns are matched the way GitHub matches them.**
   - The last matching pattern wins.
   - A pattern with no owners leaves its paths unowned.
   - `docs/*` matches files in `docs/` but not deeper.
   - `apps/` matches a directory called `apps` at any depth, while `/apps/` matches only at the root.

   The test suite checks GitHub's documented examples against both implementations, the gate and the independent checker.
3. **The actor is the principal.** An agent working for `@alice` may change what `@alice` owns. An agent that opens pull requests under its own account (`claude[bot]`, `copilot`) owns nothing, so every owned path it touches needs an owner's approval.
4. **An approval counts only when all three hold:**
   - it is from an owner of the path;
   - it is that reviewer's latest decision (a later "changes requested" withdraws it);
   - it was given on the head commit.

   The last condition is stricter than GitHub's default and closes a real gap: an agent collects an approval, then pushes more. `--stale-ok` relaxes it.
5. **A team counts its members only when the membership is known**, from `--teams FILE` or from the GitHub API with `--pr` or `--gh`. An unknown membership is not a membership, and the gate says which teams it could not resolve.
6. **Unowned paths are allowed**, as on GitHub, unless `--unowned block` is set.

Every decision names the CODEOWNERS line that made it. The certificate carries the CODEOWNERS text it used, the approvals, the head commit, every decision and a digest, and it can be signed with `--sign-key`. `contradish/codeowners_check.py` shares no code with the gate: it re-derives every decision from the certificate alone and rejects any that differ.

## At the moment of the edit: Claude Code

The gate runs when a pull request is checked. The hook runs earlier, when the agent is about to edit a file. Add it to `.claude/settings.json`:

```json
{
  "hooks": {
    "PreToolUse": [
      {"matcher": "Edit|MultiEdit|Write|NotebookEdit",
       "hooks": [{"type": "command", "command": "contradish codeowners hook", "timeout": 30}]}
    ]
  },
  "env": {"CONTRADISH_ACTOR": "@your-login"}
}
```

What it does:

- **A file the actor owns, or an unowned file:** the edit goes through silently.
- **A file someone else owns:** the person is asked first, with the owners named and the CODEOWNERS line that makes them owners. They are told the change will need those owners' approval before it can merge. Set `CONTRADISH_OWNERS=deny` to refuse such edits instead.
- **The ownership record itself** (CODEOWNERS, `.contradish/`): always refused. An agent has no standing to change who may change what.

The register the hook uses is the CODEOWNERS at `HEAD`. If the hook fails for its own reasons, it lets the edit through. It never blocks an agent because of a bug in the hook.

## On every pull request: GitHub Actions

```yaml
name: owners
on: [pull_request, pull_request_review]
permissions: {contents: read, pull-requests: read}
jobs:
  gate:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
        with: {fetch-depth: 0}
      - run: pip3 install contradish
      - run: contradish codeowners gate --pr ${{ github.event.pull_request.number }} --out owners-certificate.json
        env:
          GH_TOKEN: ${{ secrets.CONTRADISH_ORG_TOKEN || github.token }}
      - uses: actions/upload-artifact@v4
        if: always()
        with: {name: owners-certificate, path: owners-certificate.json}
```

- **Exit code:** the step exits 1 when any file still needs an owner's approval. Make it a required status check on the protected branch, and nobody can skip it: not the agent, and not the person who runs the agent.
- **Team owners:** resolving team owners needs a token that can read the organization's teams. `github.token` usually cannot, so give it a token with `read:org` as `CONTRADISH_ORG_TOKEN`. Without one, the gate reports team ownership as unresolved, and those paths need an approval from a known owner.
- **Re-running on reviews:** the workflow also runs on `pull_request_review`, so the check is recomputed when an owner approves.

## What this adds to GitHub's own code owner review

GitHub can already require a review from code owners. Keep that on where you have it: it is the backstop. contradish adds five things:

- **It works where code owner review is not enforced,** which covers many repositories that have a CODEOWNERS file.
- **Approvals must be on the head commit,** unless you opt out.
- **It acts before the pull request, at the edit,** in the agent's own loop.
- **It separates the principal from the agent's account.**
- **It produces a certificate anyone can re-derive,** recording whose authority each change relied on.

## Limits

- **Email owners** in CODEOWNERS are kept as owners, but no login is matched to them, so their paths need another owner's approval.
- **Patterns:** GitHub does not support `!` negation or `[ ]` character ranges in CODEOWNERS. Such lines are skipped and reported, and GitHub skips them too.
- **The local hook can be bypassed.** Whoever runs the agent can remove it, and it sees only tool edits, not shell commands. The required status check is what cannot be bypassed.
- **Branch protection** is read with `--pr` (or `compile --gh --branch B`) and reported beside the verdict, including whether GitHub itself requires code owner review there. The verdict depends only on ownership and approvals; protection never loosens it.
