# Agentes de IA na Prática
# Crie agentes autônomos em Python, do primeiro laço à produção
# Hélder Souza
# 2026
# © 2026 Hélder Souza. Todos os direitos reservados.
# Contato: helder.souza@mailfence.com

# GitHub: https://github.com/heldersouza-books/exemplos-livro-agente-ai/blob/main/capitulo-018/capitulo-018-exemplo-17.py
"""Tests for scan_secrets.py (no model, no network):
    python -m unittest -v test_scan_secrets
"""
from __future__ import annotations

import contextlib
import io
import shutil
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import scan_secrets as ss


class ScanTextTests(unittest.TestCase):
    def kinds(self, text):
        return [finding.kind for finding in ss.scan_text(text, "x")]

    def test_detects_key_assignment(self):
        self.assertEqual(self.kinds("API_KEY=abcdefgh12345"), ["key_assignment"])

    def test_detects_json_style(self):
        self.assertEqual(self.kinds('{"token": "abcdefgh12345"}'), ["key_assignment"])

    def test_detects_private_key_block(self):
        self.assertEqual(
            self.kinds("-----BEGIN RSA PRIVATE KEY-----"), ["private_key_block"]
        )

    def test_detects_bearer(self):
        self.assertIn("bearer_token", self.kinds("Authorization: Bearer " + "a" * 25))

    def test_detects_github_token(self):
        self.assertEqual(self.kinds("ghp_" + "a" * 36), ["github_token"])

    def test_short_values_are_ignored(self):
        self.assertEqual(self.kinds("password=abc"), [])

    def test_placeholders_are_ignored(self):
        for line in (
            "API_KEY=[SUA_CHAVE]",
            "API_KEY=<your-key-here>",
            "API_KEY=${API_KEY_VALUE}",
            "API_KEY=xxxxxxxxxx",
            "api_key=os.environ.get('K')",
        ):
            with self.subTest(line=line):
                self.assertEqual(self.kinds(line), [])

    def test_ignore_marker_skips_line(self):
        self.assertEqual(self.kinds("API_KEY=abcdefgh12345  # scan:ignore"), [])

    def test_max_tokens_is_not_a_secret(self):
        self.assertEqual(self.kinds("max_tokens: 4000"), [])
        self.assertEqual(self.kinds("tokens=abcdefghij"), [])

    def test_reports_line_numbers(self):
        findings = ss.scan_text("ok\nAPI_KEY=abcdefgh12345\n", "f.txt")
        self.assertEqual([finding.line for finding in findings], [2])

    def test_finding_never_contains_the_value(self):
        secret = "SUPERSECRETVALUE99"
        finding = ss.scan_text(f"password={secret}", "f.txt")[0]
        self.assertNotIn(secret, str(finding))
        self.assertNotIn(secret, repr(finding))
        self.assertEqual(finding.length, len(secret))


class TempDirCase(unittest.TestCase):
    def setUp(self):
        self.base = Path(tempfile.mkdtemp()).resolve()
        self.addCleanup(shutil.rmtree, self.base, ignore_errors=True)


class ScanPathsTests(TempDirCase):
    SECRET_LINE = "API_KEY=abcdefgh12345\n"

    def test_scans_files_in_folders(self):
        (self.base / "sub").mkdir()
        (self.base / "sub" / "a.txt").write_text(self.SECRET_LINE, encoding="utf-8")
        findings, scanned, skipped = ss.scan_paths([self.base])
        self.assertEqual((len(findings), scanned, skipped), (1, 1, 0))

    def test_skips_venv_and_git_dirs(self):
        for folder in (".venv", ".git"):
            (self.base / folder).mkdir()
            (self.base / folder / "x.txt").write_text(self.SECRET_LINE, encoding="utf-8")
        (self.base / "ok.txt").write_text("nothing here\n", encoding="utf-8")
        findings, scanned, _ = ss.scan_paths([self.base])
        self.assertEqual((findings, scanned), ([], 1))

    def test_skips_binary_files(self):
        (self.base / "b.bin").write_bytes(b"\x00\x01" + self.SECRET_LINE.encode())
        findings, scanned, skipped = ss.scan_paths([self.base])
        self.assertEqual((findings, scanned, skipped), ([], 0, 1))

    def test_skips_huge_files(self):
        (self.base / "big.txt").write_text(self.SECRET_LINE * 5, encoding="utf-8")
        with mock.patch.object(ss, "MAX_FILE_BYTES", 10):
            findings, scanned, skipped = ss.scan_paths([self.base])
        self.assertEqual((findings, scanned, skipped), ([], 0, 1))

    def test_symlinks_are_not_followed(self):
        outside = self.base / "outside"
        outside.mkdir()
        (outside / "k.txt").write_text(self.SECRET_LINE, encoding="utf-8")
        target = self.base / "scan_me"
        target.mkdir()
        try:
            (target / "link").symlink_to(outside, target_is_directory=True)
        except (OSError, NotImplementedError):
            self.skipTest("symlinks not available on this system")
        findings, _, _ = ss.scan_paths([target])
        self.assertEqual(findings, [])

    def test_single_file_path(self):
        file = self.base / "one.txt"
        file.write_text(self.SECRET_LINE, encoding="utf-8")
        findings, scanned, _ = ss.scan_paths([file])
        self.assertEqual((len(findings), scanned), (1, 1))


class MainTests(TempDirCase):
    def run_main(self, argv):
        buffer = io.StringIO()
        with contextlib.redirect_stdout(buffer):
            code = ss.main(argv)
        return code, buffer.getvalue()

    def test_main_flags_without_showing_the_value(self):
        secret = "abcdefgh12345"
        (self.base / "a.txt").write_text(f"API_KEY={secret}\n", encoding="utf-8")
        code, out = self.run_main([str(self.base)])
        self.assertEqual(code, 1)
        self.assertIn("[FAIL]", out)
        self.assertNotIn(secret, out)

    def test_main_clean_returns_zero(self):
        (self.base / "a.txt").write_text("nothing to see\n", encoding="utf-8")
        code, out = self.run_main([str(self.base)])
        self.assertEqual(code, 0)
        self.assertIn("[ OK ]", out)

    def test_main_missing_path_fails(self):
        code, out = self.run_main([str(self.base / "nope")])
        self.assertEqual(code, 1)
        self.assertIn("[FAIL] Não encontrado", out)


if __name__ == "__main__":
    unittest.main()