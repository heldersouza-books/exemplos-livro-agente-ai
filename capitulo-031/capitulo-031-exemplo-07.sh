# Agentes de IA na Prática
# Crie agentes autônomos em Python, do primeiro laço à produção
# Hélder Souza
# 2026
# © 2026 Hélder Souza. Todos os direitos reservados.
# Contato: helder.souza@mailfence.com

# GitHub: https://github.com/heldersouza-books/exemplos-livro-agente-ai/blob/main/capitulo-031/capitulo-031-exemplo-07.sh
# Build da imagem
docker build -t meu-agente .

# Rodar o container
docker run -d --name meu-agente \
  -v ./meu-projeto:/app \
  -p 8000:8000 meu-agente

# Ver logs
docker logs meu-agente

# Parar o container
docker stop meu-agente

# Remover container
docker rm meu-agente

# Entrar no container
docker exec -it meu-agente bash