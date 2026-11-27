# GitHub: https://github.com/heldersouza-books/exemplos-livro-agente-ai/blob/main/capitulo-016/capitulo-016-exemplo-02.ps1
New-Item -ItemType Directory cap15_planejamento | Out-Null
Copy-Item cap14_memoria_rag\*.py cap15_planejamento\
Copy-Item cap14_memoria_rag\.gitignore cap15_planejamento\
Set-Location cap15_planejamento
py -3 -m venv .venv
.\.venv\Scripts\Activate.ps1