# GitHub: https://github.com/heldersouza-books/exemplos-livro-agente-ai/blob/main/capitulo-020/capitulo-020-exemplo-02.ps1
mkdir cap19_implantacao
cd cap19_implantacao
Copy-Item ..\cap18_observabilidade\common.py, ..\cap18_observabilidade\guards.py, ..\cap18_observabilidade\fw_agent.py, ..\cap18_observabilidade\make_workspace.py, ..\cap18_observabilidade\trace.py, ..\cap18_observabilidade\costs.py, ..\cap18_observabilidade\prices.json, ..\cap18_observabilidade\test_guards.py, ..\cap18_observabilidade\test_hardening.py, ..\cap18_observabilidade\test_budget.py, ..\cap18_observabilidade\test_trace.py, ..\cap18_observabilidade\test_costs.py, ..\cap18_observabilidade\requirements.txt, ..\cap18_observabilidade\.gitignore .
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
python make_workspace.py