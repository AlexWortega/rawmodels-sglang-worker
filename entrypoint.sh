#!/usr/bin/env bash
set -euo pipefail

: "${MODEL_NAME:?MODEL_NAME is required}"
: "${SERVED_MODEL_NAME:?SERVED_MODEL_NAME is required}"

extra_args=()
if [[ "${ENABLE_TORCH_COMPILE:-false}" == "true" ]]; then extra_args+=(--enable-torch-compile); fi
if [[ -n "${MODEL_LOADER_THREADS:-}" ]]; then
  extra_args+=(--model-loader-extra-config "{\"enable_multithread_load\":\"true\",\"num_threads\":${MODEL_LOADER_THREADS}}")
fi

python3 -m sglang.launch_server \
  --model-path "$MODEL_NAME" \
  --served-model-name "$SERVED_MODEL_NAME" \
  --host 127.0.0.1 \
  --port "$PORT" \
  --dtype "${DTYPE:-bfloat16}" \
  --context-length "$CONTEXT_LENGTH" \
  --mem-fraction-static "$MEM_FRACTION_STATIC" \
  --max-running-requests "$MAX_RUNNING_REQUESTS" \
  --chunked-prefill-size "$CHUNKED_PREFILL_SIZE" \
  --stream-interval "$STREAM_INTERVAL" \
  --trust-remote-code \
  "${extra_args[@]}" &

exec python3 /worker/handler.py
