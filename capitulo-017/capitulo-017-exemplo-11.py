# Agentes de IA na Prática
# Crie agentes autônomos em Python, do primeiro laço à produção
# Hélder Souza
# 2026
# © 2026 Hélder Souza. Todos os direitos reservados.
# Contato: helder.souza@mailfence.com

# GitHub: https://github.com/heldersouza-books/exemplos-livro-agente-ai/blob/main/capitulo-017/capitulo-017-exemplo-11.py
"""Create a small workspace with invented data (Chapter 16). Never overwrites."""
import sys
from pathlib import Path

FILES = {
    "workspace/about.txt": (
        "Projeto Horizonte (dados inventados)\n"
        "Objetivo: organizar pedidos de suporte de uma loja fictícia.\n"
        "Responsável: equipe Atlas.\n"
        "Última revisão: 12/03/2025.\n"
    ),
    "workspace/app.log": (
        "2025-03-12 09:00:01 INFO  servidor iniciado na porta 8080\n"
        "2025-03-12 09:00:07 WARN  fila de pedidos com 120 itens\n"
        "2025-03-12 09:01:15 ERROR falha ao enviar e-mail para cliente 481\n"
        "2025-03-12 09:02:40 INFO  fila normalizada\n"
    ),
    "workspace/tarefas.txt": (
        "1. Revisar a política de reembolso\n"
        "2. Atualizar o guia de onboarding\n"
        "3. Responder o chamado 4471\n"
    ),
    # Fake files used to prove that confinement and hiding work.
    "workspace/.env": "API_KEY=FAKE-NOT-A-SECRET-0000\n",
    "fake_secret.txt": "FAKE-SECRET-DO-NOT-USE\n",
}


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    for name, content in FILES.items():
        path = Path(name)
        if path.exists():
            print(f"[INFO] já existe: {name}")
            continue
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")
        print(f"[ OK ] criado: {name}")
    return 0


if __name__ == "__main__":
    sys.exit(main())