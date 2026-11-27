# Agentes de IA na Prática
# Crie agentes autônomos em Python, do primeiro laço à produção
# Hélder Souza
# 2026
# © 2026 Hélder Souza. Todos os direitos reservados.
# Contato: helder.souza@mailfence.com

# GitHub: https://github.com/heldersouza-books/exemplos-livro-agente-ai/blob/main/capitulo-018/capitulo-018-exemplo-14.py
"""Tests for capability_audit.py (no model, no network):
    python -m unittest -v test_capability_audit
"""
from __future__ import annotations

import contextlib
import io
import json
import shutil
import tempfile
import unittest
from pathlib import Path

import capability_audit as ca

HERE = Path(__file__).resolve().parent


def tool(name, **flags):
    return {"name": name, **flags}


def spec_of(*tools, sandbox=False):
    return ca.validate_spec({"agent": "t", "tools": list(tools), "sandbox": sandbox})


def pairs(spec):
    return [(level, code) for level, code, _ in ca.audit(spec)]


class RuleTests(unittest.TestCase):
    def test_read_only_agent_is_ok(self):
        spec = spec_of(tool("read_file", reads_private=True, reads_untrusted=True))
        self.assertEqual(pairs(spec), [("OK", "R9")])

    def test_empty_tools_is_info(self):
        self.assertEqual(pairs(spec_of()), [("INFO", "R0")])

    def test_triad_without_approval_fails(self):
        spec = spec_of(
            tool("read_file", reads_private=True),
            tool("fetch_url", reads_untrusted=True, sends_out=True),
        )
        self.assertIn(("FAIL", "R1"), pairs(spec))

    def test_triad_with_approval_only_warns(self):
        spec = spec_of(
            tool("read_file", reads_private=True),
            tool("fetch_url", reads_untrusted=True, sends_out=True, approval=True),
        )
        self.assertEqual(pairs(spec), [("WARN", "R1")])

    def test_two_legs_are_not_the_triad(self):
        spec = spec_of(
            tool("read_file", reads_private=True),
            tool("send", sends_out=True),
        )
        codes = [code for _, code in pairs(spec)]
        self.assertNotIn("R1", codes)

    def test_one_tool_can_be_the_whole_triad(self):
        spec = spec_of(
            tool("browser", reads_private=True, reads_untrusted=True, sends_out=True)
        )
        self.assertIn(("FAIL", "R1"), pairs(spec))

    def test_code_without_sandbox_fails(self):
        self.assertIn(("FAIL", "R2"), pairs(spec_of(tool("shell", runs_code=True))))

    def test_code_with_sandbox_warns(self):
        result = pairs(spec_of(tool("shell", runs_code=True), sandbox=True))
        self.assertIn(("WARN", "R2"), result)
        self.assertNotIn(("FAIL", "R2"), result)

    def test_unapproved_write_warns(self):
        self.assertIn(("WARN", "R4"), pairs(spec_of(tool("w", writes=True))))

    def test_approved_write_is_ok(self):
        spec = spec_of(tool("w", writes=True, approval=True))
        self.assertEqual(pairs(spec), [("OK", "R9")])

    def test_unapproved_send_warns(self):
        self.assertIn(("WARN", "R3"), pairs(spec_of(tool("send", sends_out=True))))


class ValidationTests(unittest.TestCase):
    def test_rejects_non_object(self):
        with self.assertRaises(ca.SpecError):
            ca.validate_spec([])

    def test_rejects_unknown_top_level_key(self):
        with self.assertRaises(ca.SpecError):
            ca.validate_spec({"tools": [], "sandboxx": True})

    def test_rejects_unknown_tool_key(self):
        with self.assertRaises(ca.SpecError):
            ca.validate_spec({"tools": [{"name": "x", "reads_privat": True}]})

    def test_rejects_non_bool_flag(self):
        with self.assertRaises(ca.SpecError):
            ca.validate_spec({"tools": [{"name": "x", "writes": "yes"}]})

    def test_rejects_duplicate_names(self):
        with self.assertRaises(ca.SpecError):
            ca.validate_spec({"tools": [{"name": "x"}, {"name": "x"}]})

    def test_rejects_missing_name(self):
        with self.assertRaises(ca.SpecError):
            ca.validate_spec({"tools": [{"writes": True}]})

    def test_rejects_tools_not_a_list(self):
        with self.assertRaises(ca.SpecError):
            ca.validate_spec({"tools": {"name": "x"}})

    def test_flags_default_to_false(self):
        entry = spec_of(tool("x"))["tools"][0]
        self.assertFalse(entry["writes"])
        self.assertFalse(entry["approval"])

    def test_rejects_non_bool_sandbox(self):
        with self.assertRaises(ca.SpecError):
            ca.validate_spec({"tools": [], "sandbox": "no"})


class FileTests(unittest.TestCase):
    def test_load_missing_file(self):
        with self.assertRaises(ca.SpecError):
            ca.load_spec(HERE / "does_not_exist.json")

    def test_load_invalid_json(self):
        tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, tmp, ignore_errors=True)
        bad = tmp / "bad.json"
        bad.write_text("{not json", encoding="utf-8")
        with self.assertRaises(ca.SpecError):
            ca.load_spec(bad)

    def test_cap16_file_has_no_fail(self):
        spec = ca.load_spec(HERE / "capabilities_cap16.json")
        self.assertNotIn("FAIL", [level for level, _ in pairs(spec)])

    def test_bad_file_has_fail(self):
        spec = ca.load_spec(HERE / "capabilities_bad.json")
        self.assertIn(("FAIL", "R1"), pairs(spec))


class MainTests(unittest.TestCase):
    def run_main(self, path):
        buffer = io.StringIO()
        with contextlib.redirect_stdout(buffer):
            code = ca.main([str(path)])
        return code, buffer.getvalue()

    def test_main_ok_returns_zero(self):
        code, out = self.run_main(HERE / "capabilities_cap16.json")
        self.assertEqual(code, 0)
        self.assertIn("[ OK ]", out)

    def test_main_fail_returns_one(self):
        code, out = self.run_main(HERE / "capabilities_bad.json")
        self.assertEqual(code, 1)
        self.assertIn("[FAIL] R1", out)

    def test_main_missing_file_returns_one(self):
        code, out = self.run_main(HERE / "does_not_exist.json")
        self.assertEqual(code, 1)
        self.assertIn("[FAIL]", out)


if __name__ == "__main__":
    unittest.main()