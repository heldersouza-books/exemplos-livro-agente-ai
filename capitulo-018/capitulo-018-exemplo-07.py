# Agentes de IA na Prática
# Crie agentes autônomos em Python, do primeiro laço à produção
# Hélder Souza
# 2026
# © 2026 Hélder Souza. Todos os direitos reservados.
# Contato: helder.souza@mailfence.com

# GitHub: https://github.com/heldersouza-books/exemplos-livro-agente-ai/blob/main/capitulo-018/capitulo-018-exemplo-07.py
        listing = "\n".join(names) if names else "(empty)"
        # File names are untrusted text too: clean them and fence them.
        listing = common.truncate(common.clean_text(listing), self.limits.max_tool_chars)
        ref = folder.relative_to(self.workspace).as_posix() + "/"
        return "ok", common.fence(ref, listing)