# Agentes de IA na Prática
# Crie agentes autônomos em Python, do primeiro laço à produção
# Hélder Souza
# 2026
# © 2026 Hélder Souza. Todos os direitos reservados.
# Contato: helder.souza@mailfence.com

# GitHub: https://github.com/heldersouza-books/exemplos-livro-agente-ai/blob/main/capitulo-020/capitulo-020-exemplo-10.py
    parser.add_argument("--batch", action="store_true",
                        help="modo não interativo; exige --policy")
    parser.add_argument("--policy", type=Path, default=None,
                        help="arquivo JSON com a política (allow/deny/dry_run)")
    parser.add_argument("--max-seconds", type=int,
                        default=int(os.environ.get("AGENT_MAX_SECONDS", "0")),
                        help="limite de tempo total (0 desliga)")