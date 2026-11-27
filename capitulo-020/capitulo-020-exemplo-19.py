# Agentes de IA na Prática
# Crie agentes autônomos em Python, do primeiro laço à produção
# Hélder Souza
# 2026
# © 2026 Hélder Souza. Todos os direitos reservados.
# Contato: helder.souza@mailfence.com

# GitHub: https://github.com/heldersouza-books/exemplos-livro-agente-ai/blob/main/capitulo-020/capitulo-020-exemplo-19.py
"""Tests for rotate_logs.py. Standard library only:
    python -m unittest -v test_rotate_logs
"""
from __future__ import annotations

import contextlib
import io
import os
import shutil
import tempfile
import time
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path

import rotate_logs as rl


class PickOldTests(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.tmp, ignore_errors=True)

    def make(self, name: str, days_old: float = 0.0) -> Path:
        path = self.tmp / name
        path.write_text("x", encoding="utf-8")
        if days_old > 0:
            past = time.time() - days_old * 86400
            os.utime(path, (past, past))
        return path

    def test_empty_dir(self):
        self.assertEqual(rl.pick_old([], 7, 5), [])

    def test_never_deletes_newest(self):
        files = [self.make("agent-20250101.jsonl", 100),
                 self.make("agent-20250110.jsonl", 100)]
        # both are 100 days old; even so, newest by name survives
        victims = rl.pick_old(files, max_days=7, keep=None)
        self.assertNotIn(files[-1], victims)

    def test_max_days(self):
        old = self.make("agent-20250101.jsonl", 30)
        new = self.make("agent-20250110.jsonl", 1)
        victims = rl.pick_old([old, new], max_days=7, keep=None)
        self.assertEqual(victims, [old])

    def test_keep(self):
        files = [self.make(f"agent-2025010{i}.jsonl", 0) for i in range(1, 6)]
        victims = rl.pick_old(files, max_days=None, keep=3)
        # keep the 3 newest, delete the 2 oldest; but newest is never chosen
        self.assertEqual(sorted(v.name for v in victims),
                         ["agent-20250101.jsonl", "agent-20250102.jsonl"])

    def test_keep_zero_is_treated_as_disabled(self):
        files = [self.make("agent-20250101.jsonl", 0)]
        self.assertEqual(rl.pick_old(files, max_days=None, keep=0), [])


class MainTests(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.tmp, ignore_errors=True)

    def run_main(self, argv):
        buffer = io.StringIO()
        with contextlib.redirect_stdout(buffer):
            code = rl.main(argv)
        return code, buffer.getvalue()

    def test_missing_dir(self):
        code, _ = self.run_main([str(self.tmp / "no")])
        self.assertEqual(code, 2)

    def test_dry_run_does_not_delete(self):
        for i in range(1, 4):
            (self.tmp / f"agent-2025010{i}.jsonl").write_text("x", encoding="utf-8")
        code, out = self.run_main([str(self.tmp), "--keep", "1", "--dry-run"])
        self.assertEqual(code, 0)
        self.assertIn("apagaria", out)
        self.assertEqual(len(list(self.tmp.glob("agent-*.jsonl"))), 3)


if __name__ == "__main__":
    unittest.main()