# GitHub: https://github.com/heldersouza-books/exemplos-livro-agente-ai/blob/main/capitulo-022/capitulo-022-exemplo-09.py
    def tool_write_summary(texto: str) -> str:
        mode = guard._policy_for("write_summary")
        if not confirm_write(mode, f"[WRITE] gravar resumo de {len(texto)} chars?"):
            return "denied by human"
        return write_summary(workspace, texto)