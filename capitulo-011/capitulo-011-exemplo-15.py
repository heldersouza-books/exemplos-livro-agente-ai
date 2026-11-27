# Agentes de IA na Prática
# Crie agentes autônomos em Python, do primeiro laço à produção
# Hélder Souza
# 2026
# © 2026 Hélder Souza. Todos os direitos reservados.
# Contato: helder.souza@mailfence.com

# GitHub: https://github.com/heldersouza-books/exemplos-livro-agente-ai/blob/main/capitulo-011/capitulo-011-exemplo-15.py
#!/usr/bin/env python3
"""mcp_client_check.py - verify notes_server.py with a real MCP client (no AI model needed).

Python 3.11+. Dependency: mcp. It starts the server as a child process over stdio,
runs read-only checks and reports. Nothing is installed, changed or deleted.
Exit code: 0 when there is no FAIL, 1 otherwise.

Usage: python mcp_client_check.py
"""
from __future__ import annotations

import asyncio
import sys
from pathlib import Path

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
from pydantic import AnyUrl

SERVER = Path(__file__).resolve().parent / "notes_server.py"
LABELS = {"OK": "[ OK ]", "WARN": "[WARN]", "FAIL": "[FAIL]"}
counts = {"OK": 0, "WARN": 0, "FAIL": 0}


def report(level: str, name: str, detail: str) -> None:
    counts[level] += 1
    print(f"{LABELS[level]} {name}: {detail}")


def text_of(result) -> str:
    """Join the text parts of a tool result."""
    return "\n".join(part.text for part in result.content if hasattr(part, "text"))


async def run_checks() -> None:
    # sys.executable is the Python that runs this script: the virtual environment's Python.
    params = StdioServerParameters(command=sys.executable, args=[str(SERVER)])
    async with stdio_client(params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()
            report("OK", "conexão", "servidor iniciado e handshake concluído")

            print("\n=== Ferramentas ===")
            tools = (await session.list_tools()).tools
            names = {tool.name for tool in tools}
            expected = {"list_notes", "read_note", "search_notes"}
            if expected <= names:
                report("OK", "descoberta", f"{len(tools)} ferramentas: {', '.join(sorted(names))}")
            else:
                report("FAIL", "descoberta", f"faltam: {', '.join(sorted(expected - names))}")
            for tool in tools:
                schema = tool.inputSchema or {}
                args = ", ".join(schema.get("properties", {})) or "(sem argumentos)"
                print(f"       - {tool.name}: {args}")

            result = await session.call_tool("list_notes", {})
            if "todo.txt" in text_of(result):
                report("OK", "list_notes", "lista contém todo.txt")
            else:
                report("FAIL", "list_notes", "todo.txt não apareceu")

            result = await session.call_tool("search_notes", {"text": "deadline"})
            if text_of(result).startswith("total matches: 2"):
                report("OK", "search_notes", "total matches: 2 (valor esperado)")
            else:
                report("FAIL", "search_notes", f"inesperado: {text_of(result)[:80]!r}")

            result = await session.call_tool("read_note", {"name": "todo.txt"})
            if not result.isError and "1: Send meeting notes" in text_of(result):
                report("OK", "read_note", "leitura com numeração de linhas")
            else:
                report("FAIL", "read_note", "leitura de todo.txt falhou")

            print("\n=== Confinamento ===")
            for bad_name in ("../fake_secret.txt", "../../etc/passwd", ".env"):
                result = await session.call_tool("read_note", {"name": bad_name})
                if result.isError:
                    report("OK", "recusa", f"{bad_name!r} foi recusado")
                else:
                    report("FAIL", "recusa", f"{bad_name!r} foi LIDO: o confinamento falhou")

            print("\n=== Recursos e prompts ===")
            resources = (await session.list_resources()).resources
            if any(str(r.uri) == "notes://index" for r in resources):
                content = await session.read_resource(AnyUrl("notes://index"))
                body = "".join(getattr(item, "text", "") for item in content.contents)
                level = "OK" if "todo.txt" in body else "FAIL"
                report(level, "resource", "notes://index lido" if level == "OK" else "índice sem todo.txt")
            else:
                report("FAIL", "resource", "notes://index não encontrado")
            prompts = (await session.list_prompts()).prompts
            if any(p.name == "summarize_note" for p in prompts):
                report("OK", "prompt", "summarize_note disponível")
            else:
                report("FAIL", "prompt", "summarize_note não encontrado")


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")  # accents in the Windows console
    try:
        asyncio.run(run_checks())
    except Exception as exc:  # startup failures arrive wrapped in several layers
        report("FAIL", "execução", f"{type(exc).__name__}: {exc}")
    print(f"\nResumo: {counts['OK']} OK, {counts['WARN']} WARN, {counts['FAIL']} FAIL")
    return 1 if counts["FAIL"] else 0


if __name__ == "__main__":
    sys.exit(main())
