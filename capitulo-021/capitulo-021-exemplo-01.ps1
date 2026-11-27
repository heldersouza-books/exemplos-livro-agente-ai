# Agentes de IA na Prática
# Crie agentes autônomos em Python, do primeiro laço à produção
# Hélder Souza
# 2026
# © 2026 Hélder Souza. Todos os direitos reservados.
# Contato: helder.souza@mailfence.com

# GitHub: https://github.com/heldersouza-books/exemplos-livro-agente-ai/blob/main/capitulo-021/capitulo-021-exemplo-01.ps1
mkdir cap20_projetos
cd cap20_projetos
Copy-Item ..\cap19_implantacao\common.py, ..\cap19_implantacao\guards.py, ..\cap19_implantacao\fw_agent.py, ..\cap19_implantacao\trace.py, ..\cap19_implantacao\costs.py, ..\cap19_implantacao\prices.json, ..\cap19_implantacao\eval.py, ..\cap19_implantacao\daily_report.py, ..\cap19_implantacao\rotate_logs.py, ..\cap19_implantacao\check_last_run.py, ..\cap19_implantacao\requirements.txt, ..\cap19_implantacao\.gitignore .
Copy-Item ..\cap19_implantacao\test_guards.py, ..\cap19_implantacao\test_hardening.py, ..\cap19_implantacao\test_budget.py, ..\cap19_implantacao\test_trace.py, ..\cap19_implantacao\test_costs.py, ..\cap19_implantacao\test_rotate_logs.py .
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt