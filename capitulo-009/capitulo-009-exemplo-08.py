# Agentes de IA na Prática
# Crie agentes autônomos em Python, do primeiro laço à produção
# Hélder Souza
# 2026
# © 2026 Hélder Souza. Todos os direitos reservados.
# Contato: helder.souza@mailfence.com

# GitHub: https://github.com/heldersouza-books/exemplos-livro-agente-ai/blob/main/capitulo-009/capitulo-009-exemplo-08.py
"""test_calc.py - unit tests for calc.py (standard library only).

Run from the project folder:  python -m unittest -v
"""
import unittest

import calc


class AverageTests(unittest.TestCase):
    def test_basic(self):
        self.assertEqual(calc.average([2, 4, 6]), 4.0)

    def test_single_value(self):
        self.assertEqual(calc.average([5]), 5.0)

    def test_empty_list_is_rejected(self):
        with self.assertRaises(ValueError):
            calc.average([])


class PercentageTests(unittest.TestCase):
    def test_basic(self):
        self.assertEqual(calc.percentage(25, 200), 12.5)

    def test_zero_whole_is_rejected(self):
        with self.assertRaises(ValueError):
            calc.percentage(1, 0)


class ClampTests(unittest.TestCase):
    def test_inside_range(self):
        self.assertEqual(calc.clamp(5, 0, 10), 5)

    def test_below_range(self):
        self.assertEqual(calc.clamp(-5, 0, 10), 0)

    def test_above_range(self):
        self.assertEqual(calc.clamp(15, 0, 10), 10)

    def test_invalid_range_is_rejected(self):
        with self.assertRaises(ValueError):
            calc.clamp(1, 10, 0)


if __name__ == "__main__":
    unittest.main()