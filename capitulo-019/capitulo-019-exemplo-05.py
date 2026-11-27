# Agentes de IA na Prática
# Crie agentes autônomos em Python, do primeiro laço à produção
# Hélder Souza
# 2026
# © 2026 Hélder Souza. Todos os direitos reservados.
# Contato: helder.souza@mailfence.com

# GitHub: https://github.com/heldersouza-books/exemplos-livro-agente-ai/blob/main/capitulo-019/capitulo-019-exemplo-05.py
@dataclass(frozen=True)
class Limits:
    max_steps: int = 8
    max_tool_calls: int = 8
    max_writes: int = 3
    max_tool_chars: int = 4000
    dry_run: bool = False
    max_prompt_tokens: int = 200_000  # 0 disables the check