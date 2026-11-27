# Agentes de IA na Prática
# Crie agentes autônomos em Python, do primeiro laço à produção
# Hélder Souza
# 2026
# © 2026 Hélder Souza. Todos os direitos reservados.
# Contato: helder.souza@mailfence.com

# GitHub: https://github.com/heldersouza-books/exemplos-livro-agente-ai/blob/main/capitulo-019/capitulo-019-exemplo-12.py
"""Tests for the Chapter 18 additions to guards.py:
    python -m unittest -v test_budget
"""
from __future__ import annotations

import json
import unittest

import guards
from test_guards import WorkspaceCase


class BudgetTests(WorkspaceCase):
    def test_record_llm_sums_tokens(self):
        guard = self.make_guard()
        guard.record_llm(100, 20, 500)
        guard.record_llm(50, 10, 250)
        self.assertEqual(guard.prompt_tokens, 150)
        self.assertEqual(guard.completion_tokens, 30)
        self.assertEqual(guard.llm_ms, 750)
        self.assertEqual(guard.llm_calls, 2)

    def test_record_llm_tolerates_missing_usage(self):
        guard = self.make_guard()
        guard.record_llm(None, None, 300)
        self.assertEqual(guard.prompt_tokens, 0)
        self.assertEqual(guard.llm_ms, 300)
        self.assertEqual(guard.llm_calls, 1)

    def test_budget_triggers_limit_reached(self):
        guard = self.make_guard(max_prompt_tokens=1000)
        guard.record_llm(400, 10, 100)
        guard.record_llm(400, 10, 100)
        with self.assertRaises(guards.LimitReached):
            guard.record_llm(400, 10, 100)

    def test_budget_zero_disables_check(self):
        guard = self.make_guard(max_prompt_tokens=0)
        for _ in range(10):
            guard.record_llm(1_000_000, 0, 1)  # would blow any real budget

    def test_end_writes_totals(self):
        guard = self.make_guard()
        guard.record_llm(100, 20, 500)
        guard.end("ok")
        records = self.read_log()
        last = records[-1]
        self.assertEqual(last["event"], "end")
        self.assertEqual(last["status"], "ok")
        self.assertEqual(last["args"]["prompt_tokens"], 100)
        self.assertEqual(last["args"]["llm_calls"], 1)

    def test_llm_event_is_logged(self):
        guard = self.make_guard()
        guard.record_llm(10, 5, 42)
        last = self.read_log()[-1]
        self.assertEqual(last["event"], "llm")
        self.assertEqual(last["args"]["elapsed_ms"], 42)


if __name__ == "__main__":
    unittest.main()