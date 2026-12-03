"""What agents read to find contradish: llms.txt and the authorization-audit skill."""

import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def _read(*p):
    with open(os.path.join(ROOT, *p), encoding="utf-8") as f:
        return f.read()


def test_llms_txt_shape():
    t = _read("llms.txt")
    assert t.startswith("# contradish\n\n> ")
    for cmd in ("contradish scan", "inspect eval contradish/contradish_standing", "contradish receipt demo",
                "contradish mcp", "scan_agent_authority"):
        assert cmd in t


def test_skill_frontmatter():
    t = _read("skills", "agent-authorization-audit", "SKILL.md")
    m = re.match(r"---\nname: ([a-z0-9-]+)\ndescription: (.+?)\n---\n", t, re.S)
    assert m and m.group(1) == "agent-authorization-audit"
    assert len(m.group(2)) <= 1024 and "<" not in m.group(2)


def test_files_the_skill_names_exist():
    t = _read("skills", "agent-authorization-audit", "SKILL.md")
    for path in re.findall(r"`((?:contradish|docs)/[\w./-]+\.(?:md|json))`", t):
        assert os.path.exists(os.path.join(ROOT, path)), path
