mkdir cap14_memoria_rag
cp cap13_tool_calling/{tools.py,agent.py,make_workspace.py,test_tool_calling.py,.gitignore} cap14_memoria_rag/
cd cap14_memoria_rag
python3 -m venv .venv
source .venv/bin/activate