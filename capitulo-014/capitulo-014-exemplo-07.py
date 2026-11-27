# Agentes de IA na Prática
# Crie agentes autônomos em Python, do primeiro laço à produção
# Hélder Souza
# 2026
# © 2026 Hélder Souza. Todos os direitos reservados.
# Contato: helder.souza@mailfence.com

# GitHub: https://github.com/heldersouza-books/exemplos-livro-agente-ai/blob/main/capitulo-014/capitulo-014-exemplo-07.py
"""Create the invented demo data used in Chapter 13 (safe to delete)."""
import sys
from pathlib import Path

FILES = {
    "workspace/about.txt": (
        "Projeto Aurora\n"
        "Ferramenta fictícia de inventário de equipamentos.\n"
        "Responsável: equipe Exemplo.\n"
        "Versão: 0.3\n"
    ),
    "workspace/app.log": (
        "2025-03-10 09:00:01 INFO  servico iniciado\n"
        "2025-03-10 09:00:05 INFO  leitura de 120 itens\n"
        "2025-03-10 09:01:12 ERROR falha ao gravar item 57\n"
        "2025-03-10 09:01:13 WARN  nova tentativa 1 de 3\n"
        "2025-03-10 09:01:20 INFO  item 57 gravado\n"
        "2025-03-10 09:05:44 ERROR tempo esgotado ao consultar fornecedor\n"
        "2025-03-10 09:06:00 INFO  servico encerrado\n"
    ),
    "workspace/tarefas.txt": (
        "- Revisar o inventário de equipamentos (prazo: 15/03/2025)\n"
        "- Atualizar a versão do Projeto Aurora para 0.4\n"
        "- Corrigir o erro ao gravar o item 57 (ver app.log)\n"
    ),
    # Fake files used only to prove that the blocks work.
    "workspace/.env": "API_KEY_FALSA=nao-e-um-segredo-real\n",
    "fake_secret.txt": "CHAVE_FALSA=nao-e-um-segredo-real\n",
}


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    for name, text in FILES.items():
        path = Path(name)
        if path.exists():
            print(f"[INFO] já existe, mantido: {name}")
            continue
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
        print(f"[ OK ] criado: {name}")
    return 0


if __name__ == "__main__":
    sys.exit(main())