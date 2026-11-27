# GitHub: https://github.com/heldersouza-books/exemplos-livro-agente-ai/blob/main/capitulo-022/capitulo-022-exemplo-03.sh
mkdir cap21_continuar
cd cap21_continuar
cp ../cap20_projetos/*.py ../cap20_projetos/*.json ../cap20_projetos/requirements.txt ../cap20_projetos/.gitignore ../cap20_projetos/run_fileorg.bat ../cap20_projetos/agent-logtriage.* ../cap20_projetos/com.exemplo.agent.rag.plist .
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt