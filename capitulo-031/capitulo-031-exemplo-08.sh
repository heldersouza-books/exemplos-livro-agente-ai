# Agentes de IA na Prática
# Crie agentes autônomos em Python, do primeiro laço à produção
# Hélder Souza
# 2026
# © 2026 Hélder Souza. Todos os direitos reservados.
# Contato: helder.souza@mailfence.com

# GitHub: https://github.com/heldersouza-books/exemplos-livro-agente-ai/blob/main/capitulo-031/capitulo-031-exemplo-08.sh
# Ver versão
echo "Versão: ollama --version"

# Listar modelos
echo "Modelos:" && ollama list

# Baixar modelo
echo "Baixando llama3.2:3b..." && ollama pull llama3.2:3b

# Rodar modelo
echo "Conversando com o modelo..." && ollama run llama3.2:3b "Explique agentes de IA"