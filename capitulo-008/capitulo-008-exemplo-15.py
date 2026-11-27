# Agentes de IA na Prática
# Crie agentes autônomos em Python, do primeiro laço à produção
# Hélder Souza
# 2026
# © 2026 Hélder Souza. Todos os direitos reservados.
# Contato: helder.souza@mailfence.com

# GitHub: https://github.com/heldersouza-books/exemplos-livro-agente-ai/blob/main/capitulo-008/capitulo-008-exemplo-15.py
"""ver.py — exibe cada passo do agente com cores e fallback sem cor.

Versão: 1.0.0 (Capítulo 1)

Fornece `linha_passo(...)` e `parar(...)` para que o agente imprima, a cada
etapa: número da etapa, decisão, ferramenta e argumentos, resultado
observado, tokens/custo estimados e motivo de parada.

As cores ANSI só são usadas quando o terminal as suporta. Desative com a
variável de ambiente `NO_COLOR` (qualquer valor) ou quando a saída não é um
terminal (TTY).

As linhas nunca excedem 80 colunas: resultados longos são truncados com "...",
de modo que a saída cabe em qualquer terminal e em impressão (livro PDF).
"""
from __future__ import annotations

import os
import sys
from typing import Optional

__all__ = ["linha_passo", "parar", "supports_color", "__versao__"]

__versao__ = "1.0.0"

# Estimativa didática: cada chamada ao (falso) modelo custa cerca de 40 tokens.
ESTIMATIVA_TOKENS_POR_PASSO = 40

# Largura máxima de coluna da saída (impressão e terminal).
LARGURA_MAXIMA = 80


def supports_color() -> bool:
    """Retorna True se o terminal provavelmente suporta cores ANSI."""
    if "NO_COLOR" in os.environ:
        return False
    if not sys.stdout.isatty():
        return False
    try:
        import curses

        curses.setupterm()
        return curses.tigetnum("colors") > 0
    except Exception:
        return os.environ.get("TERM", "dumb") not in ("dumb", "")


_COLOR = supports_color()
_BOLD = "\033[1m" if _COLOR else ""
_RED = "\033[31m" if _COLOR else ""
_GREEN = "\033[32m" if _COLOR else ""
_YELLOW = "\033[33m" if _COLOR else ""
_CYAN = "\033[36m" if _COLOR else ""
_RESET = "\033[0m" if _COLOR else ""


def _trunca(texto: str, limite: int) -> str:
    """Devolve texto com no máximo `limite` colunas, truncando com '...'."""
    if limite < 4:
        return texto[:limite]
    if len(texto) > limite:
        return texto[: limite - 3] + "..."
    return texto


def linha_passo(
    numero: int,
    decisao: str,
    ferramenta: Optional[str],
    argumentos: Optional[dict],
    resultado: str,
    custo_estimado: Optional[int] = None,
    motivo: Optional[str] = None,
) -> None:
    """Imprime uma linha descrevendo um passo do agente (máx. 80 colunas)."""
    partes = [
        f"{_BOLD}passo {numero}{_RESET}",
        f"{_CYAN}decisão:{_RESET} {decisao}",
    ]
    if ferramenta:
        arg_txt = ""
        if argumentos:
            arg_txt = " " + ", ".join(f"{k}={v!r}" for k, v in argumentos.items())
        partes.append(f"{_YELLOW}ferramenta:{_RESET} {ferramenta}{arg_txt}")
    partes.append(f"resultado: {resultado}")
    custo = custo_estimado if custo_estimado is not None else ESTIMATIVA_TOKENS_POR_PASSO
    partes.append(f"custo_est: {custo} tokens")
    if motivo:
        partes.append(f"{_RED}motivo:{_RESET} {motivo}")
    linha = " | ".join(partes)
    print(_trunca(linha, LARGURA_MAXIMA))


def parar(motivo: str) -> str:
    """Imprime o motivo de parada e o retorna."""
    print(f"{_BOLD}{_RED}parada:{_RESET} {motivo}{_RESET}")
    return motivo