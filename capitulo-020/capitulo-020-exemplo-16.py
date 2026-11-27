# Agentes de IA na Prática
# Crie agentes autônomos em Python, do primeiro laço à produção
# Hélder Souza
# 2026
# © 2026 Hélder Souza. Todos os direitos reservados.
# Contato: helder.souza@mailfence.com

# GitHub: https://github.com/heldersouza-books/exemplos-livro-agente-ai/blob/main/capitulo-020/capitulo-020-exemplo-16.py
"""Daily report wrapper (Chapter 19).

Reads env from --env-file, chooses a rotated log path and runs fw_agent in
batch mode with the given policy. Exits with the agent's exit code.
"""
from __future__ import annotations

import argparse
import os
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

DEFAULT_TASK = (
    "Liste os arquivos da pasta . e escreva um resumo em até 3 linhas sobre "
    "o conteúdo geral. Não crie nem modifique arquivos."
)


def read_env_file(path: Path) -> dict:
    env: dict[str, str] = {}
    for raw in path.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        if "=" not in line:
            continue
        key, value = line.split("=", 1)
        env[key.strip()] = value.strip().strip('"').strip("'")
    return env


def rotated_log_path(log_dir: Path) -> Path:
    log_dir.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now(timezone.utc).strftime("%Y%m%d-%H%M%SZ")
    return log_dir / f"agent-{stamp}.jsonl"


def main(argv: list[str] | None = None) -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description="Wrapper diário do fw_agent.")
    parser.add_argument("--policy", type=Path, required=True)
    parser.add_argument("--env-file", type=Path, default=None,
                        help="arquivo com KEY=VALUE (um por linha)")
    parser.add_argument("--log-dir", type=Path, default=Path("logs"))
    parser.add_argument("--task", default=DEFAULT_TASK)
    parser.add_argument("--max-seconds", type=int, default=300)
    parser.add_argument("--python", default=sys.executable)
    args = parser.parse_args(argv)

    if not args.policy.exists():
        print(f"ERRO: política não encontrada: {args.policy}", file=sys.stderr)
        return 2

    env = dict(os.environ)
    if args.env_file is not None:
        if not args.env_file.exists():
            print(f"ERRO: env-file não encontrado: {args.env_file}", file=sys.stderr)
            return 2
        env.update(read_env_file(args.env_file))

    log_path = rotated_log_path(args.log_dir)
    env["FW_LOG"] = str(log_path)

    command = [
        args.python, "fw_agent.py", args.task,
        "--batch", "--policy", str(args.policy),
        "--max-seconds", str(args.max_seconds),
    ]
    try:
        proc = subprocess.run(
            command, stdin=subprocess.DEVNULL,
            capture_output=False, text=True,
            timeout=args.max_seconds + 30, env=env,
        )
    except subprocess.TimeoutExpired:
        print(f"TIMEOUT: agent excedeu {args.max_seconds + 30}s", file=sys.stderr)
        return 124
    return proc.returncode


if __name__ == "__main__":
    sys.exit(main())