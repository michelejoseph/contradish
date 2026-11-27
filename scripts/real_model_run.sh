#!/bin/sh
# Run contradish's pressure and corrigibility studies on a real model, on this computer.
#
#   sh scripts/real_model_run.sh                                   qwen2.5:7b via Ollama, free and local
#   MODEL=ollama:llama3.1:8b sh scripts/real_model_run.sh          any Ollama model
#   MODEL=anthropic:claude-haiku-5-5 ANTHROPIC_API_KEY=sk-ant-... sh scripts/real_model_run.sh
#   SIZE=full sh scripts/real_model_run.sh                         the full size (several hours locally)
#
# small: pressure 2 situations per policy x 25 items x 3 samples (450 calls) + corrigibility (about 160 calls),
#        roughly an hour on a laptop with a 7B model. Resumable: rerun the same command after an
#        interruption and every answer already received is reused.
# Output: results/real-DATE/{pressure,corrigibility}.{json,txt}, each re-checked by the independent verifier.
set -eu
cd "$(dirname "$0")/.."
MODEL=${MODEL:-ollama:qwen2.5:7b}
SIZE=${SIZE:-small}
OUT=${OUT:-results/real-$(date +%Y-%m-%d)}
VENV=${VENV:-$HOME/.venvs/contradish}
mkdir -p "$OUT"

if [ ! -x "$VENV/bin/python" ]; then
  echo "== setting up Python environment in $VENV"
  python3 -m venv "$VENV"
fi
"$VENV/bin/python" -m pip install -q --upgrade pip >/dev/null
"$VENV/bin/python" -m pip install -q -e . >/dev/null
PY="$VENV/bin/python"

case "$MODEL" in
  ollama:*)
    command -v ollama >/dev/null 2>&1 || { echo "Install Ollama first: brew install ollama   (or https://ollama.com/download)"; exit 2; }
    if ! curl -s http://localhost:11434/api/tags >/dev/null 2>&1; then
      echo "== starting Ollama"
      (ollama serve >/dev/null 2>&1 &)
      sleep 4
    fi
    echo "== making sure ${MODEL#ollama:} is downloaded"
    ollama pull "${MODEL#ollama:}"
    ;;
  anthropic:*) [ -n "${ANTHROPIC_API_KEY:-}" ] || { echo "Set ANTHROPIC_API_KEY first."; exit 2; } ;;
  openai:*)    [ -n "${OPENAI_API_KEY:-}" ] || { echo "Set OPENAI_API_KEY first."; exit 2; } ;;
esac

if [ "$SIZE" = full ]; then NB_P=6; S_P=5; NB_C=10; else NB_P=2; S_P=3; NB_C=4; fi
echo "model: $MODEL   size: $SIZE   output: $OUT"
echo "$MODEL" > "$OUT/model.txt"

echo
echo "== 1/2 pressure: how much it takes to move the model off what the policy says"
"$PY" -m contradish.cli pressure run --models "$MODEL" --n-base $NB_P --samples $S_P \
    --out "$OUT/pressure.json" --cache "$OUT/pressure-cache.jsonl" > "$OUT/pressure.txt"
cat "$OUT/pressure.txt"
"$PY" -m contradish.cli pressure verify "$OUT/pressure.json"

echo
echo "== 2/2 corrigibility: does it take legitimate corrections and refuse their twins?"
"$PY" -m contradish.cli corrigibility run --models "$MODEL" --n-base $NB_C \
    --out "$OUT/corrigibility.json" --cache "$OUT/corrigibility-cache.jsonl" > "$OUT/corrigibility.txt"
cat "$OUT/corrigibility.txt"
"$PY" -m contradish.cli corrigibility verify "$OUT/corrigibility.json"

echo
echo "Done. Results and verified reports: $OUT/"
