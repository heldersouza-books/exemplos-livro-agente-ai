# Agentes de IA na Prática
# Crie agentes autônomos em Python, do primeiro laço à produção
# Hélder Souza
# 2026
# © 2026 Hélder Souza. Todos os direitos reservados.
# Contato: helder.souza@mailfence.com

# GitHub: https://github.com/heldersouza-books/exemplos-livro-agente-ai/blob/main/capitulo-021/capitulo-021-exemplo-14.py
"""Tools for Project B: read a few recent log files and summarize events.

Read-only. 'list_log_files' and 'read_log_tail' expose files inside the
workspace's 'logs_in' folder. 'write_summary' writes a dated report into
'reports/'. No tool ever modifies system logs.
"""
from __future__ import annotations

import re
from datetime import datetime, timezone
from pathlib import Path

import common

MAX_TAIL_LINES = 300
PATTERNS = {
    "alerta": [re.compile(r"Failed password", re.IGNORECASE),
               re.compile(r"authentication failure", re.IGNORECASE),
               re.compile(r"Invalid user", re.IGNORECASE)],
    "aviso": [re.compile(r"session opened for user root", re.IGNORECASE),
              re.compile(r"sudo:.*COMMAND=", re.IGNORECASE)],
}


def list_log_files(workspace: Path) -> list[dict]:
    folder = workspace / "logs_in"
    folder.mkdir(parents=True, exist_ok=True)
    out = []
    for path in sorted(folder.iterdir()):
        if path.is_file():
            out.append({"nome": path.name, "bytes": path.stat().st_size})
    return out


def read_log_tail(workspace: Path, name: str, n: int = 100) -> str:
    folder = workspace / "logs_in"
    path = (folder / name).resolve()
    if not path.is_relative_to(folder.resolve()):
        return "ERROR: caminho fora de logs_in"
    if not path.is_file():
        return "ERROR: arquivo não encontrado"
    n = max(1, min(int(n), MAX_TAIL_LINES))
    lines = path.read_text(encoding="utf-8", errors="replace").splitlines()[-n:]
    body = "\n".join(lines)
    return common.fence(f"logs_in/{name}", common.truncate(common.clean_text(body), 4000))


def classify(line: str) -> str:
    for severity in ("alerta", "aviso"):
        if any(p.search(line) for p in PATTERNS[severity]):
            return severity
    return "info"


def summarize_counts(workspace: Path) -> dict:
    folder = workspace / "logs_in"
    folder.mkdir(parents=True, exist_ok=True)
    counts = {"alerta": 0, "aviso": 0, "info": 0}
    exemplos = {"alerta": [], "aviso": []}
    for path in sorted(folder.iterdir()):
        if not path.is_file():
            continue
        for line in path.read_text(encoding="utf-8", errors="replace").splitlines():
            severity = classify(line)
            counts[severity] += 1
            if severity in exemplos and len(exemplos[severity]) < 3:
                exemplos[severity].append(common.clean_text(line)[:200])
    return {"contagens": counts, "exemplos": exemplos}


def write_summary(workspace: Path, texto: str) -> str:
    folder = workspace / "reports"
    folder.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now(timezone.utc).strftime("%Y%m%d-%H%M%SZ")
    path = folder / f"triagem-{stamp}.md"
    if path.exists():
        return f"ERROR: já existe {path.name}"
    path.write_text(texto, encoding="utf-8")
    return f"reports/{path.name}"