# Agentes de IA na Prática
# Crie agentes autônomos em Python, do primeiro laço à produção
# Hélder Souza
# 2026
# © 2026 Hélder Souza. Todos os direitos reservados.
# Contato: helder.souza@mailfence.com

# GitHub: https://github.com/heldersouza-books/exemplos-livro-agente-ai/blob/main/capitulo-029/capitulo-029-exemplo-06.sh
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