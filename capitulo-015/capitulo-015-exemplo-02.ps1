# GitHub: https://github.com/heldersouza-books/exemplos-livro-agente-ai/blob/main/capitulo-015/capitulo-015-exemplo-02.ps1
New-Item -ItemType Directory cap14_memoria_rag | Out-Null
Copy-Item cap13_tool_calling\tools.py, cap13_tool_calling\agent.py, cap13_tool_calling\make_workspace.py, cap13_tool_calling\test_tool_calling.py, cap13_tool_calling\.gitignore cap14_memoria_rag\
Set-Location cap14_memoria_rag
py -3 -m venv .venv
.\.venv\Scripts\Activate.ps1