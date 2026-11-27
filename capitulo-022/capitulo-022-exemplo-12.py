# Agentes de IA na Prática
# Crie agentes autônomos em Python, do primeiro laço à produção
# Hélder Souza
# 2026
# © 2026 Hélder Souza. Todos os direitos reservados.
# Contato: helder.souza@mailfence.com

# GitHub: https://github.com/heldersouza-books/exemplos-livro-agente-ai/blob/main/capitulo-022/capitulo-022-exemplo-12.py
"""Tests for tools_rag.py and ingest.chunk. No model, no network:
    python -m unittest -v test_tools_rag
"""
from __future__ import annotations

import contextlib
import json
import shutil
import sqlite3
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import ingest
import tools_rag as t


def build_index(workspace: Path, rows) -> None:
    """Create a tiny index with the same schema ingest.py uses."""
    workspace.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(workspace / "index.sqlite3")
    conn.execute("CREATE TABLE chunks (id INTEGER PRIMARY KEY, arquivo TEXT, "
                 "trecho INTEGER, texto TEXT, hash TEXT UNIQUE, emb TEXT)")
    for i, (arquivo, trecho, texto, emb) in enumerate(rows):
        conn.execute("INSERT INTO chunks (arquivo, trecho, texto, hash, emb) "
                     "VALUES (?,?,?,?,?)", (arquivo, trecho, texto, f"h{i}",
                                            json.dumps(emb)))
    conn.commit()
    conn.close()


ROWS = [
    ("a.md", 0, "conteúdo do trecho", [1.0, 0.0]),
    ("b.md", 0, "outro", [0.0, 1.0]),
    ("c.md", 1, "meio", [0.7, 0.7]),
]


class RagCase(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.tmp, ignore_errors=True)
        self.ws = self.tmp / "ws"
        build_index(self.ws, ROWS)


class CosineTests(unittest.TestCase):
    def test_identical(self):
        self.assertAlmostEqual(t._cos([1.0, 0.0], [1.0, 0.0]), 1.0, places=6)

    def test_orthogonal(self):
        self.assertAlmostEqual(t._cos([1.0, 0.0], [0.0, 1.0]), 0.0, places=6)

    def test_zero_vector_does_not_divide_by_zero(self):
        self.assertEqual(t._cos([0.0, 0.0], [1.0, 0.0]), 0.0)


class SearchTests(RagCase):
    def test_ranks_by_similarity(self):
        with mock.patch("tools_rag._embed", return_value=[1.0, 0.0]):
            out = t.search(self.ws, "q", k=3)
        self.assertEqual([r["arquivo"] for r in out], ["a.md", "c.md", "b.md"])

    def test_k_is_clamped(self):
        with mock.patch("tools_rag._embed", return_value=[1.0, 0.0]):
            self.assertEqual(len(t.search(self.ws, "q", k=0)), 1)
            self.assertEqual(len(t.search(self.ws, "q", k=2)), 2)

    def test_long_text_is_truncated(self):
        ws2 = self.tmp / "ws2"
        build_index(ws2, [("long.md", 0, "x" * 1000, [1.0, 0.0])])
        with mock.patch("tools_rag._embed", return_value=[1.0, 0.0]):
            out = t.search(ws2, "q")
        self.assertLess(len(out[0]["texto"]), 600)  # loose bound on purpose


class DbTests(RagCase):
    def test_connection_is_read_only(self):
        with contextlib.closing(t._db(self.ws)) as conn:
            with self.assertRaises(sqlite3.OperationalError):
                conn.execute("INSERT INTO chunks (arquivo, trecho, texto, hash, emb) "
                             "VALUES ('x', 0, 't', 'hx', '[]')")

    def test_missing_index_raises_instead_of_creating(self):
        empty = self.tmp / "vazio"
        empty.mkdir()
        with self.assertRaises(sqlite3.OperationalError):
            t._db(empty)
        self.assertFalse((empty / "index.sqlite3").exists())

    def test_path_with_space_and_hash(self):
        odd = self.tmp / "meu espaço #1"
        build_index(odd, ROWS)
        with contextlib.closing(t._db(odd)) as conn:
            count = conn.execute("SELECT COUNT(*) FROM chunks").fetchone()[0]
        self.assertEqual(count, 3)


class OpenChunkTests(RagCase):
    def test_returns_text(self):
        self.assertIn("conteúdo do trecho", t.open_chunk(self.ws, "a.md", 0))

    def test_missing_chunk(self):
        self.assertTrue(t.open_chunk(self.ws, "a.md", 9).startswith("ERROR"))

    def test_invalid_chunk_number(self):
        self.assertTrue(t.open_chunk(self.ws, "a.md", "abc").startswith("ERROR"))


class ChunkTests(unittest.TestCase):
    def test_short_text_is_one_chunk(self):
        self.assertEqual(ingest.chunk("abc"), ["abc"])

    def test_long_text_overlaps(self):
        text = "".join(chr(97 + (i % 26)) for i in range(2000))
        pieces = ingest.chunk(text)
        self.assertEqual(len(pieces), 3)
        self.assertEqual(pieces[0][-ingest.OVERLAP:], pieces[1][:ingest.OVERLAP])

    def test_empty_text(self):
        self.assertEqual(ingest.chunk(""), [])

    def test_exact_chunk_size(self):
        self.assertEqual(len(ingest.chunk("x" * ingest.CHUNK)), 1)


if __name__ == "__main__":
    unittest.main()