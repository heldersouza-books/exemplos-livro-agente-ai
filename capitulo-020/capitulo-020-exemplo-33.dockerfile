# Agentes de IA na Prática
# Crie agentes autônomos em Python, do primeiro laço à produção
# Hélder Souza
# 2026
# © 2026 Hélder Souza. Todos os direitos reservados.
# Contato: helder.souza@mailfence.com

# GitHub: https://github.com/heldersouza-books/exemplos-livro-agente-ai/blob/main/capitulo-020/capitulo-020-exemplo-33.dockerfile
FROM python:3.11-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
RUN useradd -u 10001 -m runner && chown -R runner:runner /app
USER runner
ENV AGENT_WORKSPACE=/app/workspace
ENTRYPOINT ["python", "daily_report.py", "--policy", "policy_report.json", \
            "--env-file", "/run/secrets/agent.env", "--log-dir", "/app/logs", \
            "--max-seconds", "300"]