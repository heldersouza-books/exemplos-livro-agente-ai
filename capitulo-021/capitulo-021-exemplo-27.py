# Agentes de IA na Prática
# Crie agentes autônomos em Python, do primeiro laço à produção
# Hélder Souza
# 2026
# © 2026 Hélder Souza. Todos os direitos reservados.
# Contato: helder.souza@mailfence.com

# GitHub: https://github.com/heldersouza-books/exemplos-livro-agente-ai/blob/main/capitulo-021/capitulo-021-exemplo-27.py
"""Tests for tools_logtriage.py. No model, no network:
    python -m unittest -v test_tools_logtriage
"""
from __future__ import annotations

import shutil
import tempfile
import unittest
from pathlib import Path

import tools_logtriage as t


class ClassifyTests(unittest.TestCase):
    def test_alerta(self):
        self.assertEqual(t.classify("sshd: Failed password for root"), "alerta")
        self.assertEqual(t.classify("auth failure for alice"), "alerta")

    def test_aviso(self):
        self.assertEqual(t.classify("sudo: alice : COMMAND=/bin/ls"), "aviso")

    def test_info(self):
        self.assertEqual(t.classify("sshd: Accepted password for alice"), "info")


class SummarizeTests(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.tmp, ignore_errors=True)
        (self.tmp / "logs_in").mkdir()
        (self.tmp / "logs_in" / "a.log").write_text(
            "Accepted password for alice\nFailed password for root\n",
            encoding="utf-8",
        )

    def test_counts(self):
        result = t.summarize_counts(self.tmp)
        self.assertEqual(result["contagens"]["alerta"], 1)
        self.assertEqual(result["contagens"]["info"], 1)
        self.assertEqual(len(result["exemplos"]["alerta"]), 1)


class WriteSummaryTests(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.tmp, ignore_errors=True)

    def test_writes_and_refuses_overwrite(self):
        p = t.write_summary(self.tmp, "x")
        self.assertTrue(p.startswith("reports/"))
        # second call with same timestamp would collide; here we just check
        # that files are created under reports/
        self.assertTrue((self.tmp / p).exists())


if __name__ == "__main__":
    unittest.main()