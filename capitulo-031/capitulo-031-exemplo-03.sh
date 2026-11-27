# GitHub: https://github.com/heldersouza-books/exemplos-livro-agente-ai/blob/main/capitulo-031/capitulo-031-exemplo-03.sh
# Servidor responde?
curl http://localhost:11434/api/tags

# Listar modelos
ollama list

# Baixar modelo
ollama pull llama3.2:3b

# Testar
ollama run llama3.2:3b