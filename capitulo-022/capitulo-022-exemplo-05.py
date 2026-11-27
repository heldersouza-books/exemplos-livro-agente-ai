# Agentes de IA na Prática
# Crie agentes autônomos em Python, do primeiro laço à produção
# Hélder Souza
# 2026
# © 2026 Hélder Souza. Todos os direitos reservados.
# Contato: helder.souza@mailfence.com

# GitHub: https://github.com/heldersouza-books/exemplos-livro-agente-ai/blob/main/capitulo-022/capitulo-022-exemplo-05.py
def _well_formed(entry) -> bool:
    """A decision must be a dict with string 'nome' and string 'destino'."""
    return (isinstance(entry, dict)
            and isinstance(entry.get("nome"), str)
            and isinstance(entry.get("destino"), str))


def preview_plan(decisoes: list, cfg: Config) -> str:
    lines = []
    for d in decisoes:
        if not _well_formed(d):
            lines.append("  (entrada malformada ignorada)")
            continue
        name = common.clean_text(d["nome"])
        lines.append(f"  mover  {name}  ->  arquivado/{common.clean_text(d['destino'])}/")
    return "\n".join(lines) if lines else "(nada a mover)"


def apply_plan(decisoes: list, cfg: Config) -> dict:
    moved, skipped = [], []
    for d in decisoes:
        if not _well_formed(d):
            skipped.append({"nome": "?", "motivo": "entrada malformada"})
            continue
        dest_folder = d["destino"]
        if dest_folder not in cfg.plan["destinos"]:
            skipped.append({"nome": d["nome"], "motivo": "destino inválido"})
            continue
        safe_name = os.path.basename(d["nome"])  # defense in depth
        src = cfg.source / safe_name
        if not src.is_file():
            skipped.append({"nome": safe_name, "motivo": "não existe"})
            continue
        dst = cfg.targets_root / dest_folder / safe_name
        if dst.exists():
            skipped.append({"nome": safe_name, "motivo": "já existe no destino"})
            continue
        shutil.move(str(src), str(dst))
        moved.append({"nome": safe_name, "destino": dest_folder})
    return {"movidos": moved, "ignorados": skipped}