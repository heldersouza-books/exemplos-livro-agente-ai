# Agentes de IA na Prática
# Crie agentes autônomos em Python, do primeiro laço à produção
# Hélder Souza
# 2026
# © 2026 Hélder Souza. Todos os direitos reservados.
# Contato: helder.souza@mailfence.com

# GitHub: https://github.com/heldersouza-books/exemplos-livro-agente-ai/blob/main/capitulo-022/capitulo-022-exemplo-07.py
"""Single place that decides whether a write tool must ask the human.

Modes come from the batch policy (Guard._policy_for):
  allow -> proceed without asking (safe for services without a TTY)
  ask   -> ask once, through common.ask_human
  other -> never proceed (deny and dry_run are normally handled by the Guard)
"""
from __future__ import annotations

import common

GUARD_PROMPTS_ON_ASK = False


def confirm_write(mode: str, prompt: str) -> bool:
    """Return True when the write may proceed."""
    if mode == "allow":
        return True
    if mode == "ask":
        if GUARD_PROMPTS_ON_ASK:
            return True
        return common.ask_human(prompt)
    return False