# GitHub: https://github.com/heldersouza-books/exemplos-livro-agente-ai/blob/main/capitulo-029/capitulo-029-exemplo-03.sh
# 1. Atualizar pacotes
sudo apt update && sudo apt upgrade -y

# 2. Instalar ferramentas essenciais
sudo apt install -y git python3 python3-venv python3-pip curl

# 3. Instalar Node.js LTS (opcional)
curl -fsSL https://deb.nodesource.com/setup_20.x | sudo -E bash -
sudo apt install -y nodejs

# 4. Verificar versões
python3 --version
git --version
node --version
npm --version