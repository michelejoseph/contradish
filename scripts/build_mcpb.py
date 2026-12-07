"""
Build contradish's one-click desktop extension (MCP Bundle, .mcpb) for Claude Desktop and other MCPB hosts.

    python scripts/build_mcpb.py [OUT_DIR]        (default: dist/)  ->  OUT_DIR/contradish-<version>.mcpb

The bundle uses the MCPB "uv" server type: it ships a manifest, a pyproject.toml that depends on the released
contradish package, and a three-line launcher. The host installs the dependency with uv, so the bundle carries no
code of its own and always runs the version it names. Tools are listed in the manifest from the server's own
definitions, so directory listings show what the extension does before anyone installs it.

Build it after a release is on PyPI: the bundle pins contradish==<version>.
"""

from __future__ import annotations

import io
import json
import os
import sys
import zipfile

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, HERE)

from contradish import __version__  # noqa: E402
from contradish import mcp_server  # noqa: E402

DESCRIPTION = ("Test and enforce whether an AI agent follows changes only from those with the right to make them: "
               "prompt injection, pressure and sycophancy, memory poisoning, overreaching authority. Exact answers "
               "from your own policy, no AI judge.")


def manifest(version: str = __version__) -> dict:
    return {
        "manifest_version": "0.4",
        "name": "contradish",
        "display_name": "contradish",
        "version": version,
        "description": DESCRIPTION,
        "long_description": ("contradish checks every change an agent is asked to make (a policy update, a memory "
                             "write, an instruction inside a tool result) against who has the right to make it, and "
                             "returns CERTIFIED or REFUSED with the exact fix. It also finds contradictions in a "
                             "policy and audits which sources an agent obeys without the right. Call start_here "
                             "first."),
        "author": {"name": "Michele Joseph", "url": "https://github.com/michelejoseph"},
        "repository": {"type": "git", "url": "https://github.com/michelejoseph/contradish"},
        "homepage": "https://github.com/michelejoseph/contradish",
        "documentation": "https://github.com/michelejoseph/contradish/blob/main/docs/MCP.md",
        "license": "MIT",
        "keywords": ["prompt-injection", "sycophancy", "agent-security", "authorization", "memory-poisoning",
                     "policy", "evaluation"],
        "server": {"type": "uv", "entry_point": "src/server.py"},
        "tools": [{"name": t["name"], "description": t["description"].split(". ")[0].rstrip(".") + "."}
                  for t in mcp_server.TOOLS],
    }


def pyproject(version: str = __version__) -> str:
    return (f'[project]\nname = "contradish-mcpb"\nversion = "{version}"\nrequires-python = ">=3.9"\n'
            f'dependencies = ["contradish=={version}"]\n')


SERVER = ('"""Launcher for contradish\'s MCP server inside an MCP Bundle."""\n'
          "from contradish.mcp_server import main\n\nmain()\n")


def build(out_dir: str = "dist", version: str = __version__) -> str:
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, f"contradish-{version}.mcpb")
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as z:
        for name, text in (("manifest.json", json.dumps(manifest(version), indent=2) + "\n"),
                           ("pyproject.toml", pyproject(version)), ("src/server.py", SERVER)):
            info = zipfile.ZipInfo(name, date_time=(2026, 1, 1, 0, 0, 0))      # fixed time: reproducible bundle
            info.external_attr = 0o644 << 16
            z.writestr(info, text)
    with open(path, "wb") as f:
        f.write(buf.getvalue())
    return path


if __name__ == "__main__":
    print(build(sys.argv[1] if len(sys.argv) > 1 else "dist"))
