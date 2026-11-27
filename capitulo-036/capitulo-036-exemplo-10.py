# Agentes de IA na Prática
# Crie agentes autônomos em Python, do primeiro laço à produção
# Hélder Souza
# 2026
# © 2026 Hélder Souza. Todos os direitos reservados.
# Contato: helder.souza@mailfence.com

# GitHub: https://github.com/heldersouza-books/exemplos-livro-agente-ai/blob/main/capitulo-036/capitulo-036-exemplo-10.py
from google import genai
from google.genai import types
import os
import json

client = genai.Client(api_key=os.environ["GEMINI_API_KEY"])

response = client.models.generate_content(
    model=os.environ.get("GEMINI_MODEL", "gemini-2.5-flash"),
    contents="Classifique este texto como técnico ou não-técnico e retorne APENAS um JSON com o campo 'categoria' e 'razão': 'O agente chamou a ferramenta list_files para ler o diretório.'",
    config=types.GenerateContentConfig(
        temperature=0.0,
        max_output_tokens=200,
        response_mime_type="application/json"
    )
)

result = json.loads(response.text)
print("Categoria:", result.get("categoria"))
print("Razão:", result.get("razão"))