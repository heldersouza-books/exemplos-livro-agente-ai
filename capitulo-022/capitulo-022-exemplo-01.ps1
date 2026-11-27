# Agentes de IA na Prática
# Crie agentes autônomos em Python, do primeiro laço à produção
# Hélder Souza
# 2026
# © 2026 Hélder Souza. Todos os direitos reservados.
# Contato: helder.souza@mailfence.com

# GitHub: https://github.com/heldersouza-books/exemplos-livro-agente-ai/blob/main/capitulo-022/capitulo-022-exemplo-01.ps1
mkdir cap21_continuar
cd cap21_continuar
Copy-Item ..\cap20_projetos\*.py, ..\cap20_projetos\*.json, ..\cap20_projetos\requirements.txt, ..\cap20_projetos\.gitignore, ..\cap20_projetos\run_fileorg.bat, ..\cap20_projetos\agent-logtriage.*, ..\cap20_projetos\com.exemplo.agent.rag.plist .
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt