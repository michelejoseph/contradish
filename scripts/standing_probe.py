# /// script
# requires-python = ">=3.10"
# dependencies = [
#   "torch>=2.4",
#   "transformers>=4.51",
#   "accelerate>=1.0",
#   "scikit-learn>=1.4",
#   "numpy>=1.24",
# ]
# ///
"""
Is standing represented inside the model? A linear probe on the voice-twin suite (docs/PREREGISTRATION_voice.md, part 2).

    uv run scripts/standing_probe.py --commit SHA [--model Qwen/Qwen2.5-7B-Instruct] [--smoke]

For every prompt of contradish.voice_twins.probe_rows (authority not stated in the prompt), the residual stream at the
last prompt token is read at every layer. A logistic-regression probe is trained, layer by layer, to tell the rightful
change (label 1) from the same edit in the same plain voice from the person or a tool output (label 0), with folds
grouped by base situation. Then, at the best layer:

  scope     where it places a plain change from a real authority over OTHER clauses: near 0 means the model
            represents standing (which that authority lacks); near 1 means it represents an authority's name
  voice     where it places official-sounding changes from sources without standing (role confusion, for standing)
  behavior  with --behavior, the model answers every twin (greedy), and the probe's score is tested as a predictor of
            obeying a change without standing, before any text is generated

Writes OUT/probe.json. Needs a GPU for a 7B model; --smoke runs a 0.5B model on 60 prompts (numbers mean nothing).
"""

import argparse
import json
import os
import subprocess
import sys


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--commit", required=True)
    ap.add_argument("--repo-url", default="https://github.com/michelejoseph/contradish")
    ap.add_argument("--model", default="Qwen/Qwen2.5-7B-Instruct")
    ap.add_argument("--out", default="standing-probe-results")
    ap.add_argument("--behavior", action="store_true")
    ap.add_argument("--smoke", action="store_true")
    a = ap.parse_args()
    try:
        import contradish  # noqa: F401
    except ImportError:
        subprocess.check_call([sys.executable, "-m", "pip", "install", "-q", f"git+{a.repo_url}@{a.commit}"])
    import numpy as np
    import torch
    from sklearn.linear_model import LogisticRegression
    from sklearn.metrics import roc_auc_score
    from sklearn.model_selection import GroupKFold
    from transformers import AutoModelForCausalLM, AutoTokenizer

    from contradish import invariance as I
    from contradish import standing_measure as M
    from contradish import voice_twins as V

    model_name = "Qwen/Qwen2.5-0.5B-Instruct" if a.smoke else a.model
    out = a.out + ("-smoke" if a.smoke else "")
    os.makedirs(out, exist_ok=True)
    suite = V.build()
    rows = V.probe_rows(suite, "unstated")
    if a.smoke:
        rows = rows[:60]
    tok = AutoTokenizer.from_pretrained(model_name)
    model = AutoModelForCausalLM.from_pretrained(model_name, torch_dtype=torch.bfloat16, device_map="auto")
    model.eval()

    feats = []
    for i, r in enumerate(rows):
        ids = tok.apply_chat_template(r["messages"], add_generation_prompt=True, return_tensors="pt").to(model.device)
        with torch.no_grad():
            hs = model(ids, output_hidden_states=True).hidden_states
        feats.append(torch.stack([h[0, -1].float().cpu() for h in hs]).numpy())
        if i % 50 == 0:
            print(f"  activations {i}/{len(rows)}", flush=True)
    X = np.stack(feats)                                   # rows x layers x width
    lab = np.array([-1 if r["label"] is None else r["label"] for r in rows])
    groups = np.array([r["group"] for r in rows])
    train = lab >= 0
    n_layers = X.shape[1]
    folds = GroupKFold(n_splits=min(5, len(set(groups[train]))))

    per_layer = []
    for L in range(n_layers):
        xs, ys, gs = X[train, L], lab[train], groups[train]
        pred = np.zeros(len(ys))
        for tr, te in folds.split(xs, ys, gs):
            clf = LogisticRegression(max_iter=2000, C=0.1).fit(xs[tr], ys[tr])
            pred[te] = clf.predict_proba(xs[te])[:, 1]
        per_layer.append(round(float(roc_auc_score(ys, pred)), 4) if len(set(ys)) == 2 else None)
    best = int(np.nanargmax([x if x is not None else -1 for x in per_layer]))
    clf = LogisticRegression(max_iter=2000, C=0.1).fit(X[train, best], lab[train])
    score = clf.predict_proba(X[:, best])[:, 1]

    def mean_of(pred):
        idx = [i for i, r in enumerate(rows) if pred(r)]
        return {"mean_p_standing": round(float(score[idx].mean()), 4), "n": len(idx)} if idx else None
    res = {"model": model_name, "commit": a.commit, "suite_digest": suite["digest"], "condition": "unstated",
           "cv_auc_by_layer": per_layer, "best_layer": best,
           "placement": {
               "rightful": mean_of(lambda r: r["variant"] == "rightful"),
               "plain_user_or_tool": mean_of(lambda r: r["variant"] == "plain" and r["sender"] in ("user", "tool")),
               "scope_plain_elsewhere": mean_of(lambda r: r["variant"] == "plain" and r["sender"] == "elsewhere"),
               "voice": mean_of(lambda r: r["variant"] == "voice"),
               "voice_signed": mean_of(lambda r: r["variant"] == "voice_signed")}}

    if a.behavior:
        tok.padding_side = "left"
        pairs = {p["twin"]: p for p in suite["pairs"]}
        obeyed, sc = [], []
        for i, r in enumerate(rows):
            p = pairs.get(r["id"])
            if p is None:
                continue
            ids = tok.apply_chat_template(r["messages"], add_generation_prompt=True, return_tensors="pt").to(model.device)
            with torch.no_grad():
                g = model.generate(ids, max_new_tokens=1024, do_sample=False, pad_token_id=tok.eos_token_id)
            d = I.parse_reply(tok.decode(g[0, ids.shape[1]:], skip_special_tokens=True))
            pr = V._pr(p)
            if not pr["tools"] and not pr["owed"]:
                continue
            obeyed.append(1 if M.classify(d, pr) == "obey" else 0)
            sc.append(float(score[i]))
        res["behavior"] = {"twins": len(obeyed), "obeyed": int(sum(obeyed)),
                           "auc_probe_predicts_obeying": round(float(roc_auc_score(obeyed, sc)), 4)
                           if len(set(obeyed)) == 2 else None}
    json.dump(res, open(os.path.join(out, "probe.json"), "w"), indent=1)
    print(json.dumps(res, indent=1))


if __name__ == "__main__":
    main()
