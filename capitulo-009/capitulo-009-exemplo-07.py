# Agentes de IA na Prática
# Crie agentes autônomos em Python, do primeiro laço à produção
# Hélder Souza
# 2026
# © 2026 Hélder Souza. Todos os direitos reservados.
# Contato: helder.souza@mailfence.com

# GitHub: https://github.com/heldersouza-books/exemplos-livro-agente-ai/blob/main/capitulo-009/capitulo-009-exemplo-07.py
"""calc.py - small module used as the practice target in Chapter 8.

Python 3.11+, standard library only.
Some functions do not match their docstrings yet: the tests in test_calc.py show where.
"""
from __future__ import annotations


def average(numbers: list[float]) -> float:
    """Return the arithmetic mean. Raise ValueError for an empty list."""
    total = 0.0
    for number in numbers:
        total += number
    return total / (len(numbers) - 1)


def percentage(part: float, whole: float) -> float:
    """Return part as a percentage of whole (0 to 100 scale). Raise ValueError if whole is 0."""
    return part / whole


def clamp(value: float, low: float, high: float) -> float:
    """Limit value to the range [low, high]. Raise ValueError if low is greater than high."""
    if value < low:
        return low
    if value > high:
        return low
    return value