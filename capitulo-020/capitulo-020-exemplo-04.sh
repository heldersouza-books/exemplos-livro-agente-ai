# GitHub: https://github.com/heldersouza-books/exemplos-livro-agente-ai/blob/main/capitulo-020/capitulo-020-exemplo-04.sh
mkdir cap19_implantacao
cd cap19_implantacao
cp ../cap18_observabilidade/{common.py,guards.py,fw_agent.py,make_workspace.py,trace.py,costs.py,prices.json,test_guards.py,test_hardening.py,test_budget.py,test_trace.py,test_costs.py,requirements.txt,.gitignore} .
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt
python make_workspace.py