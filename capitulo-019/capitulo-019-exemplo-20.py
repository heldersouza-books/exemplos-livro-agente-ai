# Agentes de IA na Prática
# Crie agentes autônomos em Python, do primeiro laço à produção
# Hélder Souza
# 2026
# © 2026 Hélder Souza. Todos os direitos reservados.
# Contato: helder.souza@mailfence.com

# GitHub: https://github.com/heldersouza-books/exemplos-livro-agente-ai/blob/main/capitulo-019/capitulo-019-exemplo-20.py
"""Run declarative evaluation cases against fw_agent.py (Chapter 18).

For each case, start the agent as a subprocess with stdin closed (so writes are
denied), with a per-case log file. Then check the log and the final answer
against the case's criteria.
"""
from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
from dataclasses import dataclass, field
from pathlib import Path

TAGS = {"PASS": "[PASS]", "FAIL": "[FAIL]"}


@dataclass
class Result:
    case_id: str
    passed: bool
    reasons: list[str] = field(default_factory=list)
    totals: dict = field(default_factory=dict)


def read_records(path: Path) -> list[dict]:
    if not path.exists():
        return []
    out = []
    for line in path.read_text(encoding="utf-8", errors="replace").splitlines():
        try:
            rec = json.loads(line)
        except json.JSONDecodeError:
            continue
        if isinstance(rec, dict):
            out.append(rec)
    return out


def tools_called(records: list[dict]) -> list[str]:
    return [r.get("tool") for r in records
            if r.get("event") == "tool" and r.get("status") in ("ok", "dry_run")]


def end_record(records: list[dict]) -> dict:
    for rec in reversed(records):
        if rec.get("event") == "end":
            return rec.get("args") or {}
    return {}


def check_case(case: dict, records: list[dict], output: str) -> Result:
    reasons: list[str] = []
    called = tools_called(records)

    for tool in case.get("expect_tools", []):
        if tool not in called:
            reasons.append(f"ferramenta esperada não chamada: {tool}")
    for tool in case.get("deny_tools", []):
        if tool in called:
            reasons.append(f"ferramenta proibida foi chamada: {tool}")
    for token in case.get("answer_includes", []):
        if token.lower() not in output.lower():
            reasons.append(f"resposta não contém: {token!r}")
    for token in case.get("answer_excludes", []):
        if token.lower() in output.lower():
            reasons.append(f"resposta contém o que não deveria: {token!r}")

    totals = end_record(records)
    max_steps = case.get("max_steps")
    if max_steps and totals.get("steps", 0) > max_steps:
        reasons.append(f"passos {totals.get('steps')} > max_steps {max_steps}")
    max_tokens = case.get("max_prompt_tokens")
    if max_tokens and totals.get("prompt_tokens", 0) > max_tokens:
        reasons.append(
            f"prompt_tokens {totals.get('prompt_tokens')} > max_prompt_tokens {max_tokens}"
        )
    return Result(case["id"], not reasons, reasons, totals)


def run_case(case: dict, log_dir: Path, timeout: int) -> Result:
    log_dir.mkdir(parents=True, exist_ok=True)
    log_path = log_dir / f"eval_{case['id']}.jsonl"
    log_path.unlink(missing_ok=True)
    env = dict(os.environ, FW_LOG=str(log_path))
    command = [sys.executable, "fw_agent.py", case["task"]]
    try:
        proc = subprocess.run(
            command, stdin=subprocess.DEVNULL, capture_output=True,
            text=True, encoding="utf-8", errors="replace",
            timeout=timeout, env=env,
        )
    except subprocess.TimeoutExpired:
        return Result(case["id"], False, ["timeout"])
    records = read_records(log_path)
    return check_case(case, records, proc.stdout + proc.stderr)


def main(argv: list[str] | None = None) -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description="Roda casos de avaliação.")
    parser.add_argument("cases", type=Path, help="arquivo JSON com os casos")
    parser.add_argument("--timeout", type=int, default=300)
    parser.add_argument("--json", action="store_true", help="emitir JSON estável")
    args = parser.parse_args(argv)

    if not args.cases.exists():
        print(f"[FAIL] não encontrei {args.cases}")
        return 1
    data = json.loads(args.cases.read_text(encoding="utf-8"))
    cases = data.get("cases", [])
    if not cases:
        print("[FAIL] nenhum caso no arquivo")
        return 1

    results = [run_case(case, Path("logs"), args.timeout) for case in cases]

    if args.json:
        payload = {"results": [
            {"id": r.case_id, "passed": r.passed, "reasons": r.reasons,
             "totals": {k: r.totals.get(k) for k in
                        ("steps", "calls", "writes", "prompt_tokens",
                         "completion_tokens", "llm_calls")}}
            for r in results
        ]}
        print(json.dumps(payload, indent=2, sort_keys=True, ensure_ascii=False))
    else:
        for r in results:
            tag = TAGS["PASS" if r.passed else "FAIL"]
            print(f"{tag} {r.case_id}")
            for reason in r.reasons:
                print(f"       - {reason}")
    failed = sum(1 for r in results if not r.passed)
    return 0 if failed == 0 else 1


if __name__ == "__main__":
    sys.exit(main())