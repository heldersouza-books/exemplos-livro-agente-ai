# Agentes de IA na Prática
# Crie agentes autônomos em Python, do primeiro laço à produção
# Hélder Souza
# 2026
# © 2026 Hélder Souza. Todos os direitos reservados.
# Contato: helder.souza@mailfence.com

# GitHub: https://github.com/heldersouza-books/exemplos-livro-agente-ai/blob/main/capitulo-020/capitulo-020-exemplo-09.py
    def _policy_for(self, tool_name: str) -> str:
        """Return 'allow', 'deny', 'dry_run' or 'ask' for a given tool."""
        table = (self.policy or {}).get("ferramentas") or (self.policy or {}).get("tools") or {}
        default = (self.policy or {}).get("padrao") or (self.policy or {}).get("default") or "ask"
        value = str(table.get(tool_name, default)).lower()
        if value not in ("allow", "deny", "dry_run", "ask"):
            return "deny"
        return value