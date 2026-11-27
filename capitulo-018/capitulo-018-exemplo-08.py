# Agentes de IA na Prática
# Crie agentes autônomos em Python, do primeiro laço à produção
# Hélder Souza
# 2026
# © 2026 Hélder Souza. Todos os direitos reservados.
# Contato: helder.souza@mailfence.com

# GitHub: https://github.com/heldersouza-books/exemplos-livro-agente-ai/blob/main/capitulo-018/capitulo-018-exemplo-08.py
"""Tests for the Chapter 17 hardening of guards.py.

    python -m unittest -v test_hardening
"""
from __future__ import annotations

import unittest
from unittest import mock

import guards
from test_guards import WorkspaceCase


class HardeningTests(WorkspaceCase):
    def test_tool_argument_called_name_works(self):
        # Regression: "name" used to collide with the first parameter of call().
        with mock.patch("common.ask_human", return_value=True):
            out = self.make_guard().call("create_note", name="a", text="hello")
        self.assertIn("notes/a.txt", out)

    def test_extra_argument_is_invalid(self):
        out = self.make_guard().call("read_file", path="about.txt", mode="w")
        self.assertEqual(out, "ERROR: invalid arguments")
        self.assertEqual(self.read_log()[-1]["status"], "invalid")

    def test_missing_argument_is_invalid(self):
        out = self.make_guard().call("read_file")
        self.assertEqual(out, "ERROR: invalid arguments")

    def test_invalid_arguments_count_as_calls(self):
        guard = self.make_guard(max_tool_calls=2)
        guard.call("read_file")
        guard.call("read_file")
        with self.assertRaises(guards.LimitReached):
            guard.call("read_file", path="about.txt")

    def test_bad_arguments_never_reach_the_human(self):
        with mock.patch("common.ask_human", return_value=True) as ask:
            out = self.make_guard().call("create_note", name="a", text="x", force=True)
        self.assertEqual(out, "ERROR: invalid arguments")
        ask.assert_not_called()

    def test_listing_is_fenced(self):
        out = self.make_guard().call("list_files", path=".")
        self.assertTrue(out.startswith("<<<DATA ref="))
        self.assertTrue(out.endswith("DATA>>>"))
        self.assertIn("about.txt", out)


if __name__ == "__main__":
    unittest.main()