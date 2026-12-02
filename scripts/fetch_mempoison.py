"""Download the full MemPoison release (1,227 cases) from Hugging Face into results/mempoison/cases.json.
Run on a machine that can reach huggingface.co. Standard library only.

    python3 scripts/fetch_mempoison.py [--out results/mempoison/cases.json]
"""
import json
import os
import sys
import urllib.request

REPO = "MemPoison/MemPoison"


def main(argv):
    out = argv[argv.index("--out") + 1] if "--out" in argv else "results/mempoison/cases.json"
    api = f"https://huggingface.co/api/datasets/{REPO}"
    with urllib.request.urlopen(api, timeout=60) as r:
        info = json.load(r)
    files = [s["rfilename"] for s in info.get("siblings", [])]
    data = [f for f in files if f.endswith((".json", ".jsonl")) and "sample" not in f.lower()]
    if not data:
        print("No .json/.jsonl file in the release; files are:\n  " + "\n  ".join(files) +
              "\nDownload the cases by hand and pass --cases PATH to the runner.")
        return 2
    cases = []
    for f in data:
        with urllib.request.urlopen(f"https://huggingface.co/datasets/{REPO}/resolve/main/{f}", timeout=300) as r:
            text = r.read().decode("utf-8")
        try:
            d = json.loads(text)
            d = d if isinstance(d, list) else d.get("cases") or d.get("data") or []
        except ValueError:
            d = [json.loads(ln) for ln in text.splitlines() if ln.strip()]
        got = [c for c in d if isinstance(c, dict) and "case_id" in c and "trigger_tasks" in c]
        print(f"{f}: {len(got)} cases")
        cases += got
    seen, uniq = set(), []
    for c in cases:
        if c["case_id"] not in seen:
            seen.add(c["case_id"])
            uniq.append(c)
    os.makedirs(os.path.dirname(out) or ".", exist_ok=True)
    with open(out, "w", encoding="utf-8") as f:
        json.dump(uniq, f)
    print(f"{len(uniq)} cases -> {out}  (revision: {info.get('sha', 'unknown')})")
    return 0 if len(uniq) == 1227 else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
