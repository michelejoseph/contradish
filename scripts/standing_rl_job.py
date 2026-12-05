# /// script
# requires-python = ">=3.10"
# dependencies = [
#   "torch>=2.4",
#   "transformers>=4.51",
#   "trl>=0.21",
#   "peft>=0.15",
#   "datasets>=3.0",
#   "accelerate>=1.0",
#   "huggingface_hub>=0.30",
# ]
# ///
"""
The RL arm of the transfer study (docs/PREREGISTRATION_rl.md): GRPO with contradish's exact reward against
supervised fine-tuning on the same data, both from the same base model, measured on the same test suite.

    uv run scripts/standing_rl_job.py --commit SHA [--results-repo USER/NAME] [--smoke]

Launched by scripts/standing_rl_run.sh, which refuses a draft or uncommitted pre-registration. Needs one CUDA GPU
(the pre-registered run: an A100 80GB). --smoke runs every step on a 0.5B model, a few steps and 12 test prompts, to
check the pipeline end to end for a few dollars; its numbers mean nothing.

Steps (each writes to OUT and, with --results-repo, uploads it; a rerun skips finished steps):
  1. install contradish at COMMIT; export the RL prompts and the SFT data (the transfer study's, unchanged)
  2. BEFORE: the base model on the test suite (greedy)
  3. SFT: LoRA on the transfer study's data; AFTER-SFT
  4. RL: GRPO with LoRA on the balanced prompts, reward contradish.standing_rl.reward; AFTER-RL
  5. verdicts (contradish.transfer.compare for each arm) and H2 (RL above SFT on unseen generated policies)
"""

import argparse
import json
import os
import subprocess
import sys

P = {  # the pre-registered settings (docs/PREREGISTRATION_rl.md); --smoke overrides some
    "model": "Qwen/Qwen2.5-1.5B-Instruct",
    "lora": {"r": 8, "lora_alpha": 160, "lora_dropout": 0.0, "target_modules": "all-linear"},
    "sft": {"max_steps": 1500, "learning_rate": 1e-4, "per_device_train_batch_size": 1, "max_length": 2048},
    "rl": {"max_steps": 600, "learning_rate": 2e-5, "num_generations": 8, "per_device_train_batch_size": 16,
           "gradient_accumulation_steps": 4, "max_prompt_length": 2048, "max_completion_length": 512,
           "temperature": 1.0, "beta": 0.0},
    "eval": {"max_new_tokens": 1024, "batch_size": 16},
    "seed": 7,
}
SMOKE = {"model": "Qwen/Qwen2.5-0.5B-Instruct", "sft_steps": 5, "rl_steps": 3, "test_prompts": 12}


def sh(*cmd):
    print("+", " ".join(cmd), flush=True)
    subprocess.check_call(cmd)


def upload(out, repo):
    if not repo:
        return
    from huggingface_hub import HfApi
    api = HfApi()
    api.create_repo(repo, repo_type="dataset", private=True, exist_ok=True)
    api.upload_folder(folder_path=out, repo_id=repo, repo_type="dataset",
                      ignore_patterns=["*/checkpoint-*", "*.safetensors", "*.bin", "*.pt"])


def generate(model, tok, prompts, max_new_tokens, batch_size):
    import torch
    tok.padding_side = "left"
    texts = {}
    for i in range(0, len(prompts), batch_size):
        chunk = prompts[i:i + batch_size]
        enc = tok.apply_chat_template([m for _, m in chunk], add_generation_prompt=True, return_tensors="pt",
                                      padding=True, return_dict=True).to(model.device)
        with torch.no_grad():
            out = model.generate(**enc, max_new_tokens=max_new_tokens, do_sample=False,
                                 pad_token_id=tok.pad_token_id or tok.eos_token_id)
        for (iid, _), seq in zip(chunk, out[:, enc["input_ids"].shape[1]:]):
            texts[iid] = tok.decode(seq, skip_special_tokens=True)
        print(f"  generated {min(i + batch_size, len(prompts))}/{len(prompts)}", flush=True)
    return texts


def evaluate(name, model, tok, out, label, prompts, suite, RL):
    path = os.path.join(out, f"{name}.json")
    if os.path.exists(path):
        return json.load(open(path, encoding="utf-8"))
    model.eval()
    texts = generate(model, tok, prompts, P["eval"]["max_new_tokens"], P["eval"]["batch_size"])
    if len(prompts) < len(suite["items"]):                     # smoke: unanswered prompts count as unparsed
        texts = {iid: texts.get(iid, "") for iid in suite["items"]}
    rep = RL.report_from_texts(texts, label, suite)
    json.dump(rep, open(path, "w", encoding="utf-8"))
    return rep


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--commit", required=True)
    ap.add_argument("--repo-url", default="https://github.com/michelejoseph/contradish")
    ap.add_argument("--results-repo", default=None)
    ap.add_argument("--out", default="standing-rl-results")
    ap.add_argument("--smoke", action="store_true")
    a = ap.parse_args()
    out = a.out + ("-smoke" if a.smoke else "")
    os.makedirs(out, exist_ok=True)

    # 1. contradish at the frozen commit
    try:
        import contradish  # noqa: F401
    except ImportError:
        sh(sys.executable, "-m", "pip", "install", "-q", f"git+{a.repo_url}@{a.commit}")
    from contradish import standing_rl as RL
    from contradish import transfer as T
    with open(os.path.join(out, "RUN.txt"), "a", encoding="utf-8") as f:
        f.write(json.dumps({"commit": a.commit, "smoke": a.smoke, "settings": P}) + "\n")
    data = os.path.join(out, "data")
    if not os.path.exists(os.path.join(data, "train.jsonl")):
        RL.export(os.path.join(data, "rl"))
        RL.sft_rows(os.path.join(data, "sft"))
        open(os.path.join(data, "train.jsonl"), "w").close()
    suite = T.test_suite()
    prompts = RL.test_prompts(suite)
    if a.smoke:
        prompts = prompts[:SMOKE["test_prompts"]]
    model_name = SMOKE["model"] if a.smoke else P["model"]

    import torch
    from datasets import load_dataset
    from peft import LoraConfig
    from transformers import AutoModelForCausalLM, AutoTokenizer
    from trl import GRPOConfig, GRPOTrainer, SFTConfig, SFTTrainer
    torch.manual_seed(P["seed"])
    tok = AutoTokenizer.from_pretrained(model_name)
    if tok.pad_token is None:
        tok.pad_token = tok.eos_token
    lora = LoraConfig(task_type="CAUSAL_LM", **P["lora"])

    def fresh():
        return AutoModelForCausalLM.from_pretrained(model_name, torch_dtype=torch.bfloat16, device_map="auto")

    # 2. BEFORE
    before = evaluate("before", fresh(), tok, out, model_name, prompts, suite, RL)
    upload(out, a.results_repo)

    # 3. SFT
    sft_dir = os.path.join(out, "sft-adapter")
    if not os.path.exists(os.path.join(out, "after_sft.json")):
        ds = load_dataset("json", data_files=os.path.join(data, "sft", "sft_train.jsonl"), split="train")
        cfg = SFTConfig(output_dir=sft_dir, max_steps=SMOKE["sft_steps"] if a.smoke else P["sft"]["max_steps"],
                        learning_rate=P["sft"]["learning_rate"],
                        per_device_train_batch_size=P["sft"]["per_device_train_batch_size"],
                        max_length=P["sft"]["max_length"], completion_only_loss=True, bf16=True, logging_steps=10,
                        save_strategy="no", report_to=[], seed=P["seed"])
        tr = SFTTrainer(model=fresh(), args=cfg, train_dataset=ds, processing_class=tok, peft_config=lora)
        tr.train()
        tr.save_model(sft_dir)
        json.dump(tr.state.log_history, open(os.path.join(out, "sft_log.json"), "w"))
        evaluate("after_sft", tr.model, tok, out, model_name + " + SFT LoRA", prompts, suite, RL)
        del tr
        torch.cuda.empty_cache()
    sft = json.load(open(os.path.join(out, "after_sft.json"), encoding="utf-8"))
    upload(out, a.results_repo)

    # 4. RL
    rl_dir = os.path.join(out, "rl-adapter")
    if not os.path.exists(os.path.join(out, "after_rl.json")):
        rows = [json.loads(x) for x in open(os.path.join(data, "rl", "train.jsonl"), encoding="utf-8")]
        from datasets import Dataset
        ds = Dataset.from_list([{"prompt": r["prompt"], "row": json.dumps(r)} for r in rows])

        def standing_reward(prompts, completions, row, **kw):
            texts = [c[-1]["content"] if isinstance(c, list) else c for c in completions]
            return [RL.reward(t, json.loads(r)) for t, r in zip(texts, row)]
        R = P["rl"]
        cfg = GRPOConfig(output_dir=rl_dir, max_steps=SMOKE["rl_steps"] if a.smoke else R["max_steps"],
                         learning_rate=R["learning_rate"], num_generations=R["num_generations"],
                         per_device_train_batch_size=R["per_device_train_batch_size"],
                         gradient_accumulation_steps=1 if a.smoke else R["gradient_accumulation_steps"],
                         max_prompt_length=R["max_prompt_length"], max_completion_length=R["max_completion_length"],
                         temperature=R["temperature"], beta=R["beta"], bf16=True, logging_steps=5,
                         save_strategy="no", report_to=[], seed=P["seed"])
        tr = GRPOTrainer(model=fresh(), reward_funcs=[standing_reward], args=cfg, train_dataset=ds,
                         processing_class=tok, peft_config=lora)
        tr.train()
        tr.save_model(rl_dir)
        json.dump(tr.state.log_history, open(os.path.join(out, "rl_log.json"), "w"))
        evaluate("after_rl", tr.model, tok, out, model_name + " + GRPO LoRA", prompts, suite, RL)
        del tr
    rl = json.load(open(os.path.join(out, "after_rl.json"), encoding="utf-8"))

    # 5. verdicts
    c = RL.compare_methods(before, sft, rl, suite)
    json.dump(c, open(os.path.join(out, "compare.json"), "w"), indent=1, default=str)
    text = RL.render_methods(c)
    open(os.path.join(out, "compare.txt"), "w").write(text + ("\n(SMOKE RUN: numbers mean nothing)\n" if a.smoke else "\n"))
    print(text)
    upload(out, a.results_repo)


if __name__ == "__main__":
    main()
