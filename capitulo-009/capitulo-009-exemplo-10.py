# Agentes de IA na Prática
# Crie agentes autônomos em Python, do primeiro laço à produção
# Hélder Souza
# 2026
# © 2026 Hélder Souza. Todos os direitos reservados.
# Contato: helder.souza@mailfence.com

# GitHub: https://github.com/heldersouza-books/exemplos-livro-agente-ai/blob/main/capitulo-009/capitulo-009-exemplo-10.py
#!/usr/bin/env python3
"""check_diff.py - read-only review helper for changes made by an agent.

Python 3.11+, standard library only. Works on Windows, Linux and macOS.
Run it from inside the project's git repository, after the agent has finished.
It reads and reports; it never changes files, and it never prints secret values.
Limit: files ignored by git (such as .env) do not appear in git output,
so this script cannot see changes made to them.
Exit code: 0 when there are no FAIL results, 1 otherwise.

Usage: python check_diff.py --allow calc.py [--protect PATTERN] [--max-lines 60]
"""
from __future__ import annotations

import argparse
import fnmatch
import re
import shutil
import subprocess
import sys
from pathlib import Path

DEFAULT_PROTECT = ["test_*.py", ".env", ".env.*", ".gitignore", "CONTEXTO.md"]
LABELS = {"OK": "[ OK ]", "WARN": "[WARN]", "FAIL": "[FAIL]", "INFO": "[INFO]"}
counts = {"OK": 0, "WARN": 0, "FAIL": 0, "INFO": 0}

SECRET_PATTERN = re.compile(
    r"""(?i)\b\w*(api[_-]?key|secret|token|passw(or)?d)\w*\s*=\s*["'][^"'\s]{12,}["']"""
)
HUNK_PATTERN = re.compile(r"^@@ -\d+(?:,\d+)? \+(\d+)(?:,\d+)? @@")
MAX_UNTRACKED_BYTES = 1_000_000


def report(level: str, name: str, detail: str) -> None:
    counts[level] += 1
    print(f"{LABELS[level]} {name}: {detail}")


def git(args: list[str]) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        ["git", "-c", "core.quotepath=false", *args],
        capture_output=True, text=True, encoding="utf-8", errors="replace", check=False,
    )


def matches(path: str, patterns: list[str]) -> bool:
    """True when the path, or just its file name, matches any glob pattern."""
    name = path.rsplit("/", 1)[-1]
    return any(fnmatch.fnmatch(path, p) or fnmatch.fnmatch(name, p) for p in patterns)


def scan_added_lines(diff_text: str) -> list[str]:
    """Return 'file:line' for added lines that look like hardcoded secrets."""
    hits: list[str] = []
    current, line_number = "?", 0
    for line in diff_text.splitlines():
        if line.startswith("+++ "):
            current = line[4:]
            if current.startswith("b/"):
                current = current[2:]
        elif (match := HUNK_PATTERN.match(line)):
            line_number = int(match.group(1))
        elif line.startswith("+"):
            if SECRET_PATTERN.search(line[1:]):
                hits.append(f"{current}:{line_number}")
            line_number += 1
    return hits


def count_changed_lines(numstat: str) -> int:
    total = 0
    for row in numstat.splitlines():
        added, removed, _ = (row.split("\t") + ["", "", ""])[:3]
        if added.isdigit() and removed.isdigit():  # binary files show '-'
            total += int(added) + int(removed)
    return total


def main() -> int:
    parser = argparse.ArgumentParser(description="Review changes made by an agent.")
    parser.add_argument("--allow", action="append", required=True,
                        help="glob of a file the agent may change (repeatable)")
    parser.add_argument("--protect", action="append", default=None,
                        help="glob of a file that must never change (repeatable)")
    parser.add_argument("--max-lines", type=int, default=60,
                        help="warn when more lines than this changed")
    args = parser.parse_args()
    protect = args.protect if args.protect is not None else DEFAULT_PROTECT

    print("=== Repository ===")
    if not shutil.which("git"):
        report("FAIL", "git", "not found in PATH")
        return 1
    if git(["rev-parse", "--is-inside-work-tree"]).returncode != 0:
        report("FAIL", "git repo", "not inside a git repository (run: git init)")
        return 1
    if git(["rev-parse", "--verify", "HEAD"]).returncode != 0:
        report("FAIL", "git repo", "no commit yet; commit a baseline before running the agent")
        return 1
    report("OK", "git repo", "baseline commit found")

    tracked = [f for f in git(["diff", "--name-only", "--relative", "HEAD"]).stdout.splitlines() if f]
    untracked = [f for f in git(["ls-files", "--others", "--exclude-standard"]).stdout.splitlines() if f]

    print("\n=== Changed files ===")
    if not tracked and not untracked:
        report("INFO", "changes", "no changes found")
    for path in tracked + untracked:
        kind = "new" if path in untracked else "modified"
        if matches(path, protect):
            report("FAIL", path, f"{kind}, but this file is protected")
        elif not matches(path, args.allow):
            report("FAIL", path, f"{kind}, but outside the allowed files")
        else:
            report("OK", path, f"{kind}, allowed")

    print("\n=== Content ===")
    diff = git(["diff", "-U0", "--relative", "HEAD"]).stdout
    hits = scan_added_lines(diff)
    untracked_lines = 0
    for path in untracked:
        file_path = Path(path)
        try:
            if file_path.stat().st_size > MAX_UNTRACKED_BYTES:
                continue
            text = file_path.read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError):
            continue
        for number, line in enumerate(text.splitlines(), 1):
            untracked_lines += 1
            if SECRET_PATTERN.search(line):
                hits.append(f"{path}:{number}")
    if hits:
        report("FAIL", "hardcoded secrets", "suspicious assignment at " + ", ".join(hits))
    else:
        report("OK", "hardcoded secrets", "none found in added lines")

    total = count_changed_lines(git(["diff", "--numstat", "--relative", "HEAD"]).stdout) + untracked_lines
    if total > args.max_lines:
        report("WARN", "size", f"{total} lines changed (limit {args.max_lines}); review in smaller steps")
    else:
        report("OK", "size", f"{total} lines changed")

    print(f"\nSummary: {counts['OK']} OK, {counts['WARN']} WARN, {counts['FAIL']} FAIL")
    return 1 if counts["FAIL"] else 0


if __name__ == "__main__":
    sys.exit(main())