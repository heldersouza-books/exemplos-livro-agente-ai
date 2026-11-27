# Agentes de IA na Prática
# Crie agentes autônomos em Python, do primeiro laço à produção
# Hélder Souza
# 2026
# © 2026 Hélder Souza. Todos os direitos reservados.
# Contato: helder.souza@mailfence.com

# GitHub: https://github.com/heldersouza-books/exemplos-livro-agente-ai/blob/main/capitulo-010/capitulo-010-exemplo-09.py
#!/usr/bin/env python3
"""check_local.py - preflight check for the local agent of Chapter 9.

Python 3.11+, dependency: requests. Nothing is installed, changed or deleted.
Checks: server reachable, model installed, model answers, model accepts tools.
Exit code: 0 when there is no FAIL, 1 otherwise.

Usage: python check_local.py
Environment (optional): OLLAMA_URL, OLLAMA_MODEL
"""
from __future__ import annotations

import os
import sys

import requests

URL = os.environ.get("OLLAMA_URL", "http://localhost:11434")
MODEL = os.environ.get("OLLAMA_MODEL", "llama3.2:3b")
LABELS = {"OK": "[ OK ]", "WARN": "[WARN]", "FAIL": "[FAIL]"}
counts = {"OK": 0, "WARN": 0, "FAIL": 0}

PROBE_TOOL = {
    "type": "function",
    "function": {
        "name": "add_numbers",
        "description": "Add two integers and return the sum.",
        "parameters": {
            "type": "object",
            "properties": {"a": {"type": "integer"}, "b": {"type": "integer"}},
            "required": ["a", "b"],
        },
    },
}


def report(level: str, name: str, detail: str) -> None:
    counts[level] += 1
    print(f"{LABELS[level]} {name}: {detail}")


def chat(payload: dict) -> tuple[dict | None, str | None]:
    """POST to /api/chat. Return (json, None) on success or (None, error text)."""
    try:
        response = requests.post(f"{URL}/api/chat", json=payload, timeout=300)
    except requests.RequestException as exc:
        return None, f"{type(exc).__name__}: {exc}"
    if response.status_code != 200:
        return None, f"HTTP {response.status_code}: {response.text[:200]}"
    return response.json(), None


def tokens_per_second(data: dict) -> float:
    duration = data.get("eval_duration", 0)  # nanoseconds
    return data.get("eval_count", 0) / (duration / 1e9) if duration else 0.0


def main() -> int:
    print("=== Servidor ===")
    try:
        tags = requests.get(f"{URL}/api/tags", timeout=5)
        tags.raise_for_status()
    except requests.RequestException as exc:
        report("FAIL", "ollama", f"sem resposta em {URL} ({type(exc).__name__}); inicie o servidor")
        return 1
    report("OK", "ollama", f"respondendo em {URL}")

    installed = [m.get("name", "") for m in tags.json().get("models", [])]
    wanted = MODEL if ":" in MODEL else f"{MODEL}:latest"
    if wanted not in installed:
        found = ", ".join(installed) or "nenhum"
        report("FAIL", "modelo", f"{MODEL} não está instalado (instalados: {found}); rode: ollama pull {MODEL}")
        return 1
    report("OK", "modelo", f"{wanted} instalado")

    print("\n=== Modelo ===")
    base = {"model": MODEL, "stream": False, "options": {"temperature": 0, "num_ctx": 2048}}
    data, error = chat({**base, "messages": [{"role": "user", "content": "Reply with the single word: ready"}]})
    if error or data is None:
        report("FAIL", "resposta", error or "resposta vazia")
        return 1
    load_seconds = data.get("load_duration", 0) / 1e9
    report("OK", "resposta", f"carga {load_seconds:.1f} s; {tokens_per_second(data):.1f} tokens/s")

    question = "Use the tool to add 2 and 3."
    data, error = chat({**base, "tools": [PROBE_TOOL], "messages": [{"role": "user", "content": question}]})
    if error or data is None:
        report("FAIL", "tool calling", error or "resposta vazia")
        return 1
    calls = data.get("message", {}).get("tool_calls") or []
    if calls and calls[0].get("function", {}).get("name") == "add_numbers":
        report("OK", "tool calling", "o modelo pediu a ferramenta add_numbers")
    else:
        report("WARN", "tool calling", "o modelo respondeu sem pedir a ferramenta; pode ser fraco para agents")

    print(f"\nResumo: {counts['OK']} OK, {counts['WARN']} WARN, {counts['FAIL']} FAIL")
    return 1 if counts["FAIL"] else 0


if __name__ == "__main__":
    sys.exit(main())