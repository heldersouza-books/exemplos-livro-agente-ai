# Agentes de IA na Prática
# Crie agentes autônomos em Python, do primeiro laço à produção
# Hélder Souza
# 2026
# © 2026 Hélder Souza. Todos os direitos reservados.
# Contato: helder.souza@mailfence.com

# GitHub: https://github.com/heldersouza-books/exemplos-livro-agente-ai/blob/main/capitulo-012/capitulo-012-exemplo-15.py
#!/usr/bin/env python3
"""lint_prompt.py - check task prompt files for the five parts of a good request (Chapter 11).

Python 3.11+, standard library only. Read-only: it never changes files.
It is a HEURISTIC: it checks structure and vague wording, not whether the request is wise.
Recognized section labels (Portuguese or English, with or without accents):
objective, scope, constraints, acceptance criteria, delivery.
A label counts as a section when the line starts with '#', with '**', or has a ':' near the start.
Exit code: 0 when there is no FAIL, 1 otherwise.

Usage: python lint_prompt.py tasks/good_task.md [more files]
"""
from __future__ import annotations

import argparse
import re
import sys
import unicodedata
from collections import Counter
from pathlib import Path

SECTIONS = {
    "objective": ["objetivo", "objective", "goal"],
    "scope": ["escopo", "scope"],
    "constraints": ["restricoes", "restricao", "regras", "constraints", "restrictions", "rules"],
    "acceptance": ["criterio", "criterios", "acceptance", "done when", "pronto quando"],
    "delivery": ["entrega", "formato de entrega", "delivery", "output format"],
}
LABELS_PT = {"objective": "objetivo", "scope": "escopo", "constraints": "restrições",
             "acceptance": "aceitação", "delivery": "entrega"}
FAIL_IF_MISSING = {"objective", "scope", "constraints", "acceptance"}
MAX_CHARS = 2000  # arbitrary: a longer request probably mixes several tasks
LEVEL_LABELS = {"OK": "[ OK ]", "WARN": "[WARN]", "FAIL": "[FAIL]"}

VAGUE = re.compile(r"\b(arrume|melhore|otimize|ajeite|conserte tudo|tudo|improve|optimize|"
                   r"clean up|make it better|fix it|everything)\b")
PROHIBITION = re.compile(r"\b(nao|nunca|somente|apenas|not|never|only|don't)\b")
FILE_LIKE = re.compile(r"[\w.-]+\.[A-Za-z0-9]{1,5}\b|[\w.-]+/")
LIST_ITEM = re.compile(r"\s*(?:[-*]|\d+[.)])\s+")


def normalize(text: str) -> str:
    """Lowercase and strip accents, so 'Restrições' matches 'restricoes'."""
    decomposed = unicodedata.normalize("NFKD", text)
    return "".join(ch for ch in decomposed if not unicodedata.combining(ch)).lower()


def section_of(line: str) -> str | None:
    """Return the section key if the line looks like a section header, else None."""
    stripped = line.strip()
    if not (stripped.startswith(("#", "**")) or ":" in stripped[:50]):
        return None
    label = normalize(stripped).lstrip("#*- ").strip()
    for key, names in SECTIONS.items():
        for name in names:
            if label.startswith(name) and (len(label) == len(name) or not label[len(name)].isalpha()):
                return key
    return None


def parse_sections(text: str) -> dict[str, list[tuple[int, str]]]:
    """Map each section key to the (line number, text) pairs that belong to it."""
    sections: dict[str, list[tuple[int, str]]] = {}
    current: str | None = None
    for number, line in enumerate(text.splitlines(), 1):
        key = section_of(line)
        if key:
            current = key
            sections.setdefault(key, [])
            rest = line.split(":", 1)[1].strip(" *") if ":" in line else ""
            if rest:  # text on the same line as the label, e.g. "Objetivo: fazer X"
                sections[key].append((number, rest))
        elif current:
            sections[current].append((number, line))
    return sections


def analyze(text: str) -> list[tuple[str, str, str]]:
    """Return (level, name, detail) results for one task prompt."""
    results: list[tuple[str, str, str]] = []
    sections = parse_sections(text)
    bodies = {key: "\n".join(line for _, line in lines).strip() for key, lines in sections.items()}

    for key in SECTIONS:
        if not bodies.get(key):
            level = "FAIL" if key in FAIL_IF_MISSING else "WARN"
            results.append((level, LABELS_PT[key], "ausente ou vazio"))
        else:
            results.append(("OK", LABELS_PT[key], "presente"))

    if bodies.get("acceptance") and "`" not in bodies["acceptance"]:
        results.append(("FAIL", "aceitação", "sem comando verificável (escreva o comando entre crases)"))
    if bodies.get("scope") and not FILE_LIKE.search(bodies["scope"]):
        results.append(("WARN", "escopo", "não cita arquivos nem pastas"))
    if bodies.get("constraints") and not PROHIBITION.search(normalize(bodies["constraints"])):
        results.append(("WARN", "restrições", "nenhuma proibição explícita (não, nunca, somente...)"))
    items = [line for _, line in sections.get("objective", []) if LIST_ITEM.match(line)]
    if len(items) > 2:
        results.append(("WARN", "objetivo", f"{len(items)} itens de lista; prefira uma tarefa por pedido"))
    for number, line in enumerate(text.splitlines(), 1):
        words = list(dict.fromkeys(VAGUE.findall(normalize(line))))
        if words:
            quoted = ", ".join(f"'{word}'" for word in words)
            results.append(("WARN", "vago", f"linha {number}: termos vagos {quoted}"))
    if len(text) > MAX_CHARS:
        results.append(("WARN", "tamanho", f"{len(text)} caracteres; considere dividir a tarefa"))
    return results


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")  # accents in the Windows console
    parser = argparse.ArgumentParser(description="Check task prompt files.")
    parser.add_argument("files", nargs="+", help="task files to check")
    args = parser.parse_args()

    exit_code = 0
    for index, name in enumerate(args.files):
        if index:
            print()
        print(f"=== {name} ===")
        try:
            text = Path(name).read_text(encoding="utf-8-sig")
        except (OSError, UnicodeDecodeError) as exc:
            print(f"{LEVEL_LABELS['FAIL']} arquivo: não consegui ler ({type(exc).__name__})")
            exit_code = 1
            continue
        results = analyze(text)
        for level, label, detail in results:
            print(f"{LEVEL_LABELS[level]} {label}: {detail}")
        tally = Counter(level for level, _, _ in results)
        print(f"\nResumo: {tally['OK']} OK, {tally['WARN']} WARN, {tally['FAIL']} FAIL")
        if tally["FAIL"]:
            exit_code = 1
    return exit_code


if __name__ == "__main__":
    sys.exit(main())