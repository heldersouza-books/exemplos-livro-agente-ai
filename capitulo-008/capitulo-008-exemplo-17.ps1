# GitHub: https://github.com/heldersouza-books/exemplos-livro-agente-ai/blob/main/capitulo-008/capitulo-008-exemplo-17.ps1
Copy-Item .env.example .env
icacls .env /inheritance:r /grant:r "${env:USERNAME}:(R,W)"
notepad .env