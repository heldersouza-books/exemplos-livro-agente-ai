# Agentes de IA na Prática
# Crie agentes autônomos em Python, do primeiro laço à produção
# Hélder Souza
# 2026
# © 2026 Hélder Souza. Todos os direitos reservados.
# Contato: helder.souza@mailfence.com

# GitHub: https://github.com/heldersouza-books/exemplos-livro-agente-ai/blob/main/capitulo-005/capitulo-005-exemplo-16.py
"""doctor.py - verifica ferramentas do ambiente de desenvolvimento.

Versão: 1.0.0 (Capítulo 4)

Não altera nada no sistema: apenas lê e relata. Saída com ✔/✘.
Não testado nesta edição (executa apenas no Windows).
"""
from __future__ import annotations

import shutil
import sys

TOOLS = [
    ("python", "python", ["--version"]),
    ("git", "git", ["--version"]),
    ("winget", "winget", ["--version"]),
    ("pwsh", "pwsh", ["--version"]),
    ("docker", "docker", ["--version"]),
    ("node", "node", ["--version"]),
]


def check(name: str, cmd: str, version_args: list[str]) -> str:
    path = shutil.which(cmd)
    if path is None:
        return f"✘ {name:<10} não encontrado no PATH"
    import subprocess

    try:
        result = subprocess.run(
            [cmd] + version_args, capture_output=True, text=True, timeout=10
        )
        if result.returncode == 0:
            output = (result.stdout or result.stderr or "").strip().split("\n")[0]
            return f"✔ {name:<10} {output}"
        return f"✘ {name:<10} encontrado, mas não executou"
    except (subprocess.TimeoutExpired, OSError):
        return f"✘ {name:<10} erro ao executar"


def main() -> None:
    print("=== doctor.py — ambiente Windows ===")
    print()
    for name, cmd, args in TOOLS:
        print(check(name, cmd, args))
    print()
    python_version = sys.version
    print(f"✔ Python interpretador: {python_version}")


if __name__ == "__main__":
    main()