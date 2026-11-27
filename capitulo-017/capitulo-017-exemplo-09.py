# Agentes de IA na Prática
# Crie agentes autônomos em Python, do primeiro laço à produção
# Hélder Souza
# 2026
# © 2026 Hélder Souza. Todos os direitos reservados.
# Contato: helder.souza@mailfence.com

# GitHub: https://github.com/heldersouza-books/exemplos-livro-agente-ai/blob/main/capitulo-017/capitulo-017-exemplo-09.py
"""Shared helpers for the agent chapters (introduced in Chapter 16).

Standard library only. Nothing in this file knows about any framework.
"""
from __future__ import annotations

import json
import sys
from datetime import datetime, timezone
from pathlib import Path


class ConfinementError(ValueError):
    """Raised when a path would leave the workspace."""


def safe_path(workspace: Path, relative: str) -> Path:
    """Resolve `relative` inside `workspace` or raise ConfinementError."""
    if not isinstance(relative, str) or not relative.strip():
        raise ConfinementError("empty path")
    if "\x00" in relative:
        raise ConfinementError("invalid character in path")
    root = workspace.resolve()
    # resolve() follows symlinks, so a link pointing outside is rejected too.
    candidate = (root / relative).resolve()
    if not candidate.is_relative_to(root):
        raise ConfinementError("path outside the workspace")
    return candidate


def is_hidden(workspace: Path, path: Path) -> bool:
    """True if any part of `path` (relative to the workspace) starts with a dot.

    `path` must already be resolved. Anything outside the workspace counts
    as hidden: when in doubt, fail closed.
    """
    try:
        relative = path.relative_to(workspace.resolve())
    except ValueError:
        return True
    return any(part.startswith(".") for part in relative.parts)


def truncate(text: str, limit: int) -> str:
    """Cut `text` to `limit` characters and say so."""
    if len(text) <= limit:
        return text
    return text[:limit] + "\n[truncated]"


_DEFUSED = {"<<<DATA": "<<<_DATA", "DATA>>>": "DATA_>>>"}


def clean_text(text: str) -> str:
    """Drop control characters and defuse the fence markers."""
    kept = "".join(ch for ch in text if ch in "\n\t" or ch.isprintable())
    for marker, safe in _DEFUSED.items():
        kept = kept.replace(marker, safe)
    return kept


def fence(ref: str, text: str) -> str:
    """Wrap untrusted text so the model can tell data from instructions."""
    return f"<<<DATA ref={ref}\n{text}\nDATA>>>"


def ask_human(question: str) -> bool:
    """Ask a yes/no question. Anything but an explicit yes is a no."""
    if not sys.stdin.isatty():
        return False
    try:
        answer = input(f"{question} [s/N] ").strip().lower()
    except EOFError:
        return False
    return answer in {"s", "sim", "y", "yes"}


def log_event(path: Path, event: str, **fields) -> None:
    """Append one JSON line. Callers must never pass file contents."""
    path.parent.mkdir(parents=True, exist_ok=True)
    record = {
        "ts": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "event": event,
        **fields,
    }
    with path.open("a", encoding="utf-8") as handle:
        handle.write(json.dumps(record, ensure_ascii=False) + "\n")