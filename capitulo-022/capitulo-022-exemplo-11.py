# Agentes de IA na Prática
# Crie agentes autônomos em Python, do primeiro laço à produção
# Hélder Souza
# 2026
# © 2026 Hélder Souza. Todos os direitos reservados.
# Contato: helder.souza@mailfence.com

# GitHub: https://github.com/heldersouza-books/exemplos-livro-agente-ai/blob/main/capitulo-022/capitulo-022-exemplo-11.py
"""Tests for tools_fileorg.py (Project A). No model, no network:
    python -m unittest -v test_tools_fileorg
"""
from __future__ import annotations

import json
import shutil
import tempfile
import unittest
from pathlib import Path

import tools_fileorg as t

PLAN = {
    "destinos": ["Documentos", "Imagens", "Arquivos", "Revisar"],
    "sugestoes_por_extensao": {".pdf": "Documentos", ".jpg": "Imagens"},
}


class FileOrgCase(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.tmp, ignore_errors=True)
        (self.tmp / "plan.json").write_text(json.dumps(PLAN), encoding="utf-8")
        self.cfg = t.load_config(self.tmp)

    def put(self, name: str, content: str = "x") -> Path:
        path = self.cfg.source / name
        path.write_text(content, encoding="utf-8")
        return path


class LoadConfigTests(FileOrgCase):
    def test_creates_inbox_and_targets(self):
        self.assertTrue(self.cfg.source.is_dir())
        for name in PLAN["destinos"]:
            self.assertTrue((self.tmp / "arquivado" / name).is_dir())


class ListInboxTests(FileOrgCase):
    def test_suggestion_by_extension(self):
        for name in ("a.pdf", "b.jpg", "c.xyz"):
            self.put(name)
        got = {i["nome"]: i["sugestao"] for i in t.list_inbox(self.cfg)}
        self.assertEqual(got, {"a.pdf": "Documentos", "b.jpg": "Imagens",
                               "c.xyz": "Revisar"})

    def test_extension_is_case_insensitive(self):
        self.put("FOTO.JPG")
        self.assertEqual(t.list_inbox(self.cfg)[0]["sugestao"], "Imagens")

    def test_ignores_subfolders(self):
        (self.cfg.source / "sub").mkdir()
        self.assertEqual(t.list_inbox(self.cfg), [])


class PreviewTests(FileOrgCase):
    def test_empty(self):
        self.assertEqual(t.preview_plan([], self.cfg), "(nada a mover)")

    def test_mentions_destination(self):
        out = t.preview_plan([{"nome": "a.pdf", "destino": "Documentos"}], self.cfg)
        self.assertIn("arquivado/Documentos/", out)

    def test_malformed_entry_does_not_raise(self):
        out = t.preview_plan([{"nome": "a.pdf"}, "texto"], self.cfg)
        self.assertIn("malformada", out)


class ApplyTests(FileOrgCase):
    def test_moves_file(self):
        self.put("a.pdf")
        result = t.apply_plan([{"nome": "a.pdf", "destino": "Documentos"}], self.cfg)
        self.assertEqual(len(result["movidos"]), 1)
        self.assertFalse((self.cfg.source / "a.pdf").exists())
        self.assertTrue((self.tmp / "arquivado" / "Documentos" / "a.pdf").exists())

    def test_invalid_destination_keeps_file(self):
        self.put("a.pdf")
        result = t.apply_plan([{"nome": "a.pdf", "destino": "Sistema"}], self.cfg)
        self.assertEqual(result["ignorados"][0]["motivo"], "destino inválido")
        self.assertTrue((self.cfg.source / "a.pdf").exists())

    def test_destination_traversal_is_rejected(self):
        self.put("a.pdf")
        result = t.apply_plan([{"nome": "a.pdf", "destino": "../fora"}], self.cfg)
        self.assertEqual(result["movidos"], [])
        self.assertTrue((self.cfg.source / "a.pdf").exists())

    def test_missing_file(self):
        result = t.apply_plan([{"nome": "nada.pdf", "destino": "Documentos"}], self.cfg)
        self.assertEqual(result["ignorados"][0]["motivo"], "não existe")

    def test_collision_keeps_both(self):
        self.put("a.pdf", "novo")
        existing = self.tmp / "arquivado" / "Documentos" / "a.pdf"
        existing.write_text("antigo", encoding="utf-8")
        result = t.apply_plan([{"nome": "a.pdf", "destino": "Documentos"}], self.cfg)
        self.assertEqual(result["ignorados"][0]["motivo"], "já existe no destino")
        self.assertEqual(existing.read_text(encoding="utf-8"), "antigo")
        self.assertTrue((self.cfg.source / "a.pdf").exists())

    def test_traversal_name_does_not_escape_inbox(self):
        outside = self.tmp / "segredo.txt"
        outside.write_text("nao-mexa", encoding="utf-8")
        result = t.apply_plan([{"nome": "../segredo.txt", "destino": "Documentos"}],
                              self.cfg)
        self.assertEqual(result["movidos"], [])
        self.assertTrue(outside.exists())

    def test_malformed_entries_are_skipped_not_raised(self):
        decisions = [{"nome": "a.pdf"}, "texto", {"destino": "Documentos"},
                     {"nome": 5, "destino": "Documentos"}]
        result = t.apply_plan(decisions, self.cfg)
        self.assertEqual(result["movidos"], [])
        self.assertEqual(len(result["ignorados"]), 4)


if __name__ == "__main__":
    unittest.main()