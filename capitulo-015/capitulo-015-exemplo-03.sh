# Agentes de IA na Prática
# Crie agentes autônomos em Python, do primeiro laço à produção
# Hélder Souza
# 2026
# © 2026 Hélder Souza. Todos os direitos reservados.
# Contato: helder.souza@mailfence.com

# GitHub: https://github.com/heldersouza-books/exemplos-livro-agente-ai/blob/main/capitulo-015/capitulo-015-exemplo-03.sh
mkdir cap14_memoria_rag
cp cap13_tool_calling/{tools.py,agent.py,make_workspace.py,test_tool_calling.py,.gitignore} cap14_memoria_rag/
cd cap14_memoria_rag
python3 -m venv .venv
source .venv/bin/activate