import json
import os
import time

import requests
import runpod

BASE_URL = f"http://127.0.0.1:{os.getenv('PORT', '30000')}"


def wait_until_ready():
    deadline = time.monotonic() + int(os.getenv("MODEL_STARTUP_TIMEOUT", "1200"))
    while time.monotonic() < deadline:
        try:
            if requests.get(f"{BASE_URL}/health", timeout=2).ok:
                return
        except requests.RequestException:
            pass
        time.sleep(1)
    raise RuntimeError("SGLang failed to become healthy before startup timeout")


def handler(job):
    payload = job.get("input", {})
    request = {
        "model": os.environ["SERVED_MODEL_NAME"],
        "messages": payload.get("messages", []),
        "temperature": payload.get("temperature", payload.get("sampling_params", {}).get("temperature", 0.7)),
        "max_tokens": payload.get("max_tokens", payload.get("sampling_params", {}).get("max_tokens", 1024)),
        "stream": bool(payload.get("stream", True)),
        "stream_options": {"include_usage": True},
    }
    with requests.post(f"{BASE_URL}/v1/chat/completions", json=request, stream=request["stream"], timeout=900) as response:
        response.raise_for_status()
        if not request["stream"]:
            return response.json()
        for line in response.iter_lines(decode_unicode=True):
            if not line or line == "data: [DONE]":
                continue
            if line.startswith("data: "):
                yield json.loads(line[6:])


wait_until_ready()
runpod.serverless.start({"handler": handler, "return_aggregate_stream": True})
