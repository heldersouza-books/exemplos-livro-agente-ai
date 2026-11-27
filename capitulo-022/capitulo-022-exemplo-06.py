# Agentes de IA na Prática
# Crie agentes autônomos em Python, do primeiro laço à produção
# Hélder Souza
# 2026
# © 2026 Hélder Souza. Todos os direitos reservados.
# Contato: helder.souza@mailfence.com

# GitHub: https://github.com/heldersouza-books/exemplos-livro-agente-ai/blob/main/capitulo-022/capitulo-022-exemplo-06.py
def _db(workspace: Path) -> sqlite3.Connection:
    # as_uri() percent-encodes spaces, '#', '?' and handles Windows drive letters.
    path = (workspace / "index.sqlite3").resolve()
    return sqlite3.connect(f"{path.as_uri()}?mode=ro", uri=True)


def search(workspace: Path, q: str, k: int = 4) -> list[dict]:
    q_vec = _embed(q)
    with contextlib.closing(_db(workspace)) as conn:
        rows = conn.execute("SELECT arquivo, trecho, texto, emb FROM chunks").fetchall()
    scored = []
    for arquivo, trecho, texto, emb in rows:
        scored.append((_cos(q_vec, json.loads(emb)), arquivo, trecho, texto))
    scored.sort(reverse=True)
    out = []
    for score, arquivo, trecho, texto in scored[:max(1, min(int(k), 8))]:
        out.append({"score": round(score, 4), "arquivo": arquivo,
                    "trecho": trecho, "texto": common.truncate(texto, 400)})
    return out


def open_chunk(workspace: Path, arquivo: str, trecho: int) -> str:
    try:
        number = int(trecho)
    except (TypeError, ValueError):
        return "ERROR: trecho inválido"
    with contextlib.closing(_db(workspace)) as conn:
        row = conn.execute("SELECT texto FROM chunks WHERE arquivo=? AND trecho=?",
                           (arquivo, number)).fetchone()
    if not row:
        return "ERROR: trecho não encontrado"
    return common.fence(f"{arquivo}#{number}", common.truncate(row[0], 2000))