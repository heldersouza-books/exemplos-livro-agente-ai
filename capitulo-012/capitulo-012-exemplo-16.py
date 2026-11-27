# Agentes de IA na Prática
# Crie agentes autônomos em Python, do primeiro laço à produção
# Hélder Souza
# 2026
# © 2026 Hélder Souza. Todos os direitos reservados.
# Contato: helder.souza@mailfence.com

# GitHub: https://github.com/heldersouza-books/exemplos-livro-agente-ai/blob/main/capitulo-012/capitulo-012-exemplo-16.py
#!/usr/bin/env python3
"""context_budget.py - estimate how much of the context window your instruction files use (Chapter 11).

Python 3.11+, standard library only. Read-only: it never changes files and never prints secret values.
The token count is a ROUGH estimate (about 3.5 characters per token; real tokenizers differ
by model and by language). It also checks quality signals of a context file: number of list
items, a runnable command, a "done when" criterion, hardcoded secrets, and lines repeated
across files.
Exit code: 0 when there is no FAIL, 1 otherwise.

Usage: python context_budget.py CONTEXTO.md [OTHER.md ...] [--window 8192] [--max-share 0.15]
"""
from __future__ import annotations

import argparse
import math
import re
import sys
import unicodedata
from pathlib import Path

CHARS_PER_TOKEN = 3.5       # conservative rule of thumb; depends on the model
MAX_LIST_ITEMS = 25         # more rules than this compete for the model's attention
MIN_DUPLICATE_LENGTH = 30   # shorter repeated lines are ignored
FAIL_SHARE = 0.5            # instruction files using half of the window leave no room to work
LEVEL_LABELS = {"OK": "[ OK ]", "WARN": "[WARN]", "FAIL": "[FAIL]", "INFO": "[INFO]"}
counts = {"OK": 0, "WARN": 0, "FAIL": 0, "INFO": 0}

SECRET_PATTERN = re.compile(
    r"""(?i)\b\w*(api[_-]?key|secret|token|passw(or)?d)\w*\s*=\s*["'][^"'\s]{12,}["']"""
)
LIST_ITEM = re.compile(r"^\s*(?:[-*]|\d+[.)])\s+", re.MULTILINE)
DONE_MARKERS = ("done when", "definition of done", "pronto quando", "criterio de pronto",
                "criterios de aceitacao")


def report(level: str, name: str, detail: str) -> None:
    counts[level] += 1
    print(f"{LEVEL_LABELS[level]} {name}: {detail}")


def normalize(text: str) -> str:
    decomposed = unicodedata.normalize("NFKD", text)
    return "".join(ch for ch in decomposed if not unicodedata.combining(ch)).lower()


def estimate_tokens(text: str) -> int:
    """Rough estimate: about 3.5 characters per token (conservative)."""
    return math.ceil(len(text) / CHARS_PER_TOKEN)


def count_list_items(text: str) -> int:
    return len(LIST_ITEM.findall(text))


def find_secret_lines(text: str) -> list[int]:
    """Line numbers (1-based) that look like hardcoded secrets. Values are never returned."""
    return [number for number, line in enumerate(text.splitlines(), 1) if SECRET_PATTERN.search(line)]


def find_duplicates(files: dict[str, str]) -> list[tuple[str, str, str]]:
    """Return (first file, second file, line) for long lines that appear in more than one file."""
    seen: dict[str, str] = {}
    duplicates: list[tuple[str, str, str]] = []
    for name, text in files.items():
        for line in dict.fromkeys(raw.strip() for raw in text.splitlines()):
            if len(line) < MIN_DUPLICATE_LENGTH:
                continue
            first = seen.setdefault(line, name)
            if first != name:
                duplicates.append((first, name, line))
    return duplicates


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")  # accents in the Windows console
    parser = argparse.ArgumentParser(description="Estimate context usage of instruction files.")
    parser.add_argument("files", nargs="+", help="context or instruction files")
    parser.add_argument("--window", type=int, default=8192, help="context window, in tokens")
    parser.add_argument("--max-share", type=float, default=0.15,
                        help="warn when the files use more than this share of the window")
    args = parser.parse_args()
    if args.window < 1:
        parser.error("--window must be a positive number")

    texts: dict[str, str] = {}
    print("=== Arquivos ===")
    for name in args.files:
        try:
            texts[name] = Path(name).read_text(encoding="utf-8-sig")
        except (OSError, UnicodeDecodeError) as exc:
            report("FAIL", name, f"não consegui ler ({type(exc).__name__})")
            continue
        tokens = estimate_tokens(texts[name])
        report("INFO", name, f"{len(texts[name])} caracteres, {len(texts[name].splitlines())} linhas, "
                             f"~{tokens} tokens ({tokens / args.window:.0%} da janela)")

    print("\n=== Conteúdo ===")
    for name, text in texts.items():
        items = count_list_items(text)
        problems = []
        if items > MAX_LIST_ITEMS:
            problems.append((f"{items} itens de lista; acima de {MAX_LIST_ITEMS}, "
                             "as regras competem pela atenção do modelo", "WARN"))
        if "`" not in text:
            problems.append(("nenhum comando entre crases (como rodar os testes?)", "WARN"))
        if not any(marker in normalize(text) for marker in DONE_MARKERS):
            problems.append(("sem definição de pronto ('Done when' ou 'Pronto quando')", "WARN"))
        for number in find_secret_lines(text):
            problems.append((f"atribuição suspeita de segredo na linha {number} (valor não exibido)", "FAIL"))
        for detail, level in problems:
            report(level, name, detail)
        if not problems:
            report("OK", name, f"{items} itens de lista, comando e critério de pronto presentes")
    for first, second, line in find_duplicates(texts):
        report("WARN", "duplicação", f"{first} e {second} repetem: {line[:50]!r}")

    if texts:
        print("\n=== Orçamento ===")
        total = sum(estimate_tokens(text) for text in texts.values())
        share = total / args.window
        detail = f"~{total} tokens de {args.window} ({share:.0%}; aviso acima de {args.max_share:.0%})"
        if share > FAIL_SHARE:
            report("FAIL", "total", detail + "; sobra pouco espaço para o trabalho")
        elif share > args.max_share:
            report("WARN", "total", detail)
        else:
            report("OK", "total", detail)

    print(f"\nResumo: {counts['OK']} OK, {counts['WARN']} WARN, {counts['FAIL']} FAIL")
    return 1 if counts["FAIL"] else 0


if __name__ == "__main__":
    sys.exit(main())