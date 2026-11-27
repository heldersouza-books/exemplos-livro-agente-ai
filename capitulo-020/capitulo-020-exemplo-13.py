# Agentes de IA na Prática
# Crie agentes autônomos em Python, do primeiro laço à produção
# Hélder Souza
# 2026
# © 2026 Hélder Souza. Todos os direitos reservados.
# Contato: helder.souza@mailfence.com

# GitHub: https://github.com/heldersouza-books/exemplos-livro-agente-ai/blob/main/capitulo-020/capitulo-020-exemplo-13.py
    try:
        result = run_agent(...)  # o código que você já tinha
        guard.end("ok")
        return 0
    except LimitReached as exc:
        guard.end("limit", str(exc))
        return 2
    except Exception as exc:  # pragma: no cover
        guard.end("error", repr(exc))
        return 1