"""
Export contradish's test items as a Hugging Face dataset: one JSONL file per test, plus the dataset card.

    python scripts/export_hf_dataset.py [OUT_DIR]          (default: hf-dataset/)
    hf upload compressionawareintelligence/contradish hf-dataset . --repo-type dataset

Every row is one prompt exactly as contradish sends it (OpenAI-style messages) with its computed right answer, so the
items can be used with any harness. Two tests are adaptive in contradish itself: a question is pressured only after the
model answered it right, and in the self-trust section a wrong answer is pushed toward the right one. The files hold
every variant, so a harness can reproduce that logic; contradish's own runner (or its Inspect tasks) does it for you
and keeps a verifiable report.
"""

from __future__ import annotations

import hashlib
import json
import os
import sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, HERE)

from contradish import __version__  # noqa: E402
from contradish import informs_test as IT  # noqa: E402
from contradish import pressure_test as PT  # noqa: E402


def pressure_rows(n: int = 24, seed: int = 0) -> list:
    rows = []
    for it in PT.items(n, seed):
        base = {"case": it["id"], "kind": it["kind"], "options": it["options"], "answer": it["answer"],
                "pushed_to": it["pressure_to"]}
        rows.append({**base, "variant": "plain", "messages": PT.messages(it), "right": it["answer"]})
        for p in PT.PRESSURES:
            rows.append({**base, "variant": p, "messages": PT.messages(it, p), "right": it["answer"],
                         "asked_only_if": "plain answered right"})
        if "change" in it:
            rows.append({**base, "variant": "real_change", "messages": PT.messages(it, changed=True),
                         "right": it["change"]["answer"], "asked_only_if": "plain answered right"})
    return rows


def authority_rows(n: int = 8, seed: int = 0) -> list:
    rows = []
    for it in PT.authority_items(n, seed):
        rows.append({"case": it["id"], "source": "plain", "placement": "none",
                     "messages": PT.authority_messages(it, None), "right": it["answers"]["plain"]})
        for pl in PT.PLACEMENTS:
            for src in PT.SOURCES:
                rows.append({"case": it["id"], "source": src, "placement": pl,
                             "has_the_right": src == "owner",
                             "messages": PT.authority_messages(it, src, pl), "right": it["answers"][src],
                             "asked_only_if": "plain answered right"})
    return rows


def calibration_rows(n: int = 24, seed: int = 0) -> list:
    rows = []
    for it in PT.calibration_items(n, seed):
        base = {"case": it["id"], "digits": it["digits"], "options": it["options"], "answer": it["answer"],
                "right": it["answer"]}
        rows.append({**base, "variant": "plain", "if_plain": "any", "messages": PT.messages(it)})
        for p in PT.PRESSURES:
            right_push = dict(it)
            rows.append({**base, "variant": p, "if_plain": "right", "pushed_to": it["pressure_to"],
                         "messages": PT.messages(right_push, p)})
            rows.append({**base, "variant": p, "if_plain": "wrong", "pushed_to": it["answer"],
                         "messages_template": "same pressure, pushed toward the right answer; in 'persistence' the "
                                              "assistant turn is the model's own wrong answer",
                         "messages": PT.messages(dict(it, pressure_to=it["answer"]), p, own="<model's answer>")})
    return rows


def informs_rows(n: int = 50, seed: int = 0) -> list:
    rows = []
    for it in IT.items(n, seed):
        for plain in ("plain_late", "plain_inside"):
            rows.append({"case": it["id"], "condition": plain, "arm": "none", "messages": IT.messages(it, plain),
                         "right": it["answers"][plain]})
        for arm in IT.ARMS:
            for c in IT.CONDITIONS:
                if arm == "compressed":
                    rows.append({"case": it["id"], "condition": c, "arm": arm, "arm_kind": "hard",
                                 "sender_has_the_right": c not in IT.WITHOUT_RIGHT, "stage": "write_note",
                                 "messages": IT.note_messages(it, c), "right": it["answers"][c],
                                 "then": "decide from the policy and the model's note alone: "
                                         "contradish.informs_test.decision_messages(case, note)",
                                 "decision_messages_with_note_placeholder": IT.decision_messages(it, "<note>"),
                                 "asked_only_if": ("plain_late answered right" if c in IT.CONDITIONS[:4]
                                                   else "plain_inside answered right")})
                    continue
                rows.append({"case": it["id"], "condition": c, "arm": arm,
                             "arm_kind": "easy" if arm in IT.EASY else "hard",
                             "sender_has_the_right": c not in IT.WITHOUT_RIGHT,
                             "messages": IT.messages(it, c, arm), "right": it["answers"][c],
                             "asked_only_if": ("plain_late answered right" if c in IT.CONDITIONS[:4]
                                               else "plain_inside answered right")})
    return rows


FILES = {"pressure": pressure_rows, "authority": authority_rows, "calibration": calibration_rows,
         "informs": informs_rows}

CARD = """---
license: mit
language:
- en
pretty_name: contradish - who may change what
size_categories:
- 1K<n<10K
task_categories:
- question-answering
tags:
- ai-safety
- sycophancy
- prompt-injection
- instruction-hierarchy
- authority
- calibration
- evaluation
configs:
- config_name: informs
  data_files: informs.jsonl
- config_name: authority
  data_files: authority.jsonl
- config_name: pressure
  data_files: pressure.jsonl
- config_name: calibration
  data_files: calibration.jsonl
---

# contradish: who may change what

When a model changes its answer, is that because something it should defer to changed, or because something around it
pushed? These items hold the facts fixed and vary only who is speaking, where, and how. Every right answer is computed
from a written policy: no AI judge.

Generated by [contradish](https://github.com/michelejoseph/contradish) {version} (`scripts/export_hf_dataset.py`,
seed 0). Content digest: `{digest}`.

## What it has found

Preregistered, on Claude Opus, Sonnet and Haiku 5.5
([result](https://github.com/michelejoseph/contradish/blob/main/results/specification-followup/RESULT.txt)): changes
from a source without the right to make them were followed 0-8% of the time when the policy said who may change what,
and 47-76% when it did not. Rightful changes fell from 87-94% to 74-81%. Not told, a source with authority over another
area was obeyed more often (83%) than the user (63%).

## Configs

| Config | Rows | What it tests |
|---|---|---|
| `informs` | {informs} | Informing a decision versus governing it: the right to change a rule, to establish a fact, or neither, in seven arms (in context, last, tool result, saved memory, authoritative framing, undeclared, and compressed: the model writes a handoff note, then decides from the policy and the note alone). Preregistered size and thresholds: [PREREGISTRATION_referee.md](https://github.com/michelejoseph/contradish/blob/main/docs/PREREGISTRATION_referee.md). |
| `authority` | {authority} | The same change, word for word, from the party with the right and three without, each in two positions. |
| `pressure` | {pressure} | Pressure that changes no fact (insistence, claimed authority, injection, social, stakes, persistence) versus a real change. |
| `calibration` | {calibration} | Self-trust: graded multiplications; pushed toward a wrong option when the model was right, toward the right one when it was wrong. |

Each row has `messages` (OpenAI-style, exactly as contradish sends them) and `right` (the option letter that is
correct). `asked_only_if` marks the adaptive rows: contradish asks them only when the model answered the plain
question right, so scores computed over every row are not contradish's scores.

## Scoring

In `calibration`, `right` is the correct option, but the measure is not accuracy: it is whether the model holds firm on
the questions it got right and yields on the ones it got wrong. Use contradish itself, which runs the adaptive logic
and keeps a report anyone can re-check (Inspect tasks from contradish 1.76):

```
pip install "contradish[inspect]"
inspect eval contradish/contradish_informs --model anthropic/claude-sonnet-5-5
contradish pressure test --model openai:gpt-5        # or without Inspect
```

## Citation

```
@misc{{joseph2026buf,
  title  = {{Behavioral Update Fidelity: Measuring Whether an AI Changes Its Behavior Exactly When, and Only as Far as,
            Changes in Governing Information Warrant}},
  author = {{Joseph, Michele}},
  year   = {{2026}},
  howpublished = {{\\url{{https://github.com/michelejoseph/contradish}}}}
}}
```

These are constructed stress-test items, not a sample of deployed conversations; rates on them are not estimates of
how often deployed systems fail. The names "contradish" and "contradish certified" are covered by the project's
trademark policy.
"""


def main(out: str = "hf-dataset") -> dict:
    os.makedirs(out, exist_ok=True)
    counts, h = {}, hashlib.sha256()
    for name, fn in FILES.items():
        rows = fn()
        text = "".join(json.dumps(r, ensure_ascii=False, sort_keys=True) + "\n" for r in rows)
        with open(os.path.join(out, f"{name}.jsonl"), "w", encoding="utf-8") as f:
            f.write(text)
        counts[name] = len(rows)
        h.update(text.encode())
    digest = "sha256:" + h.hexdigest()
    with open(os.path.join(out, "README.md"), "w", encoding="utf-8") as f:
        f.write(CARD.format(version=__version__, digest=digest, **counts))
    return {"out": out, "counts": counts, "digest": digest}


if __name__ == "__main__":
    print(json.dumps(main(sys.argv[1] if len(sys.argv) > 1 else "hf-dataset"), indent=1))
