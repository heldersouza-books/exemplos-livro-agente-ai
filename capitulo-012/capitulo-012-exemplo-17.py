# Agentes de IA na Prática
# Crie agentes autônomos em Python, do primeiro laço à produção
# Hélder Souza
# 2026
# © 2026 Hélder Souza. Todos os direitos reservados.
# Contato: helder.souza@mailfence.com

# GitHub: https://github.com/heldersouza-books/exemplos-livro-agente-ai/blob/main/capitulo-012/capitulo-012-exemplo-17.py
#!/usr/bin/env python3
"""check_citations.py - verify "file:line" citations in an agent's answer against the real files (Chapter 11).

Python 3.11+, standard library only. Read-only: it never changes files.
A citation looks like:  app.log:4 - "exact text"   (the quote is optional but recommended).
For each citation it checks: the file exists inside the workspace, the line exists,
and the quoted text appears on that line (case and extra spaces are ignored).
Limits: it proves the evidence exists, NOT that the agent interpreted it correctly.
Files named .env* are never accepted. Save the answer as a UTF-8 text file.
Exit code: 0 when there is no FAIL, 1 otherwise.

Usage: python check_citations.py answers/good_answer.txt --workspace workspace
"""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

LEVEL_LABELS = {"OK": "[ OK ]", "WARN": "[WARN]", "FAIL": "[FAIL]"}
counts = {"OK": 0, "WARN": 0, "FAIL": 0}

CITATION = re.compile(r"(?<![\w/.:\\-])(?P<file>\w[\w./\\-]*\.\w{1,5}):(?P<line>\d+)")
QUOTE = re.compile(r'"([^"]{3,})"|`([^`]{3,})`|“([^”]{3,})”')


def report(level: str, name: str, detail: str) -> None:
    counts[level] += 1
    print(f"{LEVEL_LABELS[level]} {name}: {detail}")


def normalize_space(text: str) -> str:
    return " ".join(text.split()).lower()


def extract_citations(text: str) -> list[dict]:
    """Return one dict per citation: answer_line, file, line and quote (or None)."""
    found: list[dict] = []
    for answer_line, content in enumerate(text.splitlines(), 1):
        matches = list(CITATION.finditer(content))
        for index, match in enumerate(matches):
            # The quote belongs to the text between this citation and the next one.
            stop = matches[index + 1].start() if index + 1 < len(matches) else len(content)
            quote_match = QUOTE.search(content[match.end():stop])
            quote = next((group for group in quote_match.groups() if group), None) if quote_match else None
            found.append({"answer_line": answer_line, "file": match.group("file"),
                          "line": int(match.group("line")), "quote": quote})
    return found


def resolve(workspace: Path, name: str) -> Path | None:
    """Resolve a cited file inside the workspace. None if missing, outside, or blocked."""
    clean = name.replace("\\", "/")
    for candidate_name in (clean, clean.removeprefix(workspace.name + "/")):
        candidate = (workspace / candidate_name).resolve()
        if (candidate.is_relative_to(workspace) and candidate.is_file()
                and not candidate.name.startswith(".env")):
            return candidate
    return None


def verify(workspace: Path, citation: dict, cache: dict[Path, list[str]]) -> tuple[str, str, str]:
    """Return (level, label, detail) for one citation."""
    label = f"{citation['file']}:{citation['line']}"
    path = resolve(workspace, citation["file"])
    if path is None:
        return "FAIL", label, "arquivo não encontrado no workspace"
    if path not in cache:
        cache[path] = path.read_text(encoding="utf-8", errors="replace").splitlines()
    lines = cache[path]
    number = citation["line"]
    if not 1 <= number <= len(lines):
        return "FAIL", label, f"a linha não existe (o arquivo tem {len(lines)} linhas)"
    quote = citation["quote"]
    if quote is None:
        return "WARN", label, "sem trecho citado; só a existência da linha foi verificada"
    if normalize_space(quote) in normalize_space(lines[number - 1]):
        return "OK", label, "o trecho aparece na linha"
    return "FAIL", label, "o trecho citado não aparece na linha"


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")  # accents in the Windows console
    parser = argparse.ArgumentParser(description="Verify file:line citations in an answer.")
    parser.add_argument("answer", help="text file with the agent's answer")
    parser.add_argument("--workspace", default="workspace", help="folder with the cited files")
    args = parser.parse_args()

    workspace = Path(args.workspace).resolve()
    if not workspace.is_dir():
        report("FAIL", "workspace", f"pasta não encontrada: {args.workspace}")
        return 1
    try:
        text = Path(args.answer).read_text(encoding="utf-8-sig")
    except (OSError, UnicodeDecodeError) as exc:
        report("FAIL", "resposta", f"não consegui ler {args.answer} ({type(exc).__name__})")
        return 1

    print(f"=== Citações em {args.answer} ===")
    citations = extract_citations(text)
    if not citations:
        report("WARN", "citações",
               "nenhuma citação arquivo:linha encontrada; as afirmações estão sem evidência verificável")
    cache: dict[Path, list[str]] = {}
    for citation in citations:
        report(*verify(workspace, citation, cache))

    print(f"\nResumo: {counts['OK']} OK, {counts['WARN']} WARN, {counts['FAIL']} FAIL")
    return 1 if counts["FAIL"] else 0


if __name__ == "__main__":
    sys.exit(main())