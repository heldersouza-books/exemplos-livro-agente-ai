# 1. Instalar Homebrew (se não tiver)
/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"

# 2. Instalar ferramentas essenciais
brew install git python node

# 3. Instalar Ollama
brew install --cask ollama

# 4. Verificar versões
python3 --version
git --version
node --version
ollama --version