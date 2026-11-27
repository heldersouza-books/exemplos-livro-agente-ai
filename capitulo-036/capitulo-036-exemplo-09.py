# Agentes de IA na Prática
# Crie agentes autônomos em Python, do primeiro laço à produção
# Hélder Souza
# 2026
# © 2026 Hélder Souza. Todos os direitos reservados.
# Contato: helder.souza@mailfence.com

# GitHub: https://github.com/heldersouza-books/exemplos-livro-agente-ai/blob/main/capitulo-036/capitulo-036-exemplo-09.py
from google import genai
from google.genai import types
import os

client = genai.Client(api_key=os.environ["GEMINI_API_KEY"])

response = client.models.generate_content(
    model=os.environ.get("GEMINI_MODEL", "gemini-2.5-flash"),
    contents="O que é um agent de IA?"
)

# Obtém dados de uso do modelo
usage = response.usage_metadata
print(f"Entrada: {usage.prompt_token_count} tokens")
print(f"Saída: {usage.candidates_token_count} tokens")
print(f"Total: {usage.total_token_count} tokens")