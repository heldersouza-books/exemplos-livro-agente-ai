# Agentes de IA na Prática
# Crie agentes autônomos em Python, do primeiro laço à produção
# Hélder Souza
# 2026
# © 2026 Hélder Souza. Todos os direitos reservados.
# Contato: helder.souza@mailfence.com

# GitHub: https://github.com/heldersouza-books/exemplos-livro-agente-ai/blob/main/capitulo-035/capitulo-035-exemplo-12.py
from openai import OpenAI
import os
import json

client = OpenAI(api_key=os.environ["LLM_API_KEY"])

response = client.chat.completions.create(
    model=os.environ.get("LLM_MODEL", "gpt-4o-mini"),
    messages=[
        {"role": "system", "content": "Você tem ferramentas disponíveis."},
        {"role": "user", "content": "Liste as ferramentas disponíveis para o agent do Capítulo 13."}
    ],
    tools=[
        {
            "type": "function",
            "function": {
                "name": "tool_list_files",
                "description": "Lista arquivos do workspace",
                "parameters": {"type": "object", "properties": {"path": {"type": "string"}}}
            }
        }
    ],
    tool_choice="auto"
)

tool_call = response.choices[0].message.tool_calls[0]
print("Ferramenta chamada:", tool_call.function.name)
print("Argumentos:", json.loads(tool_call.function.arguments))