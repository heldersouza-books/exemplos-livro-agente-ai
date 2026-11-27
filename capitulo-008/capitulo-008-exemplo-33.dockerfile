# Agentes de IA na Prática
# Crie agentes autônomos em Python, do primeiro laço à produção
# Hélder Souza
# 2026
# © 2026 Hélder Souza. Todos os direitos reservados.
# Contato: helder.souza@mailfence.com

# GitHub: https://github.com/heldersouza-books/exemplos-livro-agente-ai/blob/main/capitulo-008/capitulo-008-exemplo-33.dockerfile
# Dockerfile - minimal image for the book's agents (Python 3.12)
FROM python:3.12-slim

# No .pyc files (works with --read-only) and unbuffered logs
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1

# Run as an unprivileged user, never as root
RUN useradd --create-home --uid 10001 agent
WORKDIR /app

# Dependencies first, so Docker can cache this layer
COPY requirements.txt .
RUN python -m pip install --no-cache-dir -r requirements.txt

# Application code only (.dockerignore keeps .env and .venv out)
COPY agentlab ./agentlab
COPY scripts ./scripts

USER agent
CMD ["python", "-m", "agentlab.config"]