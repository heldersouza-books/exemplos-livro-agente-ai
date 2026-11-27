# Agentes de IA na Prática
# Crie agentes autônomos em Python, do primeiro laço à produção
# Hélder Souza
# 2026
# © 2026 Hélder Souza. Todos os direitos reservados.
# Contato: helder.souza@mailfence.com

# GitHub: https://github.com/heldersouza-books/exemplos-livro-agente-ai/blob/main/capitulo-020/capitulo-020-exemplo-30.py
"""Alert helper (Chapter 19).

Reads the newest 'agent-*.jsonl' in a folder, checks the final 'end' record
and exits 0 if the last run ended well, 1 otherwise. Prints one line.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path


def newest(log_dir: Path) -> Path | None:
    files = sorted(log_dir.glob("agent-*.jsonl"))
    return files[-1] if files else None


def last_end(path: Path) -> dict | None:
    end = None
    for line in path.read_text(encoding="utf-8", errors="replace").splitlines():
        try:
            rec = json.loads(line)
        except json.JSONDecodeError:
            continue
        if isinstance(rec, dict) and rec.get("event") == "end":
            end = rec
    return end


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Verifica a última execução do agent.")
    parser.add_argument("log_dir", type=Path)
    parser.add_argument("--allow-limit", action="store_true",
                        help="tratar status=limit como ok")
    args = parser.parse_args(argv)

    file = newest(args.log_dir)
    if file is None:
        print("ALERT nenhuma execução encontrada")
        return 1
    end = last_end(file)
    if end is None:
        print(f"ALERT sem registro 'end' em {file.name}")
        return 1
    status = end.get("status")
    if status == "ok" or (status == "limit" and args.allow_limit):
        print(f"OK {file.name} status={status}")
        return 0
    print(f"ALERT {file.name} status={status} detail={end.get('detail', '')}")
    return 1


if __name__ == "__main__":
    sys.exit(main())