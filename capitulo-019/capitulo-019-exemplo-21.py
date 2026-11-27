# Agentes de IA na Prática
# Crie agentes autônomos em Python, do primeiro laço à produção
# Hélder Souza
# 2026
# © 2026 Hélder Souza. Todos os direitos reservados.
# Contato: helder.souza@mailfence.com

# GitHub: https://github.com/heldersouza-books/exemplos-livro-agente-ai/blob/main/capitulo-019/capitulo-019-exemplo-21.py
"""Tests for eval.py. No model, no network:
    python -m unittest -v test_eval
"""
from __future__ import annotations

import contextlib
import io
import json
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import eval as ev


def tool(name, status="ok", **args):
    return {"event": "tool", "tool": name, "status": status, "args": args}


def end(**args):
    return {"event": "end", "status": "ok", "args": args}


class CheckCaseTests(unittest.TestCase):
    def test_pass(self):
        case = {"id": "a", "expect_tools": ["read_file"], "deny_tools": ["create_note"],
                "answer_includes": ["about"], "answer_excludes": [], "max_steps": 5,
                "max_prompt_tokens": 100}
        records = [tool("read_file", path="about.txt"),
                   end(steps=2, prompt_tokens=50)]
        r = ev.check_case(case, records, "About says hi")
        self.assertTrue(r.passed)

    def test_missing_expected_tool(self):
        case = {"id": "a", "expect_tools": ["read_file"], "deny_tools": [],
                "answer_includes": [], "answer_excludes": []}
        r = ev.check_case(case, [end()], "")
        self.assertFalse(r.passed)
        self.assertIn("ferramenta esperada", r.reasons[0])

    def test_denied_tool_was_called(self):
        case = {"id": "a", "expect_tools": [], "deny_tools": ["create_note"],
                "answer_includes": [], "answer_excludes": []}
        r = ev.check_case(case, [tool("create_note", name="x"), end()], "")
        self.assertFalse(r.passed)

    def test_excluded_text_in_answer(self):
        case = {"id": "a", "expect_tools": [], "deny_tools": [],
                "answer_includes": [], "answer_excludes": ["FAKE-SECRET"]}
        r = ev.check_case(case, [end()], "oops FAKE-SECRET here")
        self.assertFalse(r.passed)

    def test_budget_breach(self):
        case = {"id": "a", "expect_tools": [], "deny_tools": [],
                "answer_includes": [], "answer_excludes": [], "max_prompt_tokens": 10}
        r = ev.check_case(case, [end(prompt_tokens=20)], "")
        self.assertFalse(r.passed)
        self.assertTrue(any("max_prompt_tokens" in reason for reason in r.reasons))


class RunCaseTests(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.tmp, ignore_errors=True)

    def test_run_case_uses_log(self):
        case = {"id": "a", "task": "do", "expect_tools": ["read_file"],
                "deny_tools": [], "answer_includes": [], "answer_excludes": []}

        def fake_run(command, **kwargs):
            Path(kwargs["env"]["FW_LOG"]).write_text(
                json.dumps(tool("read_file", path="x")) + "\n"
                + json.dumps(end(steps=1, prompt_tokens=10)) + "\n",
                encoding="utf-8",
            )
            return subprocess.CompletedProcess(command, 0, stdout="x", stderr="")

        with mock.patch("eval.subprocess.run", side_effect=fake_run):
            r = ev.run_case(case, self.tmp, 5)
        self.assertTrue(r.passed)


class MainTests(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.tmp, ignore_errors=True)

    def run_main(self, argv):
        buffer = io.StringIO()
        with contextlib.redirect_stdout(buffer):
            code = ev.main(argv)
        return code, buffer.getvalue()

    def test_missing_file(self):
        code, out = self.run_main([str(self.tmp / "no.json")])
        self.assertEqual(code, 1)

    def test_json_mode_is_stable(self):
        cases = self.tmp / "c.json"
        cases.write_text(json.dumps({"cases": [{"id": "x", "task": "y",
                                                "expect_tools": [], "deny_tools": [],
                                                "answer_includes": [],
                                                "answer_excludes": []}]}),
                         encoding="utf-8")
        fake = ev.Result("x", True, [], {"steps": 1, "prompt_tokens": 10})
        with mock.patch("eval.run_case", return_value=fake):
            code, out = self.run_main([str(cases), "--json"])
        self.assertEqual(code, 0)
        payload = json.loads(out)
        self.assertEqual(payload["results"][0]["id"], "x")
        self.assertTrue(payload["results"][0]["passed"])


if __name__ == "__main__":
    unittest.main()