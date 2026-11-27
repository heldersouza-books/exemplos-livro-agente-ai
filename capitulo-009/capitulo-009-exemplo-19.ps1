# GitHub: https://github.com/heldersouza-books/exemplos-livro-agente-ai/blob/main/capitulo-009/capitulo-009-exemplo-19.ps1
Invoke-WebRequest -Uri "URL_OFICIAL_DO_INSTALADOR" -OutFile instalador.ps1
Get-Content instalador.ps1 | more