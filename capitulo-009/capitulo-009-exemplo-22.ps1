# Agentes de IA na Prática
# Crie agentes autônomos em Python, do primeiro laço à produção
# Hélder Souza
# 2026
# © 2026 Hélder Souza. Todos os direitos reservados.
# Contato: helder.souza@mailfence.com

# GitHub: https://github.com/heldersouza-books/exemplos-livro-agente-ai/blob/main/capitulo-009/capitulo-009-exemplo-22.ps1
$secure = Read-Host 'LLM_API_KEY' -AsSecureString
$env:LLM_API_KEY = [System.Net.NetworkCredential]::new('', $secure).Password