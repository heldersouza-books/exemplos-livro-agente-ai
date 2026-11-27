# Agentes de IA na Prática
# Crie agentes autônomos em Python, do primeiro laço à produção
# Hélder Souza
# 2026
# © 2026 Hélder Souza. Todos os direitos reservados.
# Contato: helder.souza@mailfence.com

# GitHub: https://github.com/heldersouza-books/exemplos-livro-agente-ai/blob/main/capitulo-002/capitulo-002-exemplo-08.py
"""toy_agent.py - laço de agente mínimo com modelo falso (sem API).

Roda em Windows, Linux e macOS. Python 3.11+.
"""
import platform
from datetime import datetime
from pathlib import Path

MAX_STEPS = 6  # hard limit: every agent needs one


# ---------- Tools: the only things this agent is allowed to do ----------
def tool_get_os() -> str:
    """Return the operating system name and release."""
    return f"{platform.system()} {platform.release()}"


def tool_list_files(path: str = ".") -> str:
    """List up to 20 entries of a directory (read-only)."""
    root = Path.cwd().resolve()
    p = (root / path).resolve()
    if not p.is_relative_to(root):
        return "ERRO: o caminho precisa estar dentro da pasta de trabalho"
    if not p.is_dir():
        return f"ERRO: '{path}' não é uma pasta"
    try:
        names = sorted(entry.name for entry in p.iterdir())[:20]
    except OSError as exc:
        return f"ERRO: não foi possível listar a pasta ({exc})"
    return ", ".join(names) if names else "(vazia)"


def tool_now() -> str:
    """Return the current local date and time."""
    return datetime.now().isoformat(timespec="seconds")


TOOLS = {
    "get_os": tool_get_os,
    "list_files": tool_list_files,
    "now": tool_now,
}


# ---------- Fake model: stands in for an LLM ----------
def fake_model(goal: str, history: list[dict]) -> dict:
    """Decide the next action from the goal and what happened so far.

    A real LLM would receive the goal and history as text and answer with a
    structured request. Here, simple rules play that role.
    """
    used = {step["tool"] for step in history}

    if "get_os" not in used:
        return {"action": "tool", "tool": "get_os", "args": {}}
    if "list_files" not in used:
        return {"action": "tool", "tool": "list_files", "args": {"path": "."}}
    if "now" not in used:
        return {"action": "tool", "tool": "now", "args": {}}

    results = {step["tool"]: step["result"] for step in history}
    answer = (
        f"Objetivo: {goal}\n"
        f"- Sistema: {results['get_os']}\n"
        f"- Arquivos nesta pasta: {results['list_files']}\n"
        f"- Verificado em: {results['now']}"
    )
    return {"action": "finish", "answer": answer}


# ---------- The agent loop ----------
def run_agent(goal: str) -> str:
    history: list[dict] = []

    for step_number in range(1, MAX_STEPS + 1):
        decision = fake_model(goal, history)

        if decision.get("action") == "finish":
            answer = decision.get("answer")
            if isinstance(answer, str):
                print(f"[etapa {step_number}] decisão do modelo: concluir")
                return answer
            return "ERRO: resposta final inválida."

        if decision.get("action") != "tool":
            return "ERRO: ação desconhecida."

        tool_name = decision.get("tool")
        tool_args = decision.get("args")
        if not isinstance(tool_name, str) or not isinstance(tool_args, dict):
            return "ERRO: chamada de ferramenta inválida."
        print(f"[etapa {step_number}] decisão do modelo: chamar ferramenta {tool_name}")

        tool = TOOLS.get(tool_name)
        if tool is None:  # validate: never trust the model blindly
            result = f"ERRO: ferramenta desconhecida '{tool_name}'"
        else:
            try:
                result = tool(**tool_args)
            except TypeError as exc:
                result = f"ERRO: argumentos inválidos ({exc})"

        print(f"[etapa {step_number}] resultado da ferramenta: {result}")
        history.append({"tool": tool_name, "args": tool_args, "result": result})

    return "INTERROMPIDO: limite de etapas atingido antes de concluir o objetivo."


if __name__ == "__main__":
    final = run_agent("Descreva este computador e esta pasta")
    print("\n=== RESPOSTA FINAL ===")
    print(final)