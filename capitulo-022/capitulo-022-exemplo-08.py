# Agentes de IA na Prática
# Crie agentes autônomos em Python, do primeiro laço à produção
# Hélder Souza
# 2026
# © 2026 Hélder Souza. Todos os direitos reservados.
# Contato: helder.souza@mailfence.com

# GitHub: https://github.com/heldersouza-books/exemplos-livro-agente-ai/blob/main/capitulo-022/capitulo-022-exemplo-08.py
    from approval import confirm_write

    def tool_apply_plan(decisoes_json: str) -> str:
        try:
            decisoes = json.loads(decisoes_json)
            assert isinstance(decisoes, list)
        except (json.JSONDecodeError, AssertionError):
            return "ERROR: 'decisoes_json' precisa ser uma lista JSON."
        preview = preview_plan(decisoes, cfg)
        mode = guard._policy_for("apply_plan")
        if not confirm_write(mode, f"[WRITE] Aplicar plano?\n{preview}"):
            return "denied by human"
        return json.dumps(apply_plan(decisoes, cfg), ensure_ascii=False)