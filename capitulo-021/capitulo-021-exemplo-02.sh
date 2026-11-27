# Agentes de IA na Prática
# Crie agentes autônomos em Python, do primeiro laço à produção
# Hélder Souza
# 2026
# © 2026 Hélder Souza. Todos os direitos reservados.
# Contato: helder.souza@mailfence.com

# GitHub: https://github.com/heldersouza-books/exemplos-livro-agente-ai/blob/main/capitulo-021/capitulo-021-exemplo-02.sh
mkdir cap20_projetos
cd cap20_projetos
cp ../cap19_implantacao/{common.py,guards.py,fw_agent.py,trace.py,costs.py,prices.json,eval.py,daily_report.py,rotate_logs.py,check_last_run.py,requirements.txt,.gitignore} .
cp ../cap19_implantacao/{test_guards.py,test_hardening.py,test_budget.py,test_trace.py,test_costs.py,test_rotate_logs.py} .
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt