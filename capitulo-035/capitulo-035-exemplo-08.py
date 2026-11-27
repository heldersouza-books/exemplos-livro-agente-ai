# Agentes de IA na Prática
# Crie agentes autônomos em Python, do primeiro laço à produção
# Hélder Souza
# 2026
# © 2026 Hélder Souza. Todos os direitos reservados.
# Contato: helder.souza@mailfence.com

# GitHub: https://github.com/heldersouza-books/exemplos-livro-agente-ai/blob/main/capitulo-035/capitulo-035-exemplo-08.py
from openai import OpenAI, RateLimitError, APIError
import time
import os

client = OpenAI(api_key=os.environ["LLM_API_KEY"])

def ask(prompt: str, max_retries: int = 3):
    for attempt in range(max_retries):
        try:
            response = client.chat.completions.create(
                model=os.environ.get("LLM_MODEL", "gpt-4o-mini"),
                messages=[
                    {"role": "system", "content": "Você é um assistente técnico."},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=500,
                temperature=0.7
            )
            return response.choices[0].message.content
        except RateLimitError:
            wait = 2 ** attempt
            print(f"Rate limit atingido. Aguardando {wait}s...")
            time.sleep(wait)
        except APIError as exc:
            print(f"Erro da API: {exc}")
            raise
    raise RuntimeError("Falha após reintentos")