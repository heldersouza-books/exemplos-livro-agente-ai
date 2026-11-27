# Agentes de IA na Prática
# Crie agentes autônomos em Python, do primeiro laço à produção
# Hélder Souza
# 2026
# © 2026 Hélder Souza. Todos os direitos reservados.
# Contato: helder.souza@mailfence.com

# GitHub: https://github.com/heldersouza-books/exemplos-livro-agente-ai/blob/main/capitulo-016/capitulo-016-exemplo-10.py
"""The ONLY file in this chapter that depends on Chapter 13/14 internals.

If your tools.py differs from what the book assumes, fix it here and nowhere else.
"""
from __future__ import annotations

import kb_tools  # noqa: F401  (registers search_knowledge in the registry)
import tools


def load_tools() -> dict:
    """Return the tool registry: name -> Tool (needs .description, .parameters,
    .writes and .func)."""
    return tools.TOOLS


def validate(tool, args: dict) -> list[str]:
    """Return a list of problems (empty list = valid)."""
    try:
        tools.validate_args(tool.parameters, args)
    except ValueError as exc:
        return [str(exc)]
    return []