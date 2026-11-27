# Agentes de IA na Prática
# Crie agentes autônomos em Python, do primeiro laço à produção
# Hélder Souza
# 2026
# © 2026 Hélder Souza. Todos os direitos reservados.
# Contato: helder.souza@mailfence.com

# GitHub: https://github.com/heldersouza-books/exemplos-livro-agente-ai/blob/main/capitulo-021/capitulo-021-exemplo-05.py
"""Tests for the batch policy added to guards.py in Chapter 19:
    python -m unittest -v test_policy
"""
from __future__ import annotations

import time
import unittest
from unittest import mock

import guards
from test_guards import WorkspaceCase


class PolicyResolutionTests(WorkspaceCase):
    def test_allow_deny_dry_run_and_ask(self):
        guard = self.make_guard()
        guard.policy = {"ferramentas": {"a": "allow", "b": "deny", "c": "dry_run",
                                        "d": "ask"}, "padrao": "deny"}
        self.assertEqual(guard._policy_for("a"), "allow")
        self.assertEqual(guard._policy_for("b"), "deny")
        self.assertEqual(guard._policy_for("c"), "dry_run")
        self.assertEqual(guard._policy_for("d"), "ask")

    def test_default_falls_back_when_tool_is_missing(self):
        guard = self.make_guard()
        guard.policy = {"ferramentas": {"a": "allow"}, "padrao": "deny"}
        self.assertEqual(guard._policy_for("z"), "deny")

    def test_invalid_value_becomes_deny(self):
        guard = self.make_guard()
        guard.policy = {"ferramentas": {"a": "sometimes"}}
        self.assertEqual(guard._policy_for("a"), "deny")


class BatchBehaviorTests(WorkspaceCase):
    def test_dry_run_does_not_write(self):
        guard = self.make_guard()
        guard.policy = {"ferramentas": {"create_note": "dry_run"}, "padrao": "deny"}
        with mock.patch("common.ask_human", return_value=True) as ask:
            out = guard.call("create_note", name="x", text="y")
        ask.assert_not_called()
        self.assertTrue(out.startswith("SIMULATED"))
        self.assertEqual(self.read_log()[-1]["status"], "dry_run")

    def test_allow_executes(self):
        guard = self.make_guard()
        guard.policy = {"ferramentas": {"read_file": "allow"}, "padrao": "deny"}
        out = guard.call("read_file", path="about.txt")
        self.assertTrue(out.startswith("<<<DATA"))


class WallClockTests(WorkspaceCase):
    def test_zero_disables(self):
        guard = self.make_guard(max_seconds=0)
        guard.call("list_files", path=".")

    def test_limit_triggers(self):
        guard = self.make_guard(max_seconds=1)
        guard.started_at = time.monotonic() - 10
        with self.assertRaises(guards.LimitReached):
            guard.call("list_files", path=".")


if __name__ == "__main__":
    unittest.main()