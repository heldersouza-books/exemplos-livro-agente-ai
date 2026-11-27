# GitHub: https://github.com/heldersouza-books/exemplos-livro-agente-ai/blob/main/capitulo-006/capitulo-006-exemplo-11.sh
cp ../cap01_toy_agent/toy_agent.py .
python3 -m venv .venv
source .venv/bin/activate
python -c "import sys; print(sys.prefix)"
python toy_agent.py