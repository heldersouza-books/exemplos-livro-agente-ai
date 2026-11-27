# Agentes de IA na Prática
# Crie agentes autônomos em Python, do primeiro laço à produção
# Hélder Souza
# 2026
# © 2026 Hélder Souza. Todos os direitos reservados.
# Contato: helder.souza@mailfence.com

# GitHub: https://github.com/heldersouza-books/exemplos-livro-agente-ai/blob/main/capitulo-021/capitulo-021-exemplo-22.py
"""Tools for Project C: read-only search over a pre-built index.

'search(q, k)' returns top-k chunks with file and offset. 'open_chunk(arquivo,
trecho)' returns the exact text of a chunk, fenced.
Cosine similarity in pure Python; the index is small enough.
"""
from __future__ import annotations

import json
import math
import sqlite3
from pathlib import Path

import common
import urllib.request
import os

EMBED_URL = os.environ.get("EMBED_URL", "http://127.0.0.1:11434/api/embed")
EMBED_MODEL = os.environ.get("EMBED_MODEL", "nomic-embed-text")


def _embed(text: str) -> list[float]:
    body = json.dumps({"model": EMBED_MODEL, "prompt": text}).encode("utf-8")
    req = urllib.request.Request(EMBED_URL, data=body,
                                 headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=60) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    return [float(x) for x in data["embedding"]]


def _cos(a: list[float], b: list[float]) -> float:
    s = sum(x * y for x, y in zip(a, b))
    na = math.sqrt(sum(x * x for x in a))
    nb = math.sqrt(sum(y * y for y in b))
    return s / (na * nb + 1e-9)


def _db(workspace: Path) -> sqlite3.Connection:
    path = workspace / "index.sqlite3"
    uri = f"file:{path}?mode=ro"
    return sqlite3.connect(uri, uri=True)


def search(workspace: Path, q: str, k: int = 4) -> list[dict]:
    q_vec = _embed(q)
    conn = _db(workspace)
    rows = conn.execute("SELECT arquivo, trecho, texto, emb FROM chunks").fetchall()
    scored = []
    for arquivo, trecho, texto, emb in rows:
        vec = json.loads(emb)
        scored.append((_cos(q_vec, vec), arquivo, trecho, texto))
    scored.sort(reverse=True)
    out = []
    for score, arquivo, trecho, texto in scored[:max(1, min(int(k), 8))]:
        out.append({"score": round(score, 4), "arquivo": arquivo,
                    "trecho": trecho, "texto": common.truncate(texto, 400)})
    return out


def open_chunk(workspace: Path, arquivo: str, trecho: int) -> str:
    conn = _db(workspace)
    row = conn.execute("SELECT texto FROM chunks WHERE arquivo=? AND trecho=?",
                       (arquivo, int(trecho))).fetchone()
    if not row:
        return "ERROR: trecho não encontrado"
    return common.fence(f"{arquivo}#{trecho}", common.truncate(row[0], 2000))