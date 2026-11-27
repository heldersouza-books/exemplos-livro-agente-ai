# Agentes de IA na Prática
# Crie agentes autônomos em Python, do primeiro laço à produção
# Hélder Souza
# 2026
# © 2026 Hélder Souza. Todos os direitos reservados.
# Contato: helder.souza@mailfence.com

# GitHub: https://github.com/heldersouza-books/exemplos-livro-agente-ai/blob/main/capitulo-035/capitulo-035-exemplo-09.py
response = client.chat.completions.create(
    model=os.environ.get("LLM_MODEL", "gpt-4o-mini"),
    messages=[
        {"role": "system", "content": "Você é um assistente técnico."},
        {"role": "user", "content": "O que é um agent de IA?"}
    ],
    max_tokens=500,
    temperature=0.7
)

usage = response.usage
print(f"Entrada: {usage.prompt_tokens} tokens")
print(f"Saída: {usage.completion_tokens} tokens")
print(f"Total: {usage.total_tokens} tokens")