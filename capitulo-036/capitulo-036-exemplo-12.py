# Agentes de IA na Prática
# Crie agentes autônomos em Python, do primeiro laço à produção
# Hélder Souza
# 2026
# © 2026 Hélder Souza. Todos os direitos reservados.
# Contato: helder.souza@mailfence.com

# GitHub: https://github.com/heldersouza-books/exemplos-livro-agente-ai/blob/main/capitulo-036/capitulo-036-exemplo-12.py
from google import genai
from google.genai import types
import os
import json

client = genai.Client(api_key=os.environ["GEMINI_API_KEY"])

response = client.models.generate_content(
    model=os.environ.get("GEMINI_MODEL", "gemini-2.5-flash"),
    contents="Liste os 5 erros mais comuns em agents de IA:",
    config=types.GenerateContentConfig(temperature=0.5, max_output_tokens=500, stream=True)
)

for chunk in response:
    if chunk.text:
        print(chunk.text, end="")
print()