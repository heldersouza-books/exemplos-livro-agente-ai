# 1. Verificar versões
python3 --version
git --version
ollama --version 2>/dev/null || echo "Ollama não instalado"

# 2. Verificar terminal interativo
echo $TERM

# 3. Verificar permissões no Linux/macOS
ls -la ~/.bashrc ~/.zshrc 2>/dev/null

# 4. Verificar Ollama no loopback
curl -s http://localhost:11434/api/tags