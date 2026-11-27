# Agentes de IA na Prática
# Crie agentes autônomos em Python, do primeiro laço à produção
# Hélder Souza
# 2026
# © 2026 Hélder Souza. Todos os direitos reservados.
# Contato: helder.souza@mailfence.com

# GitHub: https://github.com/heldersouza-books/exemplos-livro-agente-ai/blob/main/capitulo-018/capitulo-018-exemplo-01.ps1
mkdir cap17_seguranca
cd cap17_seguranca
Copy-Item ..\cap16_frameworks\common.py, ..\cap16_frameworks\guards.py, ..\cap16_frameworks\fw_agent.py, ..\cap16_frameworks\make_workspace.py, ..\cap16_frameworks\test_guards.py, ..\cap16_frameworks\requirements.txt, ..\cap16_frameworks\.gitignore .
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip