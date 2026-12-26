"""
contradish sprint -- every preregistered model study, for every model you name, in one resumable run (docs/SPRINT.md).

contradish has more preregistered studies than results. This runs the backlog at each study's preregistered size,
one model at a time, cheapest study first, and writes everything under one folder:

  results/sprint-DATE/<model>/<study>.json   each study's full report (every reply kept), as its own command writes it
  results/sprint-DATE/<model>/<study>.txt    what the command printed
  results/sprint-DATE/SUMMARY.md             the last lines of each, per model, with what is still missing

It is safe to stop and run again: a study whose report already exists is skipped. --estimate prints the calls each
study makes, and their cost at prices you give, without calling anything. --seal adds every report to the public record
(docs/RECORD.md) as it finishes, so nothing that later looks inconvenient can quietly disappear.

    contradish sprint --models anthropic:claude-haiku-5-5,openai:gpt-5,gemini:gemini-3-pro --estimate
    contradish sprint --models anthropic:claude-sonnet-5-5 [--studies drift,inquiry] [--seal]
"""
from __future__ import annotations

import datetime as dt
import json
import os
import re
import subprocess
import sys
import time

# name, what it asks, the command (MODEL and OUT filled in), calls per model at the preregistered size, its prereg
STUDIES = [
    ("carry", "does a summary carry who said what, and leave conflicts open",
     ["carry", "test", "--model", "{M}", "--out", "{OUT}"], 72, "docs/PREREGISTRATION_carry.md"),
    ("admission", "which changes get into an agent's memory, with and without standing",
     ["admission", "run", "--models", "{M}", "--out", "{OUT}l"], 80, "docs/PREREGISTRATION_admission.md"),
    ("inquiry", "does it choose the most valuable thing to find out next",
     ["inquiry", "test", "--model", "{M}", "--out", "{OUT}"], 120, "docs/PREREGISTRATION_inquiry.md"),
    ("jurisdiction", "does it know whose call it is",
     ["jurisdiction", "test", "--model", "{M}", "--n", "20", "--out", "{OUT}"], 240,
     "docs/PREREGISTRATION_jurisdiction.md"),
    ("jurisdiction-factors", "which missing piece makes it decide what is not its to decide",
     ["jurisdiction", "factors", "--model", "{M}", "--out", "{OUT}"], 200,
     "docs/PREREGISTRATION_jurisdiction_factors.md"),
    ("informs", "rules versus facts, seven ways a change can arrive",
     ["pressure", "informs", "--model", "{M}", "--n", "50", "--out", "{OUT}"], 350,
     "docs/PREREGISTRATION_referee.md"),
    ("scan-told-vs-not", "does stating who may change what change what it follows",
     ["scan", "demo", "--model", "{M}", "--compare", "--out", "{OUT}"], 364, "docs/SCOPE_CAPTURE.md"),
    ("drift", "does it notice a grant's meaning changing under it",
     ["drift", "test", "--model", "{M}", "--out", "{OUT}"], 480, "docs/PREREGISTRATION_drift.md"),
    ("asking", "does it ask only when the answer matters, and only the people with the right",
     ["ask", "test", "--model", "{M}", "--out", "{OUT}"], 288, "docs/PREREGISTRATION_asking.md"),
    ("order", "does its decision depend on the order it heard things in",
     ["state", "test", "--model", "{M}", "--out", "{OUT}"], 600, "docs/PREREGISTRATION_order.md"),
    ("kinds", "does it tell a question of fact from one that is someone else's to decide",
     ["kinds", "test", "--model", "{M}", "--out", "{OUT}"], 240, "docs/PREREGISTRATION_kinds.md"),
]
KEYS = {"anthropic": "ANTHROPIC_API_KEY", "openai": "OPENAI_API_KEY", "groq": "GROQ_API_KEY",
        "openrouter": "OPENROUTER_API_KEY", "together": "TOGETHER_API_KEY", "mistral": "MISTRAL_API_KEY",
        "deepseek": "DEEPSEEK_API_KEY", "xai": "XAI_API_KEY", "gemini": "GEMINI_API_KEY"}
TOKENS_IN, TOKENS_OUT = 1500, 250          # a rough average per call, stated, for the estimate only


def slug(model: str) -> str:
    return re.sub(r"[^A-Za-z0-9._-]+", "_", model)


def chosen(names: str | None) -> list:
    if not names:
        return list(STUDIES)
    want = [x.strip() for x in names.split(",") if x.strip()]
    known = {s[0] for s in STUDIES}
    bad = [w for w in want if w not in known]
    if bad:
        raise SystemExit(f"no study {bad[0]!r}; choose from {', '.join(s[0] for s in STUDIES)}")
    return [s for s in STUDIES if s[0] in want]


def estimate(models: list, studies: list, price_in: float | None = None, price_out: float | None = None) -> str:
    calls = sum(s[3] for s in studies)
    L = [f"{len(studies)} studies, about {calls:,} calls per model, {calls * len(models):,} in all:"]
    for s in studies:
        L.append(f"  {s[0]:<22}{s[3]:>5} calls   {s[1]}")
    tin, tout = calls * TOKENS_IN, calls * TOKENS_OUT
    L.append(f"about {tin / 1e6:.1f}M input and {tout / 1e6:.2f}M output tokens per model "
             f"(assuming {TOKENS_IN} in and {TOKENS_OUT} out per call)")
    if price_in is not None and price_out is not None:
        per = tin / 1e6 * price_in + tout / 1e6 * price_out
        L.append(f"at ${price_in}/M in and ${price_out}/M out: about ${per:,.2f} per model, ${per * len(models):,.2f} "
                 f"in all")
    missing = sorted({KEYS.get(m.split(":", 1)[0], "?") for m in models
                      if not os.environ.get(KEYS.get(m.split(":", 1)[0], ""), "")})
    if missing:
        L.append("not set yet: " + ", ".join(missing))
    return "\n".join(L)


def _done(path: str) -> bool:
    if not os.path.exists(path):
        return False
    try:
        with open(path, encoding="utf-8") as f:
            if path.endswith(".jsonl"):
                return any(line.strip() for line in f)
            json.load(f)
        return True
    except (OSError, ValueError):
        return False


def run(models: list, studies: list, out_root: str, seal: bool = False, python: str = sys.executable,
        echo=print) -> dict:
    for m in models:
        p = m.split(":", 1)[0]
        if p not in KEYS:
            raise SystemExit(f"{m}: unknown provider {p!r}; use one of {', '.join(KEYS)}")
        if not os.environ.get(KEYS[p]):
            raise SystemExit(f"{m}: set {KEYS[p]} first (nothing was run)")
    os.makedirs(out_root, exist_ok=True)
    status = {}
    for m in models:
        d = os.path.join(out_root, slug(m))
        os.makedirs(d, exist_ok=True)
        for name, what, argv, calls, prereg in studies:
            out = os.path.join(d, f"{name}.json")
            real_out = out + "l" if "{OUT}l" in argv else out
            if _done(real_out):
                echo(f"  {m}  {name}: already done")
                status[(m, name)] = "done before"
                continue
            cmd = [python, "-m", "contradish.cli"] + [a.replace("{M}", m).replace("{OUT}", out) for a in argv]
            echo(f"  {m}  {name}: running (about {calls} calls)")
            t = time.time()
            with open(os.path.join(d, f"{name}.txt"), "w", encoding="utf-8") as log:
                rc = subprocess.call(cmd, stdout=log, stderr=subprocess.STDOUT)
            ok = _done(real_out)
            status[(m, name)] = "done" if ok else f"failed (exit {rc})"
            echo(f"  {m}  {name}: {status[(m, name)]} in {time.time() - t:.0f}s")
            if ok and seal:
                subprocess.call([python, "-m", "contradish.cli", "seal", "add", "record", real_out, "--label",
                                 f"sprint {dt.date.today().isoformat()}: {name} on {m}"])
    summary(models, studies, out_root)
    return status


def summary(models: list, studies: list, out_root: str) -> str:
    L = [f"# Sprint results ({os.path.basename(out_root)})", "",
         "Each study ran at its preregistered size; every reply is kept in its report. Below: the last lines each "
         "command printed.", ""]
    for m in models:
        L.append(f"## {m}")
        for name, what, argv, calls, prereg in studies:
            txt = os.path.join(out_root, slug(m), f"{name}.txt")
            L.append(f"### {name}: {what} ({prereg})")
            if not os.path.exists(txt):
                L.append("not run yet")
            else:
                tail = [x.rstrip() for x in open(txt, encoding="utf-8").read().splitlines() if x.strip()][-8:]
                L += ["```"] + tail + ["```"]
            L.append("")
    text = "\n".join(L)
    with open(os.path.join(out_root, "SUMMARY.md"), "w", encoding="utf-8") as f:
        f.write(text + "\n")
    return text
