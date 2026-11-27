# Agentes de IA na Prática
# Crie agentes autônomos em Python, do primeiro laço à produção
# Hélder Souza
# 2026
# © 2026 Hélder Souza. Todos os direitos reservados.
# Contato: helder.souza@mailfence.com

# GitHub: https://github.com/heldersouza-books/exemplos-livro-agente-ai/blob/main/capitulo-020/capitulo-020-exemplo-18.py
"""Retention tool for the agent logs (Chapter 19).

Keeps the newest N files or deletes files older than D days (whichever applies).
Never deletes the single most recent file. Only touches files that match the
'agent-*.jsonl' pattern.
"""
from __future__ import annotations

import argparse
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

PATTERN = "agent-*.jsonl"


def list_logs(log_dir: Path) -> list[Path]:
    return sorted(log_dir.glob(PATTERN))


def pick_old(files: list[Path], max_days: int | None, keep: int | None) -> list[Path]:
    """Return the files that should be deleted. The newest file is never chosen."""
    if not files:
        return []
    files = sorted(files, key=lambda p: p.name)
    newest = files[-1]
    candidates: list[Path] = []
    if max_days is not None and max_days > 0:
        cutoff = datetime.now(timezone.utc) - timedelta(days=max_days)
        for file in files:
            try:
                mtime = datetime.fromtimestamp(file.stat().st_mtime, tz=timezone.utc)
            except OSError:
                continue
            if mtime < cutoff and file != newest:
                candidates.append(file)
    if keep is not None and keep > 0 and len(files) > keep:
        extra = files[: len(files) - keep]
        for file in extra:
            if file != newest and file not in candidates:
                candidates.append(file)
    return candidates


def main(argv: list[str] | None = None) -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description="Apaga logs antigos do agent.")
    parser.add_argument("log_dir", type=Path)
    parser.add_argument("--max-days", type=int, default=14)
    parser.add_argument("--keep", type=int, default=50)
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args(argv)

    if not args.log_dir.is_dir():
        print(f"ERRO: pasta não encontrada: {args.log_dir}", file=sys.stderr)
        return 2

    files = list_logs(args.log_dir)
    victims = pick_old(files, args.max_days, args.keep)
    for file in victims:
        if args.dry_run:
            print(f"[DRY ] apagaria: {file.name}")
            continue
        try:
            file.unlink()
            print(f"[DEL ] {file.name}")
        except OSError as exc:
            print(f"[WARN] {file.name}: {exc}", file=sys.stderr)
    print(f"total={len(files)} apagados={0 if args.dry_run else len(victims)} "
          f"restantes={len(files) - (0 if args.dry_run else len(victims))}")
    return 0


if __name__ == "__main__":
    sys.exit(main())