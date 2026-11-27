# Agentes de IA na Prática
# Crie agentes autônomos em Python, do primeiro laço à produção
# Hélder Souza
# 2026
# © 2026 Hélder Souza. Todos os direitos reservados.
# Contato: helder.souza@mailfence.com

# GitHub: https://github.com/heldersouza-books/exemplos-livro-agente-ai/blob/main/capitulo-022/capitulo-022-exemplo-10.py
"""Tests for approval.py and a diagnostic of the Guard's prompting:
    python -m unittest -v test_approval
"""
from __future__ import annotations

import unittest
from unittest import mock

import approval
from test_guards import WorkspaceCase


class ConfirmWriteTests(unittest.TestCase):
    def test_allow_never_prompts(self):
        with mock.patch("common.ask_human", return_value=False) as ask:
            self.assertTrue(approval.confirm_write("allow", "p"))
        ask.assert_not_called()

    def test_ask_returns_human_yes(self):
        with mock.patch("common.ask_human", return_value=True) as ask:
            self.assertTrue(approval.confirm_write("ask", "prompt"))
        ask.assert_called_once_with("prompt")

    def test_ask_returns_human_no(self):
        with mock.patch("common.ask_human", return_value=False):
            self.assertFalse(approval.confirm_write("ask", "p"))

    def test_other_modes_never_proceed_and_never_prompt(self):
        for mode in ("deny", "dry_run", "banana"):
            with mock.patch("common.ask_human", return_value=True) as ask:
                self.assertFalse(approval.confirm_write(mode, "p"))
            ask.assert_not_called()

    def test_guard_flag_skips_second_prompt(self):
        with mock.patch.object(approval, "GUARD_PROMPTS_ON_ASK", True):
            with mock.patch("common.ask_human", return_value=False) as ask:
                self.assertTrue(approval.confirm_write("ask", "p"))
        ask.assert_not_called()


class GuardApprovalTests(WorkspaceCase):
    def _guard_with(self, mode):
        guard = self.make_guard()
        guard.register("dummy_write", lambda: "ok", is_write=True)
        guard.policy = {"ferramentas": {"dummy_write": mode}, "padrao": "deny"}
        return guard

    def test_allow_never_prompts(self):
        # Hard requirement: batch with 'allow' must not need a human.
        guard = self._guard_with("allow")
        with mock.patch("common.ask_human", return_value=False) as ask:
            out = guard.call("dummy_write")
        ask.assert_not_called()
        self.assertIn("ok", out)

    def test_ask_prompts_at_most_once(self):
        # Diagnostic: tells you whether the Guard asks by itself on 'ask'.
        guard = self._guard_with("ask")
        with mock.patch("common.ask_human", return_value=True) as ask:
            guard.call("dummy_write")
        print(f"\n[diagnóstico] o Guard perguntou {ask.call_count}x em 'ask'")
        self.assertLessEqual(ask.call_count, 1)


if __name__ == "__main__":
    unittest.main()