# Agentes de IA na Prática
# Crie agentes autônomos em Python, do primeiro laço à produção
# Hélder Souza
# 2026
# © 2026 Hélder Souza. Todos os direitos reservados.
# Contato: helder.souza@mailfence.com

# GitHub: https://github.com/heldersouza-books/exemplos-livro-agente-ai/blob/main/capitulo-012/capitulo-012-exemplo-18.py
#!/usr/bin/env python3
"""analyze_log.py - look for loops and runaway behavior in an agent's JSONL log (Chapter 11).

Python 3.11+, standard library only. Read-only: it never changes files.
Expects the format written by the Chapter 9 agent: events "start" (question), "tool_call"
(tool, args, error) and "end" (stop_reason, steps). Other formats are reported as invalid lines.
Checks per session: how it ended, repeated identical calls, A/B/A/B alternation, runs of errors.
Exit code: 0 when there is no FAIL, 1 otherwise.

Usage: python analyze_log.py [path]    (default: logs/agent_log.jsonl)
"""
from __future__ import annotations

import json
import sys
from collections import Counter
from pathlib import Path

REPEAT_WARN = 2        # the same call this many times: warning
REPEAT_FAIL = 3        # the same call this many times: failure
ERROR_RUN_FAIL = 3     # this many consecutive tool errors: failure
LEVEL_LABELS = {"OK": "[ OK ]", "WARN": "[WARN]", "FAIL": "[FAIL]"}
counts = {"OK": 0, "WARN": 0, "FAIL": 0}


def report(level: str, name: str, detail: str) -> None:
    counts[level] += 1
    print(f"{LEVEL_LABELS[level]} {name}: {detail}")


def call_key(call: dict) -> tuple[str, str]:
    """Identity of a call: tool name plus its arguments, in a stable text form."""
    return call.get("tool", "?"), json.dumps(call.get("args", {}), sort_keys=True, ensure_ascii=False)


def find_ping_pong(keys: list[tuple[str, str]]) -> tuple[int, int] | None:
    """Return the (first, last) 1-based call numbers where A,B,A,B first completes, or None."""
    for index in range(3, len(keys)):
        a, b, c, d = keys[index - 3:index + 1]
        if a == c and b == d and a != b:
            return index - 2, index + 1
    return None


def longest_error_run(calls: list[dict]) -> int:
    best = run = 0
    for call in calls:
        run = run + 1 if call.get("error") else 0
        best = max(best, run)
    return best


def analyze_session(calls: list[dict], end: dict | None) -> list[tuple[str, str, str]]:
    """Return (level, name, detail) results for one session."""
    results: list[tuple[str, str, str]] = []
    if end is None:
        results.append(("WARN", "fim", "a sessão não tem evento de fim (interrompida?)"))
    elif end.get("stop_reason") == "answer":
        results.append(("OK", "fim", f"terminou com resposta em {end.get('steps', '?')} passos"))
    else:
        results.append(("FAIL", "fim",
                        f"terminou por {end.get('stop_reason', '?')} ({end.get('steps', '?')} passos)"))

    repeated = [(key, n) for key, n in Counter(call_key(c) for c in calls).most_common() if n >= REPEAT_WARN]
    if not repeated:
        results.append(("OK", "repetição", "nenhuma chamada repetida"))
    for (tool, args), n in repeated:
        level = "FAIL" if n >= REPEAT_FAIL else "WARN"
        results.append((level, "repetição", f"{tool}({args}) chamada {n} vezes"))

    span = find_ping_pong([call_key(c) for c in calls])
    if span:
        results.append(("FAIL", "alternância", f"chamadas {span[0]} a {span[1]} alternam entre duas ações"))
    else:
        results.append(("OK", "alternância", "nenhum padrão A/B/A/B"))

    run = longest_error_run(calls)
    if run >= ERROR_RUN_FAIL:
        results.append(("FAIL", "erros", f"{run} erros seguidos (falha a partir de {ERROR_RUN_FAIL})"))
    else:
        results.append(("OK", "erros", f"no máximo {run} erros seguidos"))
    return results


def load_sessions(path: Path) -> tuple[list[dict], int]:
    """Group log records into sessions. Return (sessions, number of invalid lines)."""
    sessions: list[dict] = []
    invalid = 0
    for raw in path.read_text(encoding="utf-8").splitlines():
        if not raw.strip():
            continue
        try:
            record = json.loads(raw)
        except json.JSONDecodeError:
            invalid += 1
            continue
        if not isinstance(record, dict):
            invalid += 1
            continue
        kind = record.get("event")
        if kind == "start" or not sessions:
            sessions.append({"start": record if kind == "start" else None, "calls": [], "end": None})
        if kind == "tool_call":
            sessions[-1]["calls"].append(record)
        elif kind == "end":
            sessions[-1]["end"] = record
    return sessions, invalid


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")  # accents in the Windows console
    path = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("logs") / "agent_log.jsonl"
    try:
        sessions, invalid = load_sessions(path)
    except OSError as exc:
        report("FAIL", "log", f"não consegui ler {path} ({type(exc).__name__})")
        return 1
    if not sessions:
        report("WARN", "log", "nenhuma sessão encontrada")
    for number, session in enumerate(sessions, 1):
        question = (session["start"] or {}).get("question", "(sem pergunta registrada)")
        print(f"{'' if number == 1 else chr(10)}=== Sessão {number}: {question[:60]} "
              f"| chamadas: {len(session['calls'])} ===")
        for level, name, detail in analyze_session(session["calls"], session["end"]):
            report(level, name, detail)
    if invalid:
        report("WARN", "log", f"{invalid} linhas inválidas ignoradas (formato diferente do Capítulo 9?)")
    print(f"\nResumo: {counts['OK']} OK, {counts['WARN']} WARN, {counts['FAIL']} FAIL")
    return 1 if counts["FAIL"] else 0


if __name__ == "__main__":
    sys.exit(main())