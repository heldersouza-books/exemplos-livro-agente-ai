# Agentes de IA na Prática
# Crie agentes autônomos em Python, do primeiro laço à produção
# Hélder Souza
# 2026
# © 2026 Hélder Souza. Todos os direitos reservados.
# Contato: helder.souza@mailfence.com

# GitHub: https://github.com/heldersouza-books/exemplos-livro-agente-ai/blob/main/capitulo-018/capitulo-018-exemplo-06.py
        self.calls += 1
        handler, is_write = self._tools[name]
        # Reject unexpected or missing arguments before anything runs.
        try:
            inspect.signature(handler).bind(**args)
        except TypeError:
            self._log(name, args, "invalid", "bad arguments")
            return "ERROR: invalid arguments"
        if is_write and self.writes >= self.limits.max_writes: