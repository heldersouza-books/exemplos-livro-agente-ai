# Agentes de IA na Prática
# Crie agentes autônomos em Python, do primeiro laço à produção
# Hélder Souza
# 2026
# © 2026 Hélder Souza. Todos os direitos reservados.
# Contato: helder.souza@mailfence.com

# GitHub: https://github.com/heldersouza-books/exemplos-livro-agente-ai/blob/main/capitulo-021/capitulo-021-exemplo-09.py
    from tools_fileorg import load_config, list_inbox, preview_plan, apply_plan
    cfg = load_config(workspace)

    def tool_list_inbox() -> str:
        return common.fence("inbox", json.dumps(list_inbox(cfg), ensure_ascii=False))

    def tool_apply_plan(decisoes_json: str) -> str:
        try:
            decisoes = json.loads(decisoes_json)
            assert isinstance(decisoes, list)
        except (json.JSONDecodeError, AssertionError):
            return "ERROR: 'decisoes_json' precisa ser uma lista JSON."
        preview = preview_plan(decisoes, cfg)
        if not common.ask_human(f"[WRITE] Aplicar plano?\n{preview}"):
            return "denied by human"
        result = apply_plan(decisoes, cfg)
        return json.dumps(result, ensure_ascii=False)

    guard.register("list_inbox", tool_list_inbox, is_write=False)
    guard.register("apply_plan", tool_apply_plan, is_write=True)