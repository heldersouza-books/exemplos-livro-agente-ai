# Agentes de IA na Prática
# Crie agentes autônomos em Python, do primeiro laço à produção
# Hélder Souza
# 2026
# © 2026 Hélder Souza. Todos os direitos reservados.
# Contato: helder.souza@mailfence.com

# GitHub: https://github.com/heldersouza-books/exemplos-livro-agente-ai/blob/main/capitulo-021/capitulo-021-exemplo-21.py
"""Build a small SQLite+embeddings index from Markdown and TXT files.

Chunking: 800 characters, 100-character overlap. Embeddings via Ollama's HTTP
API (model from EMBED_MODEL env; default 'nomic-embed-text').
Standard library + httpx (already in requirements for the OpenAI-compatible
client). The index is written to workspace/index.sqlite3.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import sqlite3
import sys
import urllib.request
from pathlib import Path

EMBED_URL = os.environ.get("EMBED_URL", "http://127.0.0.1:11434/api/embed")
EMBED_MODEL = os.environ.get("EMBED_MODEL", "nomic-embed-text")
CHUNK = 800
OVERLAP = 100


def read_docs(folder: Path) -> list[tuple[str, str]]:
    out = []
    for path in sorted(folder.rglob("*")):
        if path.suffix.lower() in (".md", ".txt") and path.is_file():
            try:
                out.append((str(path.relative_to(folder)),
                            path.read_text(encoding="utf-8", errors="replace")))
            except OSError:
                continue
    return out


def chunk(text: str) -> list[str]:
    parts = []
    start = 0
    while start < len(text):
        end = min(start + CHUNK, len(text))
        parts.append(text[start:end])
        if end == len(text):
            break
        start = end - OVERLAP
    return parts


def embed(text: str) -> list[float]:
    body = json.dumps({"model": EMBED_MODEL, "prompt": text}).encode("utf-8")
    req = urllib.request.Request(EMBED_URL, data=body,
                                 headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=60) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    vec = data.get("embedding")
    if not isinstance(vec, list):
        raise RuntimeError("resposta sem 'embedding'")
    return [float(x) for x in vec]


def hash_bytes(blob: bytes) -> str:
    return hashlib.sha256(blob).hexdigest()


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Indexa .md e .txt de uma pasta.")
    parser.add_argument("source", type=Path)
    parser.add_argument("--db", type=Path, default=Path("workspace/index.sqlite3"))
    args = parser.parse_args(argv)

    args.db.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(args.db)
    conn.execute("CREATE TABLE IF NOT EXISTS chunks "
                 "(id INTEGER PRIMARY KEY, arquivo TEXT, trecho INTEGER,"
                 " texto TEXT, hash TEXT UNIQUE, emb TEXT)")
    conn.commit()

    inserted = 0
    for rel, text in read_docs(args.source):
        for i, piece in enumerate(chunk(text)):
            h = hash_bytes(f"{rel}\x00{i}\x00{piece}".encode("utf-8"))
            cur = conn.execute("SELECT 1 FROM chunks WHERE hash=?", (h,))
            if cur.fetchone():
                continue
            vec = embed(piece)
            conn.execute("INSERT INTO chunks (arquivo, trecho, texto, hash, emb) "
                         "VALUES (?,?,?,?,?)",
                         (rel, i, piece, h, json.dumps(vec)))
            inserted += 1
    conn.commit()
    conn.close()
    print(f"inseridos: {inserted}")
    return 0


if __name__ == "__main__":
    sys.exit(main())