"""Measure local Ollama response latency and generation throughput.

Run with: python scripts/benchmark.py
This script sends one short prompt to the configured local model.
"""

from __future__ import annotations

import json
import os
import statistics
import time
import urllib.error
import urllib.request

BASE = os.getenv("OLLAMA_URL", "http://127.0.0.1:11434").rstrip("/")
MODEL = os.getenv("JARVIS_MODEL", "qwen3.5:2b")
ROUNDS = int(os.getenv("JARVIS_BENCH_ROUNDS", "3"))


def run_once() -> dict:
    payload = {
        "model": MODEL,
        "messages": [{"role": "user", "content": "Reply with exactly: READY"}],
        "stream": False,
        "keep_alive": "10m",
        "options": {"num_ctx": 2048, "num_predict": 16, "temperature": 0},
    }
    request = urllib.request.Request(
        f"{BASE}/api/chat",
        data=json.dumps(payload).encode(),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    started = time.perf_counter()
    try:
        with urllib.request.urlopen(request, timeout=180) as response:
            result = json.loads(response.read())
    except (urllib.error.URLError, TimeoutError) as exc:
        raise SystemExit(f"Could not reach Ollama at {BASE}: {exc}") from exc
    elapsed = time.perf_counter() - started
    eval_count = result.get("eval_count") or 0
    eval_duration = result.get("eval_duration") or 0
    return {
        "wall_seconds": elapsed,
        "prompt_eval_tokens": result.get("prompt_eval_count"),
        "generated_tokens": eval_count,
        "generation_tokens_per_second": round(eval_count / (eval_duration / 1e9), 2)
        if eval_duration else None,
        "load_seconds": round((result.get("load_duration") or 0) / 1e9, 3),
        "response": result.get("message", {}).get("content", "").strip(),
    }


def main() -> None:
    print(f"BRUNO AERO JARVIS benchmark | model={MODEL} | rounds={ROUNDS}")
    results = []
    for index in range(ROUNDS):
        item = run_once()
        results.append(item)
        print(
            f"Run {index + 1}: wall={item['wall_seconds']:.2f}s | "
            f"generation={item['generation_tokens_per_second']} tok/s | "
            f"load={item['load_seconds']}s"
        )
    walls = [item["wall_seconds"] for item in results]
    speeds = [item["generation_tokens_per_second"] for item in results
              if item["generation_tokens_per_second"] is not None]
    print(f"Median wall time: {statistics.median(walls):.2f}s")
    if speeds:
        print(f"Median generation speed: {statistics.median(speeds):.2f} tokens/s")


if __name__ == "__main__":
    main()
