# GitHub: https://github.com/heldersouza-books/exemplos-livro-agente-ai/blob/main/capitulo-006/capitulo-006-exemplo-13.sh
docker run --rm \
  --network none \
  --read-only \
  --cap-drop ALL \
  --security-opt no-new-privileges \
  --user "$(id -u):$(id -g)" \
  -v "$PWD":/work:ro \
  -w /work \
  python:3.12-slim python toy_agent.py