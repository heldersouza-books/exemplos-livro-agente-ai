# Ver versão
echo "Versão: ollama --version"

# Listar modelos
echo "Modelos:" && ollama list

# Baixar modelo
echo "Baixando llama3.2:3b..." && ollama pull llama3.2:3b

# Rodar modelo
echo "Conversando com o modelo..." && ollama run llama3.2:3b "Explique agentes de IA"