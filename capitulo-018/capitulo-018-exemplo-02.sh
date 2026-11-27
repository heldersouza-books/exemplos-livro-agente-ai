# GitHub: https://github.com/heldersouza-books/exemplos-livro-agente-ai/blob/main/capitulo-018/capitulo-018-exemplo-02.sh
mkdir cap17_seguranca
cd cap17_seguranca
cp ../cap16_frameworks/{common.py,guards.py,fw_agent.py,make_workspace.py,test_guards.py,requirements.txt,.gitignore} .
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip