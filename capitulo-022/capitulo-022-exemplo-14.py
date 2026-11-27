# Agentes de IA na Prática
# Crie agentes autônomos em Python, do primeiro laço à produção
# Hélder Souza
# 2026
# © 2026 Hélder Souza. Todos os direitos reservados.
# Contato: helder.souza@mailfence.com

# GitHub: https://github.com/heldersouza-books/exemplos-livro-agente-ai/blob/main/capitulo-022/capitulo-022-exemplo-14.py
"""stack_watch.py: snapshot and compare the toolchain your agents depend on.

Python 3.11+, standard library only. No network access.
Environment variables are never recorded (they may hold secrets).

Usage:
    python stack_watch.py snap [--dir snapshots] [--label TEXT]
    python stack_watch.py diff [--dir snapshots] [OLD NEW]
    python stack_watch.py lock [--out requirements.lock]

Exit codes:
    0   ok / no changes
    10  diff found changes
    20  diff found a MAJOR change (or a model ID changed under the same name)
    3   error (missing data, pip failure); argparse usage errors exit 2
"""
from __future__ import annotations

import argparse
import json
import platform
import re
import shutil
import subprocess
import sys
from datetime import datetime, timezone
from importlib import metadata
from pathlib import Path

TOOLS = {
    "git": ["git", "--version"],
    "docker": ["docker", "--version"],
    "node": ["node", "--version"],
    "ollama": ["ollama", "--version"],
}
VERSION_RE = re.compile(r"(\d+)\.(\d+)(?:\.(\d+))?")
EXIT_CHANGES = 10
EXIT_MAJOR = 20
EXIT_ERROR = 3


def run_cmd(cmd: list[str], timeout: int = 10):
    """Run a fixed command without a shell. Return CompletedProcess or None."""
    if shutil.which(cmd[0]) is None:
        return None
    try:
        return subprocess.run(cmd, capture_output=True, text=True,
                              encoding="utf-8", errors="replace",
                              timeout=timeout, check=False)
    except (OSError, subprocess.TimeoutExpired):
        return None


def parse_version(text):
    """Return (major, minor, patch) from the first x.y[.z] in text, or None."""
    if not isinstance(text, str):
        return None
    match = VERSION_RE.search(text)
    if not match:
        return None
    major, minor, patch = match.groups(default="0")
    return int(major), int(minor), int(patch)


def bump_kind(old, new, strict_minor: bool = False) -> str:
    """Classify a version change: MAJOR, minor, patch, other or unknown.

    In 0.x versions a minor change is treated as MAJOR (semver allows breaks).
    With strict_minor (used for Python itself) a minor change is also MAJOR.
    """
    a, b = parse_version(old), parse_version(new)
    if a is None or b is None:
        return "unknown"
    if a[0] != b[0]:
        return "MAJOR"
    if a[1] != b[1]:
        return "MAJOR" if (strict_minor or a[0] == 0) else "minor"
    if a[2] != b[2]:
        return "patch"
    return "other"


def direction(old, new) -> str:
    a, b = parse_version(old), parse_version(new)
    if a is None or b is None or a == b:
        return "change"
    return "upgrade" if b > a else "downgrade"


def tool_info(cmd: list[str]) -> dict:
    proc = run_cmd(cmd)
    if proc is None:
        return {"present": False, "version": None, "raw": None}
    lines = (proc.stdout + "\n" + proc.stderr).splitlines()
    for line in lines:
        match = VERSION_RE.search(line)
        if match:
            return {"present": True, "version": match.group(0),
                    "raw": line.strip()[:200]}
    first = next((ln.strip() for ln in lines if ln.strip()), "")
    return {"present": True, "version": None, "raw": first[:200]}


def ollama_models() -> dict:
    """Map model name -> ID. Same name with a new ID means different weights."""
    proc = run_cmd(["ollama", "list"], timeout=15)
    if proc is None or proc.returncode != 0:
        return {}
    models = {}
    for line in proc.stdout.splitlines()[1:]:  # skip header
        parts = line.split()
        if len(parts) >= 2:
            models[parts[0]] = parts[1]
    return models


def packages() -> dict:
    found = {}
    for dist in metadata.distributions():
        name = dist.metadata["Name"]
        if name:
            found[re.sub(r"[-_.]+", "-", name).lower()] = dist.version
    return dict(sorted(found.items()))


def collect(label: str) -> dict:
    return {
        "taken_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "label": label,
        "os": platform.platform(),
        "machine": platform.machine(),
        "python": platform.python_version(),
        "in_venv": sys.prefix != sys.base_prefix,
        "tools": {name: tool_info(cmd) for name, cmd in TOOLS.items()},
        "ollama_models": ollama_models(),
        "packages": packages(),
    }


def diff_dicts(old: dict, new: dict):
    added = {k: new[k] for k in new if k not in old}
    removed = {k: old[k] for k in old if k not in new}
    changed = {k: (old[k], new[k]) for k in new if k in old and old[k] != new[k]}
    return added, removed, changed


def _tool_map(snapshot: dict) -> dict:
    result = {}
    for name, info in snapshot.get("tools", {}).items():
        result[name] = (info.get("version") or "?") if info.get("present") else "(ausente)"
    return result


def _compare_versions(label: str, old_map: dict, new_map: dict, lines: list) -> int:
    worst = 0
    added, removed, changed = diff_dicts(old_map, new_map)
    for name, ver in sorted(added.items()):
        lines.append(f"[{label}] + {name} {ver}")
        worst = max(worst, 1)
    for name, ver in sorted(removed.items()):
        lines.append(f"[{label}] - {name} {ver}")
        worst = max(worst, 1)
    for name, (a, b) in sorted(changed.items()):
        kind = bump_kind(a, b)
        lines.append(f"[{label}] ~ {name} {a} -> {b} ({kind}, {direction(a, b)})")
        worst = max(worst, 2 if kind == "MAJOR" else 1)
    return worst


def compare(old: dict, new: dict):
    """Return (report_lines, worst) where worst is 0 none, 1 changes, 2 major."""
    lines: list[str] = []
    worst = 0

    for field in ("os", "machine"):
        if old.get(field) != new.get(field):
            lines.append(f"[{field}] {old.get(field)} -> {new.get(field)}")
            worst = max(worst, 1)

    if old.get("python") != new.get("python"):
        a, b = old.get("python"), new.get("python")
        kind = bump_kind(a, b, strict_minor=True)
        lines.append(f"[python] {a} -> {b} ({kind}, {direction(a, b)})")
        worst = max(worst, 2 if kind == "MAJOR" else 1)

    worst = max(worst, _compare_versions("ferramenta", _tool_map(old),
                                         _tool_map(new), lines))
    worst = max(worst, _compare_versions("pacote", old.get("packages", {}),
                                         new.get("packages", {}), lines))

    added, removed, changed = diff_dicts(old.get("ollama_models", {}),
                                         new.get("ollama_models", {}))
    for name in sorted(added):
        lines.append(f"[modelo] + {name}")
        worst = max(worst, 1)
    for name in sorted(removed):
        lines.append(f"[modelo] - {name}")
        worst = max(worst, 1)
    for name, (a, b) in sorted(changed.items()):
        lines.append(f"[modelo] ~ {name} id {a} -> {b} "
                     "(ID mudou: o comportamento pode mudar)")
        worst = 2
    return lines, worst


def latest_two(directory: Path):
    files = sorted(directory.glob("snap-*.json"))
    return files[-2:] if len(files) >= 2 else None


def cmd_snap(directory: Path, label: str) -> int:
    directory.mkdir(parents=True, exist_ok=True)
    data = collect(label)
    stamp = datetime.now(timezone.utc).strftime("%Y%m%d-%H%M%SZ")
    path = directory / f"snap-{stamp}.json"
    if path.exists():
        print(f"ERRO: {path.name} já existe; espere 1 segundo e repita.")
        return EXIT_ERROR
    path.write_text(json.dumps(data, indent=2, sort_keys=True, ensure_ascii=False),
                    encoding="utf-8")
    present = sorted(n for n, i in data["tools"].items() if i["present"])
    print(path)
    print(f"python {data['python']} | venv: {'sim' if data['in_venv'] else 'NÃO'} | "
          f"pacotes: {len(data['packages'])} | "
          f"ferramentas: {', '.join(present) or '-'} | "
          f"modelos: {len(data['ollama_models'])}")
    if not data["in_venv"]:
        print("AVISO: fora de um venv; o snapshot reflete o Python do sistema.")
    return 0


def cmd_diff(directory: Path, old: Path | None, new: Path | None) -> int:
    if old is None or new is None:
        pair = latest_two(directory)
        if pair is None:
            print("ERRO: preciso de ao menos 2 snapshots (rode 'snap' duas vezes).")
            return EXIT_ERROR
        old, new = pair
    try:
        old_data = json.loads(old.read_text(encoding="utf-8"))
        new_data = json.loads(new.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        print(f"ERRO: não consegui ler os snapshots: {exc}")
        return EXIT_ERROR
    lines, worst = compare(old_data, new_data)
    print(f"Comparando {old.name} -> {new.name}")
    if not lines:
        print("Nenhuma mudança.")
        return 0
    for line in lines:
        print(line)
    return EXIT_MAJOR if worst == 2 else EXIT_CHANGES


def cmd_lock(out: Path) -> int:
    # Done in Python on purpose: 'pip freeze > file' in Windows PowerShell 5.1
    # can write UTF-16, which breaks 'pip install -r'.
    proc = subprocess.run([sys.executable, "-m", "pip", "freeze"],
                          capture_output=True, text=True, encoding="utf-8",
                          errors="replace", check=False)
    if proc.returncode != 0:
        print(f"ERRO: pip freeze falhou: {proc.stderr.strip()[:200]}")
        return EXIT_ERROR
    out.write_text(proc.stdout, encoding="utf-8", newline="\n")
    count = len([ln for ln in proc.stdout.splitlines() if ln.strip()])
    print(f"{out} gravado ({count} pacotes)")
    return 0


def main(argv: list[str] | None = None) -> int:
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8")  # accents in Windows consoles
    parser = argparse.ArgumentParser(description="Snapshot e comparação da pilha.")
    sub = parser.add_subparsers(dest="command", required=True)

    p_snap = sub.add_parser("snap", help="grava um snapshot")
    p_snap.add_argument("--dir", type=Path, default=Path("snapshots"))
    p_snap.add_argument("--label", default="")

    p_diff = sub.add_parser("diff", help="compara dois snapshots")
    p_diff.add_argument("--dir", type=Path, default=Path("snapshots"))
    p_diff.add_argument("old", nargs="?", type=Path)
    p_diff.add_argument("new", nargs="?", type=Path)

    p_lock = sub.add_parser("lock", help="grava requirements.lock")
    p_lock.add_argument("--out", type=Path, default=Path("requirements.lock"))

    args = parser.parse_args(argv)
    if args.command == "snap":
        return cmd_snap(args.dir, args.label)
    if args.command == "diff":
        if (args.old is None) != (args.new is None):
            parser.error("informe os dois arquivos (OLD NEW) ou nenhum")
        return cmd_diff(args.dir, args.old, args.new)
    return cmd_lock(args.out)


if __name__ == "__main__":
    sys.exit(main())