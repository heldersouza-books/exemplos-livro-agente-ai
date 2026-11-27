# GitHub: https://github.com/heldersouza-books/exemplos-livro-agente-ai/blob/main/capitulo-008/capitulo-008-exemplo-20.ps1
$secure = Read-Host 'LLM_API_KEY' -AsSecureString
$env:LLM_API_KEY = [System.Net.NetworkCredential]::new('', $secure).Password