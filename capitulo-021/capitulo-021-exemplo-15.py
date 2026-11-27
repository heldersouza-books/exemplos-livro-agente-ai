# Agentes de IA na Prática
# Crie agentes autônomos em Python, do primeiro laço à produção
# Hélder Souza
# 2026
# © 2026 Hélder Souza. Todos os direitos reservados.
# Contato: helder.souza@mailfence.com

# GitHub: https://github.com/heldersouza-books/exemplos-livro-agente-ai/blob/main/capitulo-021/capitulo-021-exemplo-15.py
    from tools_logtriage import (list_log_files, read_log_tail,
                                 summarize_counts, write_summary)

    def tool_list_log_files() -> str:
        return common.fence("logs_in",
                            json.dumps(list_log_files(workspace), ensure_ascii=False))

    def tool_read_log_tail(name: str, n: int = 100) -> str:
        return read_log_tail(workspace, name, n)

    def tool_summarize_counts() -> str:
        return common.fence("counts",
                            json.dumps(summarize_counts(workspace), ensure_ascii=False))

    def tool_write_summary(texto: str) -> str:
        if not common.ask_human(f"[WRITE] gravar resumo de {len(texto)} chars?"):
            return "denied by human"
        return write_summary(workspace, texto)

    guard.register("list_log_files", tool_list_log_files, is_write=False)
    guard.register("read_log_tail", tool_read_log_tail, is_write=False)
    guard.register("summarize_counts", tool_summarize_counts, is_write=False)
    guard.register("write_summary", tool_write_summary, is_write=True)