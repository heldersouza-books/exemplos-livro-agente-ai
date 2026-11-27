# Agentes de IA na Prática
# Crie agentes autônomos em Python, do primeiro laço à produção
# Hélder Souza
# 2026
# © 2026 Hélder Souza. Todos os direitos reservados.
# Contato: helder.souza@mailfence.com

# GitHub: https://github.com/heldersouza-books/exemplos-livro-agente-ai/blob/main/capitulo-010/capitulo-010-exemplo-11.py
#!/usr/bin/env python3
"""bench.py - compare local models on the same verifiable tasks (Chapter 9).

Python 3.11+. Needs local_agent.py in the same folder and a running Ollama server.
Quality  = share of tasks whose final answer matches the expected pattern (a heuristic).
Speed    = median wall time per task and tokens per second reported by Ollama.
Results are also saved to results/bench_<timestamp>.json.

Usage: python bench.py --models llama3.2:3b qwen2.5:7b --runs 2
"""
from __future__ import annotations

import argparse
import json
import platform
import re
import statistics
import sys
import time
from pathlib import Path

from local_agent import MODEL, chat, run_agent

TASKS = [
    {"id": "count_errors", "expect": r"\b3\b",
     "question": "How many lines in app.log contain the word ERROR? Answer with the number."},
    {"id": "read_version", "expect": r"1\.4\.2",
     "question": "What is the version written in about.txt?"},
    {"id": "first_error_line", "expect": r"\b4\b",
     "question": "On which line number of app.log does the first ERROR appear?"},
    {"id": "find_contact_file", "expect": r"about\.txt",
     "question": "Which file in the workspace contains the support contact e-mail? Answer with the file name."},
]
WARMUP = [{"role": "user", "content": "Reply with the single word: ok"}]


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description="Benchmark local models on verifiable tasks.")
    parser.add_argument("--models", nargs="+", default=[MODEL])
    parser.add_argument("--runs", type=int, default=2, help="repetitions per task")
    parser.add_argument("--workspace", default="workspace")
    args = parser.parse_args()

    report: dict = {"system": platform.platform(), "processor": platform.processor(), "models": {}}
    print(f"{'Modelo':<20}{'Acertos':>9}{'Tempo mediano':>15}{'Passos':>8}{'Tokens/s':>10}")
    for model in args.models:
        try:
            chat(WARMUP, model)  # load the model first, so load time is not counted
        except RuntimeError as exc:
            print(f"{model:<20} ignorado: {exc}")
            continue
        rows = []
        for task in TASKS:
            for _ in range(args.runs):
                started = time.perf_counter()
                try:
                    result = run_agent(task["question"], model, Path(args.workspace), verbose=False)
                    ok = (result["stop_reason"] == "answer"
                          and re.search(task["expect"], result["answer"], re.IGNORECASE) is not None)
                except RuntimeError:
                    result = {"steps": 0, "eval_count": 0, "eval_duration": 0}
                    ok = False
                rows.append({"task": task["id"], "ok": ok, "seconds": time.perf_counter() - started,
                             "steps": result["steps"], "eval_count": result["eval_count"],
                             "eval_duration": result["eval_duration"]})
        passed = sum(r["ok"] for r in rows)
        median_s = statistics.median(r["seconds"] for r in rows)
        mean_steps = statistics.mean(r["steps"] for r in rows)
        total_ns = sum(r["eval_duration"] for r in rows)
        speed = sum(r["eval_count"] for r in rows) / (total_ns / 1e9) if total_ns else 0.0
        print(f"{model:<20}{f'{passed}/{len(rows)}':>9}{f'{median_s:.1f} s':>15}{mean_steps:>8.1f}{speed:>10.1f}")
        report["models"][model] = rows

    Path("results").mkdir(exist_ok=True)
    out = Path("results") / f"bench_{time.strftime('%Y%m%d_%H%M%S')}.json"
    out.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"\nResultados salvos em {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())