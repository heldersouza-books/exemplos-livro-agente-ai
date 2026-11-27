# Agentes de IA na Prática
# Crie agentes autônomos em Python, do primeiro laço à produção
# Hélder Souza
# 2026
# © 2026 Hélder Souza. Todos os direitos reservados.
# Contato: helder.souza@mailfence.com

# GitHub: https://github.com/heldersouza-books/exemplos-livro-agente-ai/blob/main/capitulo-015/capitulo-015-exemplo-16.py
"""Tests for kb_tools.py (needs tools.py from Chapter 13). Run: python -m unittest -v test_kb_tools"""
from __future__ import annotations

import os
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import kb_tools
import rag
from tools import TOOLS


class KbToolTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve()
        self.docs = self.root / "docs"
        self.docs.mkdir()
        (self.docs / "a.md").write_text(
            "Refeição em viagem: limite de R$ 80,00 por dia.", encoding="utf-8")
        env = {
            "AGENT_WORKSPACE": str(self.root),
            "RAG_MODE": "bm25",
            "RAG_CACHE": str(self.root / "emb.json"),
        }
        patcher = mock.patch.dict(os.environ, env)
        patcher.start()
        self.addCleanup(patcher.stop)

    def test_tool_is_registered_and_read_only(self):
        self.assertFalse(TOOLS["search_knowledge"].writes)

    def test_schema_is_strict(self):
        params = TOOLS["search_knowledge"].parameters
        self.assertIs(params["additionalProperties"], False)
        self.assertEqual(params["required"], ["query"])

    def test_finds_a_relevant_passage(self):
        out = kb_tools.search_knowledge("limite refeição viagem")
        self.assertIn("docs/a.md#1", out)

    def test_no_results_for_nonsense(self):
        self.assertEqual(kb_tools.search_knowledge("xyzzy"), "no relevant results")

    def test_falls_back_to_keywords_when_embeddings_fail(self):
        def broken(texts):
            raise rag.EmbeddingError("down")

        with mock.patch.dict(os.environ, {"RAG_MODE": "hybrid"}), \
                mock.patch.object(rag, "embed_ollama", broken):
            out = kb_tools.search_knowledge("limite refeição")
        self.assertIn("keyword search was used", out)
        self.assertIn("docs/a.md#1", out)

    def test_top_k_limits_the_number_of_passages(self):
        for i in range(3):
            (self.docs / f"d{i}.md").write_text(f"limite numero {i}", encoding="utf-8")
        out = kb_tools.search_knowledge("limite", top_k=2)
        self.assertEqual(out.count("ref="), 2)


if __name__ == "__main__":
    unittest.main()