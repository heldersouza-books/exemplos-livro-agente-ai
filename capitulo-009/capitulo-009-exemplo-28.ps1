# GitHub: https://github.com/heldersouza-books/exemplos-livro-agente-ai/blob/main/capitulo-009/capitulo-009-exemplo-28.ps1
docker run --rm `
  --network none `
  --read-only `
  --cap-drop ALL `
  -e PYTHONDONTWRITEBYTECODE=1 `
  -v "${PWD}:/work:ro" `
  -w /work `
  python:3.12-slim python -m unittest -v