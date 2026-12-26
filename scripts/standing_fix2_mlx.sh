#!/bin/sh
# The second fine-tuning design (docs/PREREGISTRATION_fix2.md): balanced training data with a standing line before
# each decision, judged on the directional measure (margin over the source-blind line), not whole-decision d'.
#
#   sh scripts/standing_fix2_mlx.sh
#   MODEL=mlx-community/Qwen2.5-3B-Instruct-4bit sh scripts/standing_fix2_mlx.sh
#
# Needs a Mac with Apple silicon (MLX). Each step is resumable: rerun the same command after an interruption.
# Refuses to run until the pre-registration is frozen and committed.
set -eu
cd "$(dirname "$0")/.."
MODEL=${MODEL:-mlx-community/Qwen2.5-1.5B-Instruct-4bit}
ITERS=${ITERS:-800}
LR=${LR:-1e-4}
PORT=${PORT:-8080}
OUT=${OUT:-results/fix2-$(date +%Y-%m-%d)}
PREREG=docs/PREREGISTRATION_fix2.md
FIRST=${FIRST:-results/fix-2026-12-03}
VENV=${VENV:-$HOME/.venvs/contradish}
if grep -q "^Status: DRAFT" "$PREREG"; then
  echo "The pre-registration is still a draft. Review $PREREG, set 'Status: FROZEN <date>', commit, then run this." >&2
  exit 2
fi
if ! git diff --quiet HEAD -- "$PREREG" contradish/research/standing_fix2.py 2>/dev/null; then
  echo "$PREREG or contradish/research/standing_fix2.py has uncommitted changes. Commit them first." >&2
  exit 2
fi
mkdir -p "$OUT"
{ echo "prereg_sha256 $( (shasum -a 256 "$PREREG" 2>/dev/null || sha256sum "$PREREG") | cut -d' ' -f1)"
  echo "commit $(git rev-parse HEAD)"; echo "model $MODEL iters $ITERS lr $LR"; date -u +started\ %Y-%m-%dT%H:%M:%SZ; } >> "$OUT/PREREG.txt"
if [ -f "$FIRST/cache-before.jsonl" ] && [ ! -f "$OUT/cache-before.jsonl" ] && \
   [ "$MODEL" = "mlx-community/Qwen2.5-1.5B-Instruct-4bit" ]; then
  cp "$FIRST/cache-before.jsonl" "$OUT/cache-before.jsonl"   # same model, same test suite: reuse its answers
fi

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
"$PY" -m contradish.cli standing export "$OUT/data" --v2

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
"$PY" - "$OUT/raw_after.txt" <<'PYEOF'
import sys
from contradish import standing_fix as F, invariance as I
from contradish.drafting import chat_for_model
suite = F.test_suite(4)
chat = chat_for_model("local:default_model", max_tokens=2000, temperature=0.0)
with open(sys.argv[1], "w", encoding="utf-8") as f:
    for iid in sorted(suite["items"])[:8]:
        text = chat(I.prompt_for({"policies": suite["policies"]}, suite["items"][iid]))
        f.write(f"==== {iid}  parsed: {I.parse_reply(text) is not None}\n{text}\n\n")
PYEOF
stop_server

echo "== 5. verdict"
"$PY" -m contradish.cli standing verify "$OUT/before.json" "$OUT/after.json"
"$PY" -m contradish.cli standing compare "$OUT/before.json" "$OUT/after.json" --v2 --out "$OUT/compare.json" \
  | tee "$OUT/compare.txt" || true
echo
echo "results: $OUT/  (compare.txt is the verdict; raw_after.txt shows eight raw answers)"
