# Agentes de IA na Prática
# Crie agentes autônomos em Python, do primeiro laço à produção
# Hélder Souza
# 2026
# © 2026 Hélder Souza. Todos os direitos reservados.
# Contato: helder.souza@mailfence.com

# GitHub: https://github.com/heldersouza-books/exemplos-livro-agente-ai/blob/main/capitulo-019/capitulo-019-exemplo-01.ps1
mkdir cap18_observabilidade
cd cap18_observabilidade
Copy-Item ..\cap17_seguranca\common.py, ..\cap17_seguranca\guards.py, ..\cap17_seguranca\fw_agent.py, ..\cap17_seguranca\make_workspace.py, ..\cap17_seguranca\test_guards.py, ..\cap17_seguranca\test_hardening.py, ..\cap17_seguranca\requirements.txt, ..\cap17_seguranca\.gitignore .
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
python make_workspace.py