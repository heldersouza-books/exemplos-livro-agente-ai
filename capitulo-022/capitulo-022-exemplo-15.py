# Agentes de IA na Prática
# Crie agentes autônomos em Python, do primeiro laço à produção
# Hélder Souza
# 2026
# © 2026 Hélder Souza. Todos os direitos reservados.
# Contato: helder.souza@mailfence.com

# GitHub: https://github.com/heldersouza-books/exemplos-livro-agente-ai/blob/main/capitulo-022/capitulo-022-exemplo-15.py
"""Tests for stack_watch.py. No network, no real tools:
    python -m unittest -v test_stack_watch
"""
from __future__ import annotations

import json
import os
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import stack_watch as sw


def proc(stdout="", stderr="", code=0):
    return subprocess.CompletedProcess(args=[], returncode=code,
                                       stdout=stdout, stderr=stderr)


def snap(**over):
    base = {
        "os": "TestOS 1", "machine": "x86_64", "python": "3.11.9",
        "tools": {"git": {"present": True, "version": "2.43.0", "raw": ""}},
        "ollama_models": {"m:1b": "id1"},
        "packages": {"pkg-a": "1.2.3"},
    }
    base.update(over)
    return base


class ParseVersionTests(unittest.TestCase):
    def test_git_line(self):
        self.assertEqual(sw.parse_version("git version 2.43.0"), (2, 43, 0))

    def test_two_components(self):
        self.assertEqual(sw.parse_version("v20.11"), (20, 11, 0))

    def test_no_number(self):
        self.assertIsNone(sw.parse_version("sem número"))


class BumpKindTests(unittest.TestCase):
    def test_major(self):
        self.assertEqual(sw.bump_kind("1.2.3", "2.0.0"), "MAJOR")

    def test_minor(self):
        self.assertEqual(sw.bump_kind("1.2.3", "1.3.0"), "minor")

    def test_patch(self):
        self.assertEqual(sw.bump_kind("1.2.3", "1.2.4"), "patch")

    def test_zero_major_minor_is_major(self):
        self.assertEqual(sw.bump_kind("0.3.1", "0.4.0"), "MAJOR")

    def test_strict_minor(self):
        self.assertEqual(sw.bump_kind("3.11.9", "3.12.0", strict_minor=True), "MAJOR")

    def test_unknown(self):
        self.assertEqual(sw.bump_kind("abc", "1.0.0"), "unknown")


class CompareTests(unittest.TestCase):
    def test_identical(self):
        self.assertEqual(sw.compare(snap(), snap()), ([], 0))

    def test_patch_upgrade(self):
        lines, worst = sw.compare(snap(), snap(packages={"pkg-a": "1.2.4"}))
        self.assertEqual(worst, 1)
        self.assertTrue(any("upgrade" in ln for ln in lines))

    def test_major_upgrade(self):
        _, worst = sw.compare(snap(), snap(packages={"pkg-a": "2.0.0"}))
        self.assertEqual(worst, 2)

    def test_downgrade_is_flagged(self):
        lines, worst = sw.compare(snap(), snap(packages={"pkg-a": "1.2.2"}))
        self.assertEqual(worst, 1)
        self.assertTrue(any("downgrade" in ln for ln in lines))

    def test_added_and_removed_package(self):
        lines, worst = sw.compare(snap(), snap(packages={"pkg-b": "0.1.0"}))
        self.assertEqual(worst, 1)
        self.assertEqual(len(lines), 2)

    def test_model_id_change_is_major(self):
        _, worst = sw.compare(snap(), snap(ollama_models={"m:1b": "id2"}))
        self.assertEqual(worst, 2)

    def test_python_minor_is_major(self):
        _, worst = sw.compare(snap(), snap(python="3.12.1"))
        self.assertEqual(worst, 2)

    def test_tool_disappears(self):
        gone = {"git": {"present": False, "version": None, "raw": None}}
        lines, worst = sw.compare(snap(), snap(tools=gone))
        self.assertEqual(worst, 1)
        self.assertTrue(any("(ausente)" in ln for ln in lines))


class ToolInfoTests(unittest.TestCase):
    def test_absent(self):
        with mock.patch("stack_watch.run_cmd", return_value=None):
            self.assertFalse(sw.tool_info(["x", "--version"])["present"])

    def test_extracts_version(self):
        out = proc(stdout="Docker version 24.0.7, build abc123")
        with mock.patch("stack_watch.run_cmd", return_value=out):
            self.assertEqual(sw.tool_info(["docker", "--version"])["version"], "24.0.7")

    def test_version_after_warning_line(self):
        err = ("Warning: could not connect to a running Ollama instance\n"
               "Warning: client version is 0.5.1")
        with mock.patch("stack_watch.run_cmd", return_value=proc(stderr=err)):
            self.assertEqual(sw.tool_info(["ollama", "--version"])["version"], "0.5.1")


class OllamaModelsTests(unittest.TestCase):
    def test_parses_list(self):
        out = proc(stdout="NAME ID SIZE MODIFIED\nllama3.2:3b abc123def 2.0 GB 3 days ago\n")
        with mock.patch("stack_watch.run_cmd", return_value=out):
            self.assertEqual(sw.ollama_models(), {"llama3.2:3b": "abc123def"})

    def test_nonzero_exit_gives_empty(self):
        with mock.patch("stack_watch.run_cmd", return_value=proc(code=1)):
            self.assertEqual(sw.ollama_models(), {})


class SnapshotFilesTests(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.tmp, ignore_errors=True)

    def test_latest_two_needs_two(self):
        (self.tmp / "snap-20250101-000000Z.json").write_text("{}", encoding="utf-8")
        self.assertIsNone(sw.latest_two(self.tmp))

    def test_latest_two_returns_most_recent(self):
        for stamp in ("20250101-000000Z", "20250102-000000Z", "20250103-000000Z"):
            (self.tmp / f"snap-{stamp}.json").write_text("{}", encoding="utf-8")
        names = [p.name for p in sw.latest_two(self.tmp)]
        self.assertEqual(names, ["snap-20250102-000000Z.json",
                                 "snap-20250103-000000Z.json"])


class NoSecretsTests(unittest.TestCase):
    def test_env_values_are_never_recorded(self):
        with mock.patch.dict(os.environ, {"AGENT_TEST_SECRET": "zzz-unique-value"}):
            with mock.patch("stack_watch.run_cmd", return_value=None):
                data = sw.collect("t")
        self.assertNotIn("zzz-unique-value", json.dumps(data))


if __name__ == "__main__":
    unittest.main()