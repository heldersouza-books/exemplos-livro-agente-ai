# Agentes de IA na Prática
# Crie agentes autônomos em Python, do primeiro laço à produção
# Hélder Souza
# 2026
# © 2026 Hélder Souza. Todos os direitos reservados.
# Contato: helder.souza@mailfence.com

# GitHub: https://github.com/heldersouza-books/exemplos-livro-agente-ai/blob/main/capitulo-019/capitulo-019-exemplo-17.py
"""Estimate the cost of one or more agent runs (Chapter 18).

Reads the JSONL log(s), sums prompt and completion tokens, applies a price
table from prices.json and shows a USD and BRL estimate. Standard library only.
"""
from __future__ import annotations

import argparse
import json
import os
import sys
from dataclasses import dataclass
from pathlib import Path


@dataclass
class Totals:
    prompt: int = 0
    completion: int = 0
    llm_ms: int = 0
    llm_calls: int = 0
    tool_calls: int = 0
    runs: int = 0


def load_prices(path: Path) -> dict:
    data = json.loads(path.read_text(encoding="utf-8"))
    models = data.get("models", {})
    if not isinstance(models, dict):
        raise ValueError("prices.json: 'models' deve ser um objeto")
    return data


def model_from_log(records: list[dict]) -> str | None:
    """The log does not carry the model name today; take it from env or arg."""
    for record in records:
        if record.get("event") == "model":
            return record.get("args", {}).get("name")
    return None


def sum_log(records: list[dict], totals: Totals) -> None:
    for record in records:
        event = record.get("event")
        if event == "tool":
            totals.tool_calls += 1
        elif event == "llm":
            args = record.get("args") or {}
            pt = args.get("prompt_tokens")
            ct = args.get("completion_tokens")
            totals.prompt += int(pt or 0)
            totals.completion += int(ct or 0)
            totals.llm_ms += int(args.get("elapsed_ms") or 0)
            totals.llm_calls += 1


def read_records(path: Path) -> list[dict]:
    out = []
    for line in path.read_text(encoding="utf-8", errors="replace").splitlines():
        try:
            record = json.loads(line)
        except json.JSONDecodeError:
            continue
        if isinstance(record, dict):
            out.append(record)
    return out


def cost_usd(totals: Totals, price: dict) -> float | None:
    if price is None:
        return None
    pin = price.get("input_per_mtok")
    pout = price.get("output_per_mtok")
    if pin is None or pout is None:
        return None
    return totals.prompt / 1_000_000 * pin + totals.completion / 1_000_000 * pout


def main(argv: list[str] | None = None) -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description="Estima custo e tokens a partir do log.")
    parser.add_argument("logs", nargs="+", type=Path, help="arquivos .jsonl")
    parser.add_argument("--prices", type=Path, default=Path("prices.json"))
    parser.add_argument("--model", default=os.environ.get("LLM_MODEL"),
                        help="nome do modelo para buscar em prices.json")
    parser.add_argument("--usd-brl", type=float, default=None,
                        help="cotação para conversão (ex.: 5.40). Sem isto, só USD.")
    args = parser.parse_args(argv)

    if not args.prices.exists():
        print(f"[FAIL] não encontrei {args.prices}. Crie a partir do exemplo do capítulo.")
        return 1
    try:
        prices = load_prices(args.prices)
    except (ValueError, json.JSONDecodeError) as exc:
        print(f"[FAIL] {args.prices}: {exc}")
        return 1

    totals = Totals()
    for log in args.logs:
        if not log.exists():
            print(f"[FAIL] log não encontrado: {log}")
            return 1
        sum_log(read_records(log), totals)
        totals.runs += 1

    price = prices.get("models", {}).get(args.model) if args.model else None
    usd = cost_usd(totals, price) if price else None

    print(f"runs: {totals.runs}")
    print(f"tool_calls: {totals.tool_calls}")
    print(f"llm_calls: {totals.llm_calls}")
    print(f"tokens: prompt={totals.prompt} completion={totals.completion} "
          f"total={totals.prompt + totals.completion}")
    print(f"llm_time: {totals.llm_ms} ms")

    if args.model is None:
        print("[WARN] informe --model ou defina LLM_MODEL para calcular custo.")
        return 0
    if price is None:
        print(f"[WARN] modelo '{args.model}' não está em {args.prices}; custo não calculado.")
        return 0
    if price.get("local"):
        print(f"[INFO] '{args.model}' marcado como local em {args.prices}: "
              "custo de API = 0 (desconsidera luz, CPU e GPU).")
    if usd is None:
        print("[WARN] preços incompletos para este modelo; custo não calculado.")
        return 0
    print(f"custo (USD): {usd:.6f}")
    if args.usd_brl:
        print(f"custo (BRL, cotação {args.usd_brl:.2f}): {usd * args.usd_brl:.4f} "
              "[sem IOF nem spread]")
    return 0


if __name__ == "__main__":
    sys.exit(main())