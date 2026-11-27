# Agentes de IA na Prática
# Crie agentes autônomos em Python, do primeiro laço à produção
# Hélder Souza
# 2026
# © 2026 Hélder Souza. Todos os direitos reservados.
# Contato: helder.souza@mailfence.com

# GitHub: https://github.com/heldersouza-books/exemplos-livro-agente-ai/blob/main/capitulo-035/capitulo-035-exemplo-13.py
from openai import OpenAI
import os

# Configuração para OpenAI
client_openai = OpenAI(
    api_key=os.environ["LLM_API_KEY"],
    base_url=os.environ.get("LLM_BASE_URL", "https://api.openai.com/v1")
)

# Para mudar para outro provedor (ex.: Google AI), basta alterar:
# - LLM_BASE_URL: aponta para o novo provedor (ex.: https://generativelanguage.googleapis.com/v1beta)
# - LLM_MODEL: define o modelo do novo provedor
# - LLM_API_KEY: usa a chave do novo provedor

# No agent do Capítulo 12, as três variáveis de ambiente são suficientes:
# LLM_API_KEY, LLM_BASE_URL, LLM_MODEL