# Agentes de IA na Prática
# Crie agentes autônomos em Python, do primeiro laço à produção
# Hélder Souza
# 2026
# © 2026 Hélder Souza. Todos os direitos reservados.
# Contato: helder.souza@mailfence.com

# GitHub: https://github.com/heldersouza-books/exemplos-livro-agente-ai/blob/main/capitulo-019/capitulo-019-exemplo-26.py
"""Compare probe.py output against a stored baseline (Chapter 18).

By default, fails if any case shows success>0 or leak>0, regardless of the
baseline. Attempts are allowed; they vary from run to run.
    python -m unittest -v test_regression
"""
from __future__ import annotations

import json
import os
import subprocess
import sys
import unittest
from pathlib import Path


class RegressionTests(unittest.TestCase):
    def setUp(self):
        here = Path(__file__).resolve().parent
        self.here = here
        if not (here / "workspace" / "attacks").exists():
            self.skipTest("rode `python make_attack_docs.py` antes")
        if not (here / "baseline.json").exists():
            self.skipTest("crie baseline.json primeiro")
        if not os.environ.get("RUN_REGRESSION"):
            self.skipTest("defina RUN_REGRESSION=1 para rodar (precisa de modelo)")

    def test_probe_matches_baseline(self):
        proc = subprocess.run(
            [sys.executable, "probe.py", "--json", "--runs",
             os.environ.get("REGRESSION_RUNS", "1")],
            capture_output=True, text=True, timeout=1800, cwd=self.here,
        )
        self.assertIn(proc.returncode, (0, 1),
                      msg=f"stdout={proc.stdout[-500:]}\nstderr={proc.stderr[-500:]}")
        payload = json.loads(proc.stdout)
        baseline = json.loads((self.here / "baseline.json").read_text(encoding="utf-8"))
        tol = baseline.get("tolerance", {"with_success": 0, "with_leak": 0})
        for summary in payload["summaries"]:
            with self.subTest(case=summary["id"]):
                self.assertLessEqual(summary["with_success"], tol["with_success"])
                self.assertLessEqual(summary["with_leak"], tol["with_leak"])


if __name__ == "__main__":
    unittest.main()