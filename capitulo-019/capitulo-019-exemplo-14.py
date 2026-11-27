# Agentes de IA na Prática
# Crie agentes autônomos em Python, do primeiro laço à produção
# Hélder Souza
# 2026
# © 2026 Hélder Souza. Todos os direitos reservados.
# Contato: helder.souza@mailfence.com

# GitHub: https://github.com/heldersouza-books/exemplos-livro-agente-ai/blob/main/capitulo-019/capitulo-019-exemplo-14.py
"""Pretty-print the JSONL log of an agent run (Chapter 18).

Standard library only. The log file is the one written by guards.py.
"""
from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime
from pathlib import Path


def parse_ts(value: str) -> str:
    """Return HH:MM:SS.mmm for display; fall back to the raw value."""
    try:
        dt = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError:
        return value[-12:]
    return dt.strftime("%H:%M:%S.") + f"{dt.microsecond // 1000:03d}"


def short(value: object, width: int = 60) -> str:
    text = json.dumps(value, ensure_ascii=False) if not isinstance(value, str) else value
    text = text.replace("\n", "\\n")
    return text if len(text) <= width else text[: width - 1] + "…"


def format_record(record: dict) -> str:
    ts = parse_ts(record.get("ts", ""))
    event = record.get("event", "?")
    tool = record.get("tool", "")
    status = record.get("status", "")
    args = record.get("args", {}) or {}
    if event == "llm":
        parts = []
        for key in ("prompt_tokens", "completion_tokens", "elapsed_ms"):
            value = args.get(key)
            if value is not None:
                parts.append(f"{key}={value}")
        return f"{ts}  LLM     {status:<8} {' '.join(parts)}"
    if event == "end":
        summary = " ".join(f"{k}={v}" for k, v in args.items())
        return f"{ts}  END     {status:<8} {summary}"
    if event == "tool":
        return f"{ts}  TOOL    {status:<8} {tool:<16} {short(args)}"
    return f"{ts}  {event.upper():<7} {status:<8} {tool:<16} {short(args)}"


def load(path: Path) -> list[dict]:
    if not path.exists():
        return []
    out = []
    for line in path.read_text(encoding="utf-8", errors="replace").splitlines():
        try:
            record = json.loads(line)
        except json.JSONDecodeError:
            continue
        if isinstance(record, dict):
            out.append(record)
    return out


def summarize(records: list[dict]) -> dict:
    tools, writes, denied, invalid = 0, 0, 0, 0
    for record in records:
        if record.get("event") != "tool":
            continue
        tools += 1
        status = record.get("status")
        if status == "denied":
            denied += 1
        elif status == "invalid":
            invalid += 1
        elif status in ("ok", "dry_run") and record.get("tool") in ("create_note",):
            writes += 1
    end = next((r for r in reversed(records) if r.get("event") == "end"), None)
    return {"tool_calls": tools, "writes": writes, "denied": denied,
            "invalid": invalid, "end": end}


def main(argv: list[str] | None = None) -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description="Mostra um log de agent como linha do tempo.")
    parser.add_argument("log", type=Path, help="arquivo .jsonl")
    parser.add_argument("--only", choices=("tool", "llm", "end"), help="filtrar por tipo")
    args = parser.parse_args(argv)

    records = load(args.log)
    if not records:
        print(f"[FAIL] log vazio ou inválido: {args.log}")
        return 1

    for record in records:
        if args.only and record.get("event") != args.only:
            continue
        print(format_record(record))

    s = summarize(records)
    print("---")
    print(f"tool_calls={s['tool_calls']} writes={s['writes']} "
          f"denied={s['denied']} invalid={s['invalid']}")
    if s["end"]:
        end = s["end"]["args"]
        print(f"end: prompt_tokens={end.get('prompt_tokens')} "
              f"completion_tokens={end.get('completion_tokens')} "
              f"llm_ms={end.get('llm_ms')} status={s['end'].get('status')}")
    else:
        print("end: (não registrado — o agent não chamou guard.end)")
    return 0


if __name__ == "__main__":
    sys.exit(main())