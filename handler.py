import json
import os
import time

import httpx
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


def get_max_concurrency():
    return int(os.getenv("MAX_CONCURRENCY", "4"))


async def handler(job):
    payload = job.get("input", {})
    request = {
        "model": os.environ["SERVED_MODEL_NAME"],
        "messages": payload.get("messages", []),
        "temperature": payload.get("temperature", payload.get("sampling_params", {}).get("temperature", 0.7)),
        "max_tokens": payload.get("max_tokens", payload.get("sampling_params", {}).get("max_tokens", 1024)),
        "stream": bool(payload.get("stream", True)),
        "stream_options": {"include_usage": True},
    }
    async with httpx.AsyncClient(timeout=900) as client:
        async with client.stream("POST", f"{BASE_URL}/v1/chat/completions", json=request) as response:
            response.raise_for_status()
            async for line in response.aiter_lines():
                if not line or line == "data: [DONE]":
                    continue
                if line.startswith("data: "):
                    yield json.loads(line[6:])


wait_until_ready()
runpod.serverless.start({"handler": handler, "concurrency_modifier": get_max_concurrency, "return_aggregate_stream": True})
