# Agentes de IA na Prática
# Crie agentes autônomos em Python, do primeiro laço à produção
# Hélder Souza
# 2026
# © 2026 Hélder Souza. Todos os direitos reservados.
# Contato: helder.souza@mailfence.com

# GitHub: https://github.com/heldersouza-books/exemplos-livro-agente-ai/blob/main/capitulo-019/capitulo-019-exemplo-02.sh
mkdir cap18_observabilidade
cd cap18_observabilidade
cp ../cap17_seguranca/{common.py,guards.py,fw_agent.py,make_workspace.py,test_guards.py,test_hardening.py,requirements.txt,.gitignore} .
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt
python make_workspace.py