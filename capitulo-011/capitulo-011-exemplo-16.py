# Agentes de IA na Prática
# Crie agentes autônomos em Python, do primeiro laço à produção
# Hélder Souza
# 2026
# © 2026 Hélder Souza. Todos os direitos reservados.
# Contato: helder.souza@mailfence.com

# GitHub: https://github.com/heldersouza-books/exemplos-livro-agente-ai/blob/main/capitulo-011/capitulo-011-exemplo-16.py
#!/usr/bin/env python3
"""make_config.py - print the "mcpServers" JSON entry for notes_server.py.

Python 3.11+, standard library only. It only PRINTS: it never edits a host's
configuration file. Run it with the project's virtual environment active, so that
the printed Python path is the one that has the "mcp" package installed.

Usage: python make_config.py [--name notes] [--notes-dir PATH]
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path


def main() -> int:
    parser = argparse.ArgumentParser(description="Print an mcpServers entry for notes_server.py.")
    parser.add_argument("--name", default="notes", help="name of the server in the host")
    parser.add_argument("--notes-dir", default=None, help="folder with notes (sets NOTES_DIR)")
    args = parser.parse_args()

    if sys.prefix == sys.base_prefix:
        print("Aviso: o ambiente virtual não parece estar ativo; "
              "o caminho do Python abaixo pode não ter o pacote 'mcp'.", file=sys.stderr)

    server = Path(__file__).resolve().parent / "notes_server.py"
    entry: dict = {"command": sys.executable, "args": [str(server)]}
    if args.notes_dir:
        entry["env"] = {"NOTES_DIR": str(Path(args.notes_dir).resolve())}

    # json.dumps escapes backslashes correctly (Windows paths).
    print(json.dumps({"mcpServers": {args.name: entry}}, indent=2, ensure_ascii=False))
    print("Copie o bloco acima e mescle-o com a configuração do seu host.", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
