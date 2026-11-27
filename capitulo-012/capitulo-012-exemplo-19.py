# Agentes de IA na Prática
# Crie agentes autônomos em Python, do primeiro laço à produção
# Hélder Souza
# 2026
# © 2026 Hélder Souza. Todos os direitos reservados.
# Contato: helder.souza@mailfence.com

# GitHub: https://github.com/heldersouza-books/exemplos-livro-agente-ai/blob/main/capitulo-012/capitulo-012-exemplo-19.py
"""test_tools.py - unit tests for the Chapter 11 helpers (standard library only).

Run from the project folder:  python -m unittest -v
"""
import tempfile
import unittest
from pathlib import Path

import analyze_log
import check_citations
import context_budget
import lint_prompt


class LintPromptTests(unittest.TestCase):
    GOOD = (
        "## Objetivo\nFazer os testes passarem.\n"
        "## Escopo\nAlterar somente `calc.py`.\n"
        "## Restrições\nNão altere os testes.\n"
        "## Critério de aceitação\n`python -m unittest -v` termina com OK.\n"
        "## Entrega\nListe as mudanças.\n"
    )

    def levels(self, text):
        return [(level, name) for level, name, _ in lint_prompt.analyze(text)]

    def test_complete_task_has_no_fail(self):
        self.assertFalse([item for item in self.levels(self.GOOD) if item[0] == "FAIL"])

    def test_missing_acceptance_fails(self):
        text = self.GOOD.replace("## Critério de aceitação\n`python -m unittest -v` termina com OK.\n", "")
        self.assertIn(("FAIL", "aceitação"), self.levels(text))

    def test_acceptance_without_command_fails(self):
        text = self.GOOD.replace("`python -m unittest -v` termina com OK.", "Tudo funcionando.")
        self.assertIn(("FAIL", "aceitação"), self.levels(text))

    def test_vague_words_warn(self):
        results = lint_prompt.analyze("Objetivo: melhore o código.")
        self.assertTrue(any(level == "WARN" and name == "vago" for level, name, _ in results))

    def test_normalize_removes_accents(self):
        self.assertEqual(lint_prompt.normalize("Restrições"), "restricoes")


class ContextBudgetTests(unittest.TestCase):
    def test_estimate_tokens(self):
        self.assertEqual(context_budget.estimate_tokens(""), 0)
        self.assertEqual(context_budget.estimate_tokens("a" * 35), 10)
        self.assertEqual(context_budget.estimate_tokens("a" * 36), 11)

    def test_secret_line_is_found_without_value(self):
        lines = context_budget.find_secret_lines('ok\napi_key = "abcdef1234567890xyz"\n')
        self.assertEqual(lines, [2])

    def test_duplicates_across_files(self):
        shared = "Never read or write files named .env or .env.*."
        found = context_budget.find_duplicates({"a.md": shared + "\nx", "b.md": "y\n" + shared})
        self.assertEqual(len(found), 1)

    def test_count_list_items(self):
        self.assertEqual(context_budget.count_list_items("- a\n* b\n1. c\nplain\n"), 3)


class CitationTests(unittest.TestCase):
    def test_extract_with_quote(self):
        found = check_citations.extract_citations('- app.log:4 — "payment gateway timeout"')
        self.assertEqual(len(found), 1)
        self.assertEqual((found[0]["file"], found[0]["line"], found[0]["quote"]),
                         ("app.log", 4, "payment gateway timeout"))

    def test_ignores_times_and_urls(self):
        text = "At 08:15:31 see http://example.com:8080/x and 2025-03-01"
        self.assertEqual(check_citations.extract_citations(text), [])

    def test_verify(self):
        with tempfile.TemporaryDirectory() as tmp:
            workspace = Path(tmp).resolve()
            (workspace / "app.log").write_text("one\ntwo ERROR here\n", encoding="utf-8")
            (workspace / ".env").write_text("X=1\n", encoding="utf-8")
            cache: dict = {}

            def level(file, line, quote):
                citation = {"file": file, "line": line, "quote": quote, "answer_line": 1}
                return check_citations.verify(workspace, citation, cache)[0]

            self.assertEqual(level("app.log", 2, "error here"), "OK")
            self.assertEqual(level("app.log", 2, "missing"), "FAIL")
            self.assertEqual(level("app.log", 9, None), "FAIL")
            self.assertEqual(level("nope.log", 1, None), "FAIL")
            self.assertEqual(level("app.log", 1, None), "WARN")
            self.assertEqual(level(".env", 1, None), "FAIL")


class AnalyzeLogTests(unittest.TestCase):
    @staticmethod
    def call(tool, path, error=False):
        return {"event": "tool_call", "tool": tool, "args": {"path": path}, "error": error}

    def test_healthy_session(self):
        calls = [self.call("list_files", "."), self.call("read_file", "a.txt")]
        results = analyze_log.analyze_session(calls, {"stop_reason": "answer", "steps": 3})
        self.assertFalse([item for item in results if item[0] != "OK"])

    def test_repeated_call_fails(self):
        calls = [self.call("read_file", "a.txt")] * 3
        levels = [level for level, name, _ in analyze_log.analyze_session(calls, None) if name == "repetição"]
        self.assertEqual(levels, ["FAIL"])

    def test_ping_pong(self):
        keys = [("a", "1"), ("b", "2"), ("a", "1"), ("b", "2")]
        self.assertEqual(analyze_log.find_ping_pong(keys), (1, 4))
        self.assertIsNone(analyze_log.find_ping_pong([("a", "1")] * 4))

    def test_error_run_fails(self):
        calls = [self.call("read_file", str(i), error=flag) for i, flag in enumerate([False, True, True, True])]
        levels = [level for level, name, _ in analyze_log.analyze_session(calls, None) if name == "erros"]
        self.assertEqual(levels, ["FAIL"])

    def test_load_sessions_counts_invalid_lines(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "log.jsonl"
            path.write_text('{"event": "start", "question": "q"}\nnot json\n'
                            '{"event": "end", "stop_reason": "answer", "steps": 1}\n', encoding="utf-8")
            sessions, invalid = analyze_log.load_sessions(path)
        self.assertEqual((len(sessions), invalid), (1, 1))
        self.assertEqual(sessions[0]["end"]["stop_reason"], "answer")


if __name__ == "__main__":
    unittest.main()