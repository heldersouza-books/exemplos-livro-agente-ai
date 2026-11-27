# GitHub: https://github.com/heldersouza-books/exemplos-livro-agente-ai/blob/main/capitulo-031/capitulo-031-exemplo-06.sh
# Criar e ativar
python3 -m venv .venv
source .venv/bin/activate  # Linux/macOS
.\.venv\Scripts\Activate.ps1  # Windows

# Listar pacotes
pip list

# Atualizar todos
pip install --upgrade pip
pip install -U \$(pip list --outdated | grep -v '^\[ing\]' | cut -d' ' -f1)

# Remover pacote
pip uninstall nome-do-pacote