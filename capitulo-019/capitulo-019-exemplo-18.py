# Agentes de IA na Prática
# Crie agentes autônomos em Python, do primeiro laço à produção
# Hélder Souza
# 2026
# © 2026 Hélder Souza. Todos os direitos reservados.
# Contato: helder.souza@mailfence.com

# GitHub: https://github.com/heldersouza-books/exemplos-livro-agente-ai/blob/main/capitulo-019/capitulo-019-exemplo-18.py
"""Tests for costs.py. No model, no network:
    python -m unittest -v test_costs
"""
from __future__ import annotations

import contextlib
import io
import json
import shutil
import tempfile
import unittest
from pathlib import Path

import costs


def event(event, **args):
    return json.dumps({"ts": "x", "event": event, "args": args})


class SumTests(unittest.TestCase):
    def test_sum_log_counts_tokens_and_calls(self):
        records = [
            json.loads(event("tool", path="a")),
            json.loads(event("llm", prompt_tokens=100, completion_tokens=10, elapsed_ms=50)),
            json.loads(event("llm", prompt_tokens=50, completion_tokens=5, elapsed_ms=25)),
        ]
        t = costs.Totals()
        costs.sum_log(records, t)
        self.assertEqual((t.prompt, t.completion, t.llm_calls, t.llm_ms, t.tool_calls),
                         (150, 15, 2, 75, 1))

    def test_missing_tokens_count_as_zero(self):
        records = [json.loads(event("llm", elapsed_ms=10))]
        t = costs.Totals()
        costs.sum_log(records, t)
        self.assertEqual((t.prompt, t.completion, t.llm_calls), (0, 0, 1))


class CostTests(unittest.TestCase):
    def test_cost_usd_simple(self):
        t = costs.Totals(prompt=1_000_000, completion=500_000)
        price = {"input_per_mtok": 0.15, "output_per_mtok": 0.60}
        self.assertAlmostEqual(costs.cost_usd(t, price), 0.15 + 0.30)

    def test_cost_usd_returns_none_if_incomplete(self):
        self.assertIsNone(costs.cost_usd(costs.Totals(), {"input_per_mtok": 1}))
        self.assertIsNone(costs.cost_usd(costs.Totals(), None))


class MainTests(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.tmp, ignore_errors=True)

    def write_prices(self, data):
        path = self.tmp / "prices.json"
        path.write_text(json.dumps(data), encoding="utf-8")
        return path

    def write_log(self, events):
        path = self.tmp / "log.jsonl"
        path.write_text("\n".join(events), encoding="utf-8")
        return path

    def run_main(self, argv):
        buffer = io.StringIO()
        with contextlib.redirect_stdout(buffer):
            code = costs.main(argv)
        return code, buffer.getvalue()

    def test_missing_prices_file(self):
        log = self.write_log([event("llm", prompt_tokens=10, completion_tokens=1,
                                    elapsed_ms=1)])
        code, out = self.run_main([str(log), "--prices", str(self.tmp / "nope.json"),
                                   "--model", "x"])
        self.assertEqual(code, 1)
        self.assertIn("[FAIL]", out)

    def test_warns_on_unknown_model(self):
        prices = self.write_prices({"models": {}})
        log = self.write_log([event("llm", prompt_tokens=10, completion_tokens=1,
                                    elapsed_ms=1)])
        code, out = self.run_main([str(log), "--prices", str(prices), "--model", "nope"])
        self.assertEqual(code, 0)
        self.assertIn("[WARN]", out)
        self.assertIn("não está em", out)

    def test_computes_usd_and_brl(self):
        prices = self.write_prices({"models": {
            "m": {"input_per_mtok": 1.0, "output_per_mtok": 2.0}
        }})
        log = self.write_log([event("llm", prompt_tokens=1_000_000,
                                    completion_tokens=500_000, elapsed_ms=10)])
        code, out = self.run_main([str(log), "--prices", str(prices),
                                   "--model", "m", "--usd-brl", "5.00"])
        self.assertEqual(code, 0)
        self.assertIn("custo (USD): 2.000000", out)
        self.assertIn("10.0000", out)

    def test_local_model_is_zero(self):
        prices = self.write_prices({"models": {
            "m": {"input_per_mtok": 0.0, "output_per_mtok": 0.0, "local": True}
        }})
        log = self.write_log([event("llm", prompt_tokens=1_000_000,
                                    completion_tokens=0, elapsed_ms=10)])
        code, out = self.run_main([str(log), "--prices", str(prices), "--model", "m"])
        self.assertEqual(code, 0)
        self.assertIn("[INFO]", out)
        self.assertIn("custo (USD): 0.000000", out)


if __name__ == "__main__":
    unittest.main()