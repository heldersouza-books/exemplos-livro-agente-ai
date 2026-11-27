# Agentes de IA na Prática
# Crie agentes autônomos em Python, do primeiro laço à produção
# Hélder Souza
# 2026
# © 2026 Hélder Souza. Todos os direitos reservados.
# Contato: helder.souza@mailfence.com

# GitHub: https://github.com/heldersouza-books/exemplos-livro-agente-ai/blob/main/capitulo-008/capitulo-008-exemplo-16.py
#!/usr/bin/env python3
"""check_env.py - read-only check of the book's standard project.

Python 3.11+, standard library only. Works on Windows, Linux and macOS.
It reads and reports; it never changes files, and it never prints secret values.
Código de saída: 0 quando não há falhas; 1 quando há pelo menos uma falha.
"""
from __future__ import annotations

import os
import platform
import re
import shutil
import stat
import subprocess
import sys
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LABELS = {"OK": "[ OK ]", "WARN": "[AVISO]", "FAIL": "[FALHA]", "INFO": "[INFO]"}
counts = {"OK": 0, "WARN": 0, "FAIL": 0, "INFO": 0}

REQUIRED_FILES = [
    ".gitignore", ".env.example", "requirements.txt", "agentlab/config.py",
    "agentlab/ver.py",
]
SKIP_DIRS = {".venv", ".git", "__pycache__", "node_modules", "workspace", "logs"}
# Looks for lines such as: api_key = "abcdef123456..." (value is never printed)
SECRET_PATTERN = re.compile(
    r"""(?i)\b\w*(api[_-]?key|secret|token|passw(or)?d)\w*\s*=\s*["'][^"'\s]{12,}["']"""
)


def report(level: str, name: str, detail: str) -> None:
    counts[level] += 1
    print(f"{LABELS[level]} {name}: {detail}")


def run(cmd: list[str], timeout: int = 10) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        cmd, capture_output=True, text=True, timeout=timeout, cwd=ROOT, check=False
    )


def check_system() -> None:
    print("=== Sistema ===")
    system, release, machine = platform.system(), platform.release(), platform.machine()
    report("INFO", "os", f"{system} {release} ({machine})")
    if "microsoft" in release.lower():
        report("INFO", "wsl", "executando dentro do WSL")
    if system == "Darwin":
        translated = run(["sysctl", "-n", "sysctl.proc_translated"]).stdout.strip()
        if translated == "1":
            report("WARN", "rosetta", "este Python está sob Rosetta 2 (x86_64 em Apple Silicon)")

    version = sys.version_info
    label = f"Python {version.major}.{version.minor}.{version.micro}"
    if version >= (3, 11):
        report("OK", "python", label)
    else:
        report("FAIL", "python", f"{label} encontrado; este livro exige 3.11 ou superior")

    if sys.prefix != sys.base_prefix:
        report("OK", "venv", f"ativo ({sys.prefix})")
    else:
        report("WARN", "venv", "nenhum ambiente virtual ativo; crie e ative .venv")
    if hasattr(os, "geteuid") and os.geteuid() == 0:
        report("WARN", "user", "executando como root; não rode agents como root")


def check_git() -> bool:
    """Return True when git is usable."""
    print("\n=== Ferramentas ===")
    git = shutil.which("git")
    if not git:
        report("FAIL", "git", "não encontrado no PATH")
        return False
    if platform.system() == "Darwin" and run(["xcode-select", "-p"]).returncode != 0:
        report("FAIL", "git", "Command Line Tools ausentes (consulte o Capítulo 6)")
        return False
    result = run([git, "--version"])
    if result.returncode != 0:
        report("FAIL", "git", "o comando de versão falhou")
        return False
    report("OK", "git", result.stdout.strip() or "executável encontrado")
    if shutil.which("docker"):
        result = run(["docker", "--version"])
        if result.returncode != 0:
            report("WARN", "docker", "o comando de versão falhou")
        else:
            report("OK", "docker", result.stdout.strip() or "executável encontrado")
    else:
        report("INFO", "docker", "não instalado (opcional até a seção Docker do Capítulo 7)")
    return True


def check_layout() -> None:
    print("\n=== Estrutura do projeto ===")
    missing = [name for name in REQUIRED_FILES if not (ROOT / name).exists()]
    if missing:
        report("FAIL", "layout", "ausentes: " + ", ".join(missing))
    else:
        report("OK", "layout", "arquivos obrigatórios presentes")


def gitignore_lines() -> set[str]:
    path = ROOT / ".gitignore"
    if not path.is_file():
        return set()
    return {line.strip() for line in path.read_text(encoding="utf-8").splitlines()}


def check_secrets(git_ok: bool) -> None:
    print("\n=== Segredos ===")
    env_path = ROOT / ".env"
    ignored = gitignore_lines()

    if ".env" in ignored:
        report("OK", ".gitignore", ".env está ignorado")
    else:
        report("FAIL", ".gitignore", ".env não está listado; adicione-o antes do primeiro commit")
    if ".venv/" not in ignored and ".venv" not in ignored:
        report("WARN", ".gitignore", ".venv/ não está listado")

    if not env_path.is_file():
        report("INFO", ".env", "não encontrado (copie .env.example para .env e edite-o)")
    elif os.name == "nt":
        report("INFO", ".env", "verificação de permissões ignorada no Windows (use icacls; consulte o capítulo)")
    else:
        mode = stat.S_IMODE(env_path.stat().st_mode)
        if mode & 0o077:
            report("WARN", ".env", f"modo {mode:o} permite acesso amplo; execute: chmod 600 .env")
        else:
            report("OK", ".env", f"modo {mode:o}")

    if git_ok:
        inside = run(["git", "rev-parse", "--is-inside-work-tree"])
        if inside.returncode != 0:
                report("INFO", "git repo", "ainda não é um repositório Git (execute: git init)")
        else:
            tracked = run(["git", "ls-files", "--error-unmatch", ".env"])
            if tracked.returncode == 0:
                report("FAIL", "git", ".env está RASTREADO pelo Git: remova-o e revogue as chaves")
            else:
                report("OK", "git", ".env não está rastreado")

    hits: list[str] = []
    for path in ROOT.rglob("*.py"):
        if SKIP_DIRS & set(path.relative_to(ROOT).parts) or path.name == "check_env.py":
            continue
        for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
            if SECRET_PATTERN.search(line):
                hits.append(f"{path.relative_to(ROOT).as_posix()}:{number}")
    if hits:
        report("FAIL", "segredos no código", "atribuição suspeita em " + ", ".join(hits))
    else:
        report("OK", "segredos no código", "nenhuma atribuição suspeita em arquivos .py")


def check_settings() -> None:
    print("\n=== Configuração ===")
    sys.path.insert(0, str(ROOT))
    try:
        from agentlab.config import ConfigError, load_settings
    except ImportError as exc:
        report("FAIL", "configuração", f"não foi possível importar agentlab.config ({exc})")
        return
    try:
        settings = load_settings(ROOT / ".env")
    except ConfigError as exc:
        report("WARN", "configuração", str(exc))
        return
    report("OK", "configuração", settings.describe())

    if settings.provider == "ollama":
        url = settings.base_url.rstrip("/") + "/api/tags"
        if not url.startswith(("http://", "https://")):
            report("WARN", "ollama", "LLM_BASE_URL deve começar com http:// ou https://")
            return
        try:
            with urllib.request.urlopen(url, timeout=2) as response:  # noqa: S310
                report("OK", "ollama", f"conexão disponível (HTTP {response.status})")
        except (urllib.error.URLError, TimeoutError, ValueError, OSError):
            report("INFO", "ollama", "não foi possível conectar; confira LLM_BASE_URL e se o Ollama está em execução")


def main() -> int:
    check_system()
    git_ok = check_git()
    check_layout()
    check_secrets(git_ok)
    check_settings()
    print(f"\nResumo: {counts['OK']} OK, {counts['WARN']} AVISO, {counts['FAIL']} FALHA")
    return 1 if counts["FAIL"] else 0


if __name__ == "__main__":
    sys.exit(main())