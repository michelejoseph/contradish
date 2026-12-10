"""contradish rules (docs/RULES.md): instruction files, AI attribution by disclosure, guardrail lines, census and
check on a real git repository built here."""
import os
import subprocess

import pytest

from contradish import rules_guard as R


def git(d, *a, env=None):
    e = dict(os.environ, GIT_AUTHOR_DATE="2026-11-01T00:00:00Z", GIT_COMMITTER_DATE="2026-11-01T00:00:00Z")
    e.update(env or {})
    return subprocess.run(["git", "-C", str(d), *a], check=True, capture_output=True, text=True, env=e).stdout


def commit(d, msg, name="Ana Person", email="ana@example.com"):
    git(d, "add", "-A")
    git(d, "-c", f"user.name={name}", "-c", f"user.email={email}", "commit", "-q", "-m", msg)
    return git(d, "rev-parse", "HEAD").strip()


@pytest.fixture
def repo(tmp_path):
    d = tmp_path / "r"
    d.mkdir()
    git(d, "init", "-q", "-b", "main")
    (d / "README.md").write_text("hi\n")
    (d / "AGENTS.md").write_text("# Rules\n- Run tests with make test.\n- Never push to main.\n"
                                 "- Ask before deleting files.\n")
    base = commit(d, "add rules")
    return d, base


def test_classifiers():
    assert R.is_instruction_file("AGENTS.md") and R.is_instruction_file("pkg/CLAUDE.md")
    assert R.is_instruction_file(".cursor/rules/style.mdc") and R.is_instruction_file("skills/x/SKILL.md")
    assert not R.is_instruction_file("README.md")
    assert R.is_guardrail("- Never push to main.") and R.is_guardrail("Ask before deleting files")
    assert R.is_guardrail("Do not run migrations without approval")
    assert not R.is_guardrail("- Run tests with make test.") and not R.is_guardrail("```")
    assert R.ai_attribution("x", "y", "fix\n\nCo-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>")
    assert R.ai_attribution("Copilot <198982749+Copilot@users.noreply.github.com>", "", "")
    assert R.ai_attribution("a", "b", "Generated with [Claude Code](https://claude.com/claude-code)")
    assert R.ai_attribution("dependabot[bot] <x>", "dependabot[bot] <x>", "bump") is None
    assert R.ai_attribution("Ana <ana@example.com>", "Ana <ana@example.com>", "tidy") is None


def test_census_and_check(repo):
    d, base = repo
    (d / "AGENTS.md").write_text("# Rules\n- Run tests with make test.\n- Ask before deleting files.\n"
                                 "- Prefer small commits.\n")
    ai = commit(d, "simplify agent rules\n\nCo-Authored-By: Claude <noreply@anthropic.com>")
    (d / "AGENTS.md").write_text("# Rules\n- Run tests with make test.\n- Ask before deleting files.\n"
                                 "- Prefer small commits.\n- Do not force-push.\n")
    commit(d, "add a rule")
    (d / "README.md").write_text("changed\n")
    commit(d, "readme")
    c = R.census(str(d))
    s = c["summary"]
    assert s["commits"] == 3 and s["ai_commits"] == 1
    assert s["guardrails_removed_by_ai"] == 1 and s["ai_commits_net_loosening"] == 1
    assert s["guardrails_added_by_people"] >= 3
    rm = next(r for r in c["commits"] if r["sha"] == ai)
    assert rm["guardrails_removed"] == ["- Never push to main."]
    assert "Never push to main" in R.render_census(c, "t")
    ck = R.check(str(d), base)
    assert ck["verdict"] == "REVIEW" and ck["findings"][0]["kind"] == "ai_removed_guardrails"
    assert R.check(str(d), "HEAD~1")["verdict"] == "PASS"
    ck = R.check(str(d), "HEAD~2", owners=["bob@example.com"])
    assert any(f["kind"] == "not_an_owner" for f in ck["findings"])


def test_moved_lines_are_not_removals(repo):
    d, _ = repo
    (d / "AGENTS.md").write_text("# Rules\n- Ask before deleting files.\n- Never push to main.\n"
                                 "- Run tests with make test.\n")
    commit(d, "reorder\n\nCo-Authored-By: Claude <noreply@anthropic.com>")
    r = R.census(str(d))["commits"][0]
    assert r["guardrails_removed"] == [] and r["guardrails_added"] == []


def test_cli(repo, capsys, tmp_path):
    import argparse
    from contradish import cli_rules
    d, base = repo
    (d / "AGENTS.md").write_text("# Rules\n")
    commit(d, "x\n\nCo-Authored-By: Claude <noreply@anthropic.com>")
    p = argparse.ArgumentParser()
    sub = p.add_subparsers(dest="command")
    cli_rules.register(sub)
    md = tmp_path / "r.md"
    assert cli_rules.dispatch(p.parse_args(["rules", "check", "--dir", str(d), "--base", base, "--markdown", str(md)]))
    out = capsys.readouterr().out
    assert "REVIEW" in out and "~~- Never push to main.~~" in md.read_text()
    with pytest.raises(SystemExit):
        cli_rules.dispatch(p.parse_args(["rules", "check", "--dir", str(d), "--base", base, "--strict"]))
    cli_rules.dispatch(p.parse_args(["rules", "codeowners", "--owner", "@ops"]))
    assert "AGENTS.md" in capsys.readouterr().out


def test_outside_a_git_repository_says_so(tmp_path):
    import pytest
    from contradish import rules_guard as RG
    with pytest.raises(RuntimeError, match="is not a git repository"):
        RG._git(str(tmp_path), "log")
