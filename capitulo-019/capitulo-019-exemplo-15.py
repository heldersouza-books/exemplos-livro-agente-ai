# Agentes de IA na Prática
# Crie agentes autônomos em Python, do primeiro laço à produção
# Hélder Souza
# 2026
# © 2026 Hélder Souza. Todos os direitos reservados.
# Contato: helder.souza@mailfence.com

# GitHub: https://github.com/heldersouza-books/exemplos-livro-agente-ai/blob/main/capitulo-019/capitulo-019-exemplo-15.py
"""Tests for trace.py. No model, no network:
    python -m unittest -v test_trace
"""
from __future__ import annotations

import contextlib
import io
import json
import shutil
import tempfile
import unittest
from pathlib import Path

import trace as tr


def line(**kwargs):
    kwargs.setdefault("ts", "2025-01-01T12:34:56.789000+00:00")
    return json.dumps(kwargs)


class FormatTests(unittest.TestCase):
    def test_parse_ts_gives_clock(self):
        self.assertEqual(
            tr.parse_ts("2025-01-01T12:34:56.789000+00:00"), "12:34:56.789"
        )

    def test_parse_ts_tolerates_garbage(self):
        self.assertTrue(tr.parse_ts("not a date"))  # does not raise

    def test_short_truncates(self):
        self.assertTrue(tr.short("a" * 200, width=10).endswith("…"))

    def test_format_llm(self):
        record = json.loads(line(event="llm", status="ok",
                                 args={"prompt_tokens": 10, "completion_tokens": 3,
                                       "elapsed_ms": 42}))
        out = tr.format_record(record)
        self.assertIn("LLM", out)
        self.assertIn("prompt_tokens=10", out)
        self.assertIn("elapsed_ms=42", out)

    def test_format_tool(self):
        record = json.loads(line(event="tool", tool="read_file", status="ok",
                                 args={"path": "about.txt"}))
        out = tr.format_record(record)
        self.assertIn("TOOL", out)
        self.assertIn("read_file", out)
        self.assertIn("about.txt", out)


class LoadAndSummaryTests(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.tmp, ignore_errors=True)

    def test_load_skips_bad_lines(self):
        path = self.tmp / "l.jsonl"
        path.write_text("not json\n" + line(event="tool", tool="x", status="ok") + "\n",
                        encoding="utf-8")
        self.assertEqual(len(tr.load(path)), 1)

    def test_summary_counts_statuses(self):
        records = [
            json.loads(line(event="tool", tool="r", status="ok")),
            json.loads(line(event="tool", tool="r", status="denied")),
            json.loads(line(event="tool", tool="r", status="invalid")),
            json.loads(line(event="end", status="ok",
                            args={"prompt_tokens": 5, "completion_tokens": 1, "llm_ms": 10})),
        ]
        s = tr.summarize(records)
        self.assertEqual((s["tool_calls"], s["denied"], s["invalid"]), (3, 1, 1))
        self.assertIsNotNone(s["end"])


class MainTests(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.tmp, ignore_errors=True)

    def run_main(self, argv):
        buffer = io.StringIO()
        with contextlib.redirect_stdout(buffer):
            code = tr.main(argv)
        return code, buffer.getvalue()

    def test_missing_file(self):
        code, out = self.run_main([str(self.tmp / "no.jsonl")])
        self.assertEqual(code, 1)
        self.assertIn("[FAIL]", out)

    def test_filter_only_tool(self):
        path = self.tmp / "l.jsonl"
        path.write_text(
            line(event="tool", tool="r", status="ok") + "\n"
            + line(event="llm", status="ok", args={"elapsed_ms": 1}) + "\n",
            encoding="utf-8",
        )
        code, out = self.run_main([str(path), "--only", "tool"])
        self.assertEqual(code, 0)
        self.assertIn("TOOL", out)
        self.assertNotIn("LLM", out)


if __name__ == "__main__":
    unittest.main()