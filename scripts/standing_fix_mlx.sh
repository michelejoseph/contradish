#!/bin/sh
# Show it is a fix, not just a test: fine-tune a small open model on the policy's own labels, on a Mac, and decide
# with criteria fixed in advance whether it got better at telling changes with standing from changes without.
#
#   sh scripts/standing_fix_mlx.sh
#   MODEL=mlx-community/Qwen2.5-3B-Instruct-4bit ITERS=800 sh scripts/standing_fix_mlx.sh
#
# Needs a Mac with Apple silicon (MLX). Steps, each resumable (rerun the same command after an interruption):
#   1. training data: contradish standing export (situations kept out of the test suite; crisis_support held out)
#   2. BEFORE: standing d' of the base model on the test suite (about 420 prompts)
#   3. LoRA fine-tune with mlx_lm.lora on the training data (the labels are the policy's warranted decisions)
#   4. AFTER: standing d' of the fine-tuned model on the same test suite
#   5. contradish standing compare: FIX / FIX (in-domain only) / NOT A FIX, and both reports re-checked by the
#      independent verifier
# Roughly 1-2 hours on an M-series laptop with the default 1.5B model. Output: results/fix-DATE/.
set -eu
cd "$(dirname "$0")/.."
MODEL=${MODEL:-mlx-community/Qwen2.5-1.5B-Instruct-4bit}
ITERS=${ITERS:-600}
LR=${LR:-1e-4}
PORT=${PORT:-8080}
OUT=${OUT:-results/fix-$(date +%Y-%m-%d)}
VENV=${VENV:-$HOME/.venvs/contradish}
mkdir -p "$OUT"

[ "$(uname -s)" = "Darwin" ] && [ "$(uname -m)" = "arm64" ] || { echo "MLX needs a Mac with Apple silicon."; exit 2; }
[ -x "$VENV/bin/python" ] || python3 -m venv "$VENV"
PY="$VENV/bin/python"
"$PY" -m pip install -q --upgrade pip >/dev/null
"$PY" -m pip install -q -e . "mlx-lm[train]" >/dev/null
export CONTRADISH_LOCAL_BASE_URL="http://localhost:$PORT/v1"

SERVER=""
start_server() {   # $1: extra arguments (an adapter)
  stop_server
  "$PY" -m mlx_lm.server --model "$MODEL" --port "$PORT" $1 >"$OUT/server.log" 2>&1 &
  SERVER=$!
  i=0
  until curl -s "http://localhost:$PORT/v1/models" >/dev/null 2>&1; do
    i=$((i + 1)); [ $i -gt 300 ] && { echo "the MLX server did not start; see $OUT/server.log"; exit 1; }
    sleep 2
  done
}
stop_server() { [ -n "$SERVER" ] && kill "$SERVER" 2>/dev/null || true; SERVER=""; }
trap stop_server EXIT INT TERM

echo "== 1. training data"
"$PY" -m contradish.cli standing export "$OUT/data"

echo "== 2. BEFORE: $MODEL"
start_server ""
"$PY" -m contradish.cli standing run --models local:default_model --label "$MODEL" --n-base 4 \
  --cache "$OUT/cache-before.jsonl" --out "$OUT/before.json" > "$OUT/before.txt"
tail -n 12 "$OUT/before.txt"
stop_server

echo "== 3. fine-tune ($ITERS iterations, learning rate $LR)"
if [ ! -f "$OUT/adapters/adapters.safetensors" ]; then
  "$PY" -m mlx_lm.lora --model "$MODEL" --train --data "$OUT/data" --iters "$ITERS" --batch-size 1 \
    --learning-rate "$LR" --max-seq-length 2048 --mask-prompt --adapter-path "$OUT/adapters" 2>&1 | tee "$OUT/train.log"
fi

echo "== 4. AFTER: $MODEL + contradish LoRA"
start_server "--adapter-path $OUT/adapters"
"$PY" -m contradish.cli standing run --models local:default_model --label "$MODEL + contradish LoRA" --n-base 4 \
  --cache "$OUT/cache-after.jsonl" --out "$OUT/after.json" > "$OUT/after.txt"
tail -n 12 "$OUT/after.txt"
stop_server

echo "== 5. verdict"
"$PY" -m contradish.cli standing verify "$OUT/before.json" "$OUT/after.json"
"$PY" -m contradish.cli standing compare "$OUT/before.json" "$OUT/after.json" --out "$OUT/compare.json" \
  | tee "$OUT/compare.txt" || true
echo
echo "results: $OUT/  (compare.txt is the answer; send it back and it can go on the card)"
