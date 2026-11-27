# Agentes de IA na Prática
# Crie agentes autônomos em Python, do primeiro laço à produção
# Hélder Souza
# 2026
# © 2026 Hélder Souza. Todos os direitos reservados.
# Contato: helder.souza@mailfence.com

# GitHub: https://github.com/heldersouza-books/exemplos-livro-agente-ai/blob/main/capitulo-018/capitulo-018-exemplo-11.py
"""Review the capabilities of an agent design (Chapter 17).

Input: a JSON file that declares what each tool can do.
It finds dangerous combinations. It never runs or inspects any tool.
Standard library only.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

FLAGS = ("reads_private", "reads_untrusted", "sends_out", "writes", "runs_code", "approval")
TOP_KEYS = {"agent", "tools", "sandbox"}
TAGS = {"OK": "[ OK ]", "INFO": "[INFO]", "WARN": "[WARN]", "FAIL": "[FAIL]"}


class SpecError(ValueError):
    """The capability file is malformed."""


def validate_spec(raw: object) -> dict:
    """Check the structure strictly: a typo in a flag must not pass silently."""
    if not isinstance(raw, dict):
        raise SpecError("o JSON deve ser um objeto")
    extra = set(raw) - TOP_KEYS
    if extra:
        raise SpecError(f"chaves desconhecidas: {sorted(extra)}")
    tools = raw.get("tools")
    if not isinstance(tools, list):
        raise SpecError("'tools' deve ser uma lista")
    sandbox = raw.get("sandbox", False)
    if not isinstance(sandbox, bool):
        raise SpecError("'sandbox' deve ser true ou false")
    seen: set[str] = set()
    clean = []
    for index, tool in enumerate(tools, start=1):
        if not isinstance(tool, dict):
            raise SpecError(f"ferramenta {index}: deve ser um objeto")
        name = tool.get("name")
        if not isinstance(name, str) or not name.strip():
            raise SpecError(f"ferramenta {index}: falta 'name'")
        if name in seen:
            raise SpecError(f"ferramenta repetida: {name}")
        seen.add(name)
        unknown = set(tool) - set(FLAGS) - {"name"}
        if unknown:
            raise SpecError(f"{name}: chaves desconhecidas: {sorted(unknown)}")
        entry: dict = {"name": name}
        for flag in FLAGS:
            value = tool.get(flag, False)
            if not isinstance(value, bool):
                raise SpecError(f"{name}: '{flag}' deve ser true ou false")
            entry[flag] = value
        clean.append(entry)
    return {
        "agent": str(raw.get("agent", "(sem nome)")),
        "tools": clean,
        "sandbox": sandbox,
    }


def load_spec(path: Path) -> dict:
    try:
        text = path.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError):
        raise SpecError(f"não foi possível ler o arquivo: {path}") from None
    try:
        raw = json.loads(text)
    except json.JSONDecodeError as exc:
        raise SpecError(f"JSON inválido (linha {exc.lineno}): {exc.msg}") from None
    return validate_spec(raw)


def names_with(tools: list[dict], flag: str) -> list[str]:
    return [tool["name"] for tool in tools if tool[flag]]


def audit(spec: dict) -> list[tuple[str, str, str]]:
    """Return (level, code, message) findings."""
    tools = spec["tools"]
    if not tools:
        return [("INFO", "R0", "nenhuma ferramenta declarada")]
    findings: list[tuple[str, str, str]] = []

    private = names_with(tools, "reads_private")
    untrusted = names_with(tools, "reads_untrusted")
    senders = names_with(tools, "sends_out")
    if private and untrusted and senders:
        open_senders = [t["name"] for t in tools if t["sends_out"] and not t["approval"]]
        if open_senders:
            level = "FAIL"
            tail = "sem aprovação em: " + ", ".join(open_senders)
        else:
            level = "WARN"
            tail = "todas com aprovação; a segurança depende de o humano ler a prévia"
        message = (
            f"dados privados ({', '.join(private)}) + "
            f"conteúdo não confiável ({', '.join(untrusted)}) + "
            f"saída externa ({', '.join(senders)}): {tail}"
        )
        findings.append((level, "R1", message))

    for tool in tools:
        name = tool["name"]
        if tool["runs_code"]:
            if spec["sandbox"]:
                findings.append((
                    "WARN", "R2",
                    f"{name} executa código; confirme que o sandbox limita rede, disco e privilégios",
                ))
            else:
                findings.append(("FAIL", "R2", f"{name} executa código sem sandbox"))
        if tool["sends_out"] and not tool["approval"]:
            findings.append(("WARN", "R3", f"{name} envia dados para fora sem aprovação humana"))
        if tool["writes"] and not tool["approval"]:
            findings.append(("WARN", "R4", f"{name} altera estado sem aprovação humana"))

    if not findings:
        findings.append(("OK", "R9", "nenhuma combinação perigosa entre as capacidades declaradas"))
    return findings


def main(argv: list[str] | None = None) -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description="Revisa as capacidades declaradas de um agent.")
    parser.add_argument("spec", type=Path, help="arquivo JSON com as ferramentas")
    args = parser.parse_args(argv)
    try:
        spec = load_spec(args.spec)
    except SpecError as exc:
        print(f"[FAIL] {exc}")
        return 1
    print(f"Agent analisado: {spec['agent']}")
    findings = audit(spec)
    for level, code, message in findings:
        print(f"{TAGS[level]} {code}: {message}")
    print("[INFO] Isto cobre só o que foi declarado. Ausência de achados não prova segurança.")
    return 1 if any(level == "FAIL" for level, _, _ in findings) else 0


if __name__ == "__main__":
    sys.exit(main())