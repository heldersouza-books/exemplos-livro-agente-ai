# Agentes de IA na Prática
# Crie agentes autônomos em Python, do primeiro laço à produção
# Hélder Souza
# 2026
# © 2026 Hélder Souza. Todos os direitos reservados.
# Contato: helder.souza@mailfence.com

# GitHub: https://github.com/heldersouza-books/exemplos-livro-agente-ai/blob/main/capitulo-035/capitulo-035-exemplo-10.py
from openai import OpenAI
import os

client = OpenAI(api_key=os.environ["LLM_API_KEY"])

response = client.chat.completions.create(
    model=os.environ.get("LLM_MODEL", "gpt-4o-mini"),
    messages=[
        {"role": "system", "content": "Você é um classificador de texto."},
        {"role": "user", "content": "Classifique o seguinte texto como técnico ou não-técnico: 'O agente chamou a ferramenta list_files para ler o diretório.'"}
    ],
    max_tokens=200,
    temperature=0.0
)

print(response.choices[0].message.content)