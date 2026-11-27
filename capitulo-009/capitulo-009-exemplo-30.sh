# Agentes de IA na Prática
# Crie agentes autônomos em Python, do primeiro laço à produção
# Hélder Souza
# 2026
# © 2026 Hélder Souza. Todos os direitos reservados.
# Contato: helder.souza@mailfence.com

# GitHub: https://github.com/heldersouza-books/exemplos-livro-agente-ai/blob/main/capitulo-009/capitulo-009-exemplo-30.sh
docker run --rm \
  --network none \
  --read-only \
  --cap-drop ALL \
  -e PYTHONDONTWRITEBYTECODE=1 \
  --user "$(id -u):$(id -g)" \
  -v "$PWD":/work:ro \
  -w /work \
  python:3.12-slim python -m unittest -v