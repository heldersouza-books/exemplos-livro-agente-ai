# Agentes de IA na Prática
# Crie agentes autônomos em Python, do primeiro laço à produção
# Hélder Souza
# 2026
# © 2026 Hélder Souza. Todos os direitos reservados.
# Contato: helder.souza@mailfence.com

# GitHub: https://github.com/heldersouza-books/exemplos-livro-agente-ai/blob/main/capitulo-013/capitulo-013-exemplo-22.ps1
$env:LLM_BASE_URL = "[URL_BASE_DO_PROVEDOR]"
$env:LLM_MODEL = "<nome-do-modelo-que-voce-escolheu>"
$secure = Read-Host "Chave de API" -AsSecureString
$env:LLM_API_KEY = [System.Net.NetworkCredential]::new("", $secure).Password