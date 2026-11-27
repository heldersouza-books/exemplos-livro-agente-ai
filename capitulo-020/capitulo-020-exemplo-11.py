# Agentes de IA na Prática
# Crie agentes autônomos em Python, do primeiro laço à produção
# Hélder Souza
# 2026
# © 2026 Hélder Souza. Todos os direitos reservados.
# Contato: helder.souza@mailfence.com

# GitHub: https://github.com/heldersouza-books/exemplos-livro-agente-ai/blob/main/capitulo-020/capitulo-020-exemplo-11.py
    if args.batch and args.policy is None:
        print("ERRO: --batch exige --policy. Veja o Cap. 19.", file=sys.stderr)
        sys.exit(2)

    policy = None
    if args.policy is not None:
        try:
            policy = json.loads(args.policy.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as exc:
            print(f"ERRO ao ler --policy: {exc}", file=sys.stderr)
            sys.exit(2)