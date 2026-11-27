# GitHub: https://github.com/heldersouza-books/exemplos-livro-agente-ai/blob/main/capitulo-029/capitulo-029-exemplo-02.ps1
# 1. Instalar Git
winget install --id Git.Git -e

# 2. Instalar Python 3.12
winget install --id Python.Python.3.12 -e

# 3. Instalar Node.js LTS (se o agent exigir)
winget install --id OpenJS.NodeJS.LTS -e

# 4. Verificar versões
python --version
git --version