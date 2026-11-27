# Agentes de IA na Prática
# Crie agentes autônomos em Python, do primeiro laço à produção
# Hélder Souza
# 2026
# © 2026 Hélder Souza. Todos os direitos reservados.
# Contato: helder.souza@mailfence.com

# GitHub: https://github.com/heldersouza-books/exemplos-livro-agente-ai/blob/main/capitulo-008/capitulo-008-exemplo-14.py
"""test_config.py - unit tests for agentlab.config (standard library only).

Run from the project root:  python -m unittest -v
"""
import os
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from agentlab.config import ConfigError, load_settings, parse_env_file


class ConfigTests(unittest.TestCase):
    def write_env(self, text: str) -> Path:
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        path = Path(tmp.name) / ".env"
        path.write_text(text, encoding="utf-8")
        return path

    def test_parse_handles_comments_quotes_and_export(self):
        path = self.write_env('# comment\nA=1\nexport B="two"\n\nC=\'three\'\nBROKEN\n')
        self.assertEqual(parse_env_file(path), {"A": "1", "B": "two", "C": "three"})

    def test_missing_file_gives_defaults(self):
        with mock.patch.dict(os.environ, {}, clear=True):
            settings = load_settings(Path("does-not-exist.env"))
        self.assertEqual(settings.provider, "ollama")
        self.assertEqual(settings.max_steps, 10)

    def test_environment_overrides_file(self):
        path = self.write_env("LLM_MODEL=from-file\n")
        with mock.patch.dict(os.environ, {"LLM_MODEL": "from-env"}, clear=True):
            self.assertEqual(load_settings(path).model, "from-env")

    def test_secrets_never_appear_in_repr_or_describe(self):
        path = self.write_env(
            "LLM_PROVIDER=cloud\n"
            "LLM_API_KEY=super-secret-value\n"
            "LLM_BASE_URL=https://user:password@example.com/api?token=url-secret\n"
        )
        with mock.patch.dict(os.environ, {}, clear=True):
            settings = load_settings(path)
        for secret in ("super-secret-value", "password", "url-secret", "example.com"):
            self.assertNotIn(secret, repr(settings))
            self.assertNotIn(secret, settings.describe())
        self.assertIn("api_key=definida", settings.describe())

    def test_cloud_without_key_is_rejected(self):
        path = self.write_env("LLM_PROVIDER=cloud\n")
        with mock.patch.dict(os.environ, {}, clear=True):
            with self.assertRaises(ConfigError):
                load_settings(path)

    def test_invalid_max_steps_is_rejected(self):
        path = self.write_env("AGENT_MAX_STEPS=abc\n")
        with mock.patch.dict(os.environ, {}, clear=True):
            with self.assertRaises(ConfigError):
                load_settings(path)


if __name__ == "__main__":
    unittest.main()