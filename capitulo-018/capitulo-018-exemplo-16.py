# Agentes de IA na Prática
# Crie agentes autônomos em Python, do primeiro laço à produção
# Hélder Souza
# 2026
# © 2026 Hélder Souza. Todos os direitos reservados.
# Contato: helder.souza@mailfence.com

# GitHub: https://github.com/heldersouza-books/exemplos-livro-agente-ai/blob/main/capitulo-018/capitulo-018-exemplo-16.py
"""Look for secrets in files, logs and workspaces (Chapter 17).

Heuristic scanner. It reports where a secret-looking value is, never the
value itself. Standard library only.
"""
from __future__ import annotations

import argparse
import os
import re
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Iterator

MAX_FILE_BYTES = 1_000_000
SKIP_DIRS = {".git", ".venv", "venv", "__pycache__", "node_modules"}
IGNORE_MARKER = "scan:ignore"

PATTERNS = {
    "private_key_block": (re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----"), 0),
    "github_token": (re.compile(r"\bgh[pousr]_[A-Za-z0-9]{36,}\b"), 0),
    "bearer_token": (re.compile(r"\bbearer\s+([A-Za-z0-9._~+/=-]{20,})", re.IGNORECASE), 1),
    "key_assignment": (
        re.compile(
            r"(?:api[_-]?key|secret|token|passwd|password)\b[\"']?\s*[=:]\s*[\"']?"
            r"([^\s\"',]{8,})",
            re.IGNORECASE,
        ),
        1,
    ),
}

PLACEHOLDER_STARTS = ("[", "<", "$", "{", "%")
PLACEHOLDER_WORDS = {"changeme", "example", "your_key_here"}


@dataclass(frozen=True)
class Finding:
    """Where a secret-looking value is. The value itself is never stored."""

    path: str
    line: int
    kind: str
    length: int

    def __str__(self) -> str:
        return f"{self.path}:{self.line} [{self.kind}] <{self.length} chars>"


def is_placeholder(value: str) -> bool:
    """True for values that are clearly not real: templates, calls, filler."""
    lowered = value.strip().lower()
    if lowered.startswith(PLACEHOLDER_STARTS) or lowered in PLACEHOLDER_WORDS:
        return True
    if "(" in lowered:  # a function call such as os.environ.get(...)
        return True
    return set(lowered) <= set("x*.-_")


def scan_text(text: str, label: str) -> list[Finding]:
    found: list[Finding] = []
    for number, line in enumerate(text.splitlines(), start=1):
        if IGNORE_MARKER in line:
            continue
        for kind, (pattern, group) in PATTERNS.items():
            for match in pattern.finditer(line):
                value = match.group(group)
                if kind == "key_assignment" and is_placeholder(value):
                    continue
                found.append(Finding(label, number, kind, len(value)))
    return found


def iter_files(path: Path) -> Iterator[Path]:
    """Yield regular files. Symbolic links are never followed."""
    if path.is_symlink():
        return
    if path.is_file():
        yield path
        return
    if not path.is_dir():
        return
    for root, dirs, files in os.walk(path):
        dirs[:] = sorted(d for d in dirs if d not in SKIP_DIRS)
        for name in sorted(files):
            candidate = Path(root) / name
            if not candidate.is_symlink():
                yield candidate


def read_text_file(path: Path) -> str | None:
    """Return the text, or None if the file is binary, too big or unreadable."""
    try:
        if path.stat().st_size > MAX_FILE_BYTES:
            return None
        data = path.read_bytes()
    except OSError:
        return None
    if b"\x00" in data[:2048]:
        return None
    return data.decode("utf-8", errors="replace")


def scan_paths(paths: list[Path]) -> tuple[list[Finding], int, int]:
    """Return (findings, files scanned, files skipped)."""
    findings: list[Finding] = []
    scanned = skipped = 0
    for root in paths:
        for file in iter_files(root):
            text = read_text_file(file)
            if text is None:
                skipped += 1
                continue
            scanned += 1
            findings.extend(scan_text(text, file.as_posix()))
    return findings, scanned, skipped


def main(argv: list[str] | None = None) -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description="Procura segredos em arquivos e logs.")
    parser.add_argument("paths", nargs="+", type=Path, help="arquivos ou pastas")
    args = parser.parse_args(argv)

    missing = [path for path in args.paths if not path.exists()]
    if missing:
        for path in missing:
            print(f"[FAIL] Não encontrado: {path}")
        return 1

    findings, scanned, skipped = scan_paths(args.paths)
    for finding in findings:
        print(f"[WARN] {finding}")
    print(f"[INFO] {scanned} arquivos lidos, {skipped} ignorados (binários, grandes ou ilegíveis).")
    if findings:
        print(f"[FAIL] {len(findings)} possíveis segredos. O valor não é exibido de propósito.")
        return 1
    print("[ OK ] Nenhum padrão de segredo encontrado. Isto não prova que não há segredos.")
    return 0


if __name__ == "__main__":
    sys.exit(main())