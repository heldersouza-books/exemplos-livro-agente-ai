# Agentes de IA na Prática
# Crie agentes autônomos em Python, do primeiro laço à produção
# Hélder Souza
# 2026
# © 2026 Hélder Souza. Todos os direitos reservados.
# Contato: helder.souza@mailfence.com

# GitHub: https://github.com/heldersouza-books/exemplos-livro-agente-ai/blob/main/capitulo-036/capitulo-036-exemplo-08.py
from google import genai
from google.genai import types
import os
import time

client = genai.Client(api_key=os.environ["GEMINI_API_KEY"])

def ask(prompt: str, max_retries: int = 3):
    for attempt in range(max_retries):
        try:
            response = client.models.generate_content(
                model=os.environ.get("GEMINI_MODEL", "gemini-2.5-flash"),
                contents=prompt,
                config=types.GenerateContentConfig(temperature=0.7, max_output_tokens=150)
            )
            return response.text
        except Exception as exc:
            if "429" in str(exc) or "503" in str(exc):
                wait = 2 ** attempt
                print(f"Limite atingido. Aguardando {wait}s...")
                time.sleep(wait)
            else:
                print(f"Erro: {exc}")
                raise
    raise RuntimeError("Falha após reintentos")