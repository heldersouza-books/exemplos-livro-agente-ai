# Agentes de IA na Prática
# Crie agentes autônomos em Python, do primeiro laço à produção
# Hélder Souza
# 2026
# © 2026 Hélder Souza. Todos os direitos reservados.
# Contato: helder.souza@mailfence.com

# GitHub: https://github.com/heldersouza-books/exemplos-livro-agente-ai/blob/main/capitulo-021/capitulo-021-exemplo-08.py
"""Tools for Project A: organize files from a source folder into categories.

All paths are confined to AGENT_WORKSPACE. The only write tool is apply_plan,
which moves files in a single batch after a human approval.
"""
from __future__ import annotations

import json
import os
import shutil
from dataclasses import dataclass
from pathlib import Path

import common


@dataclass(frozen=True)
class Config:
    source: Path
    plan: dict
    targets_root: Path


def load_config(workspace: Path) -> Config:
    plan = json.loads((workspace / "plan.json").read_text(encoding="utf-8"))
    source = workspace / "inbox"
    source.mkdir(parents=True, exist_ok=True)
    targets_root = workspace / "arquivado"
    for name in plan["destinos"]:
        (targets_root / name).mkdir(parents=True, exist_ok=True)
    return Config(source=source, plan=plan, targets_root=targets_root)


def list_inbox(cfg: Config) -> list[dict]:
    items = []
    for path in sorted(cfg.source.iterdir()):
        if not path.is_file():
            continue
        stat = path.stat()
        suggested = cfg.plan["sugestoes_por_extensao"].get(path.suffix.lower(), "Revisar")
        items.append({"nome": path.name, "bytes": stat.st_size,
                      "sugestao": suggested})
    return items


def preview_plan(decisoes: list[dict], cfg: Config) -> str:
    lines = []
    for d in decisoes:
        name = os.path.basename(common.clean_text(d["nome"]))
        dest = d["destino"]
        lines.append(f"  mover  {name}  ->  arquivado/{dest}/")
    return "\n".join(lines) if lines else "(nada a mover)"


def apply_plan(decisoes: list[dict], cfg: Config) -> dict:
    moved, skipped = [], []
    for d in decisoes:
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