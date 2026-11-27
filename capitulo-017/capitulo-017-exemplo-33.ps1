# Agentes de IA na Prática
# Crie agentes autônomos em Python, do primeiro laço à produção
# Hélder Souza
# 2026
# © 2026 Hélder Souza. Todos os direitos reservados.
# Contato: helder.souza@mailfence.com

# GitHub: https://github.com/heldersouza-books/exemplos-livro-agente-ai/blob/main/capitulo-017/capitulo-017-exemplo-33.ps1
$env:LLM_BASE_URL = "[URL_BASE_DO_PROVEDOR]"
$env:LLM_API_KEY = "[SUA_CHAVE]"
$env:LLM_MODEL = "<nome-do-modelo-que-voce-escolheu>"
python fw_agent.py "Liste os arquivos do workspace."