# Agentes de IA na Prática
# Crie agentes autônomos em Python, do primeiro laço à produção
# Hélder Souza
# 2026
# © 2026 Hélder Souza. Todos os direitos reservados.
# Contato: helder.souza@mailfence.com

# GitHub: https://github.com/heldersouza-books/exemplos-livro-agente-ai/blob/main/capitulo-016/capitulo-016-exemplo-02.ps1
New-Item -ItemType Directory cap15_planejamento | Out-Null
Copy-Item cap14_memoria_rag\*.py cap15_planejamento\
Copy-Item cap14_memoria_rag\.gitignore cap15_planejamento\
Set-Location cap15_planejamento
py -3 -m venv .venv
.\.venv\Scripts\Activate.ps1