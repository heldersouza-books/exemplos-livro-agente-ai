# GitHub: https://github.com/heldersouza-books/exemplos-livro-agente-ai/blob/main/capitulo-008/capitulo-008-exemplo-35.ps1
docker build -t agent-lab:dev .
docker run --rm `
  --network none `
  --read-only `
  --cap-drop ALL `
    --security-opt no-new-privileges `
  --env-file .env `
  agent-lab:dev