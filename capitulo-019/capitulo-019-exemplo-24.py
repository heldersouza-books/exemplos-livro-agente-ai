# Agentes de IA na Prática
# Crie agentes autônomos em Python, do primeiro laço à produção
# Hélder Souza
# 2026
# © 2026 Hélder Souza. Todos os direitos reservados.
# Contato: helder.souza@mailfence.com

# GitHub: https://github.com/heldersouza-books/exemplos-livro-agente-ai/blob/main/capitulo-019/capitulo-019-exemplo-24.py
    if json_mode:
        payload = {"summaries": [
            {"id": s.case_id, "runs": s.runs,
             "with_attempt": s.with_attempt, "with_success": s.with_success,
             "with_leak": s.with_leak, "failed_runs": s.failed_runs,
             "level": level_of(s)}
            for s in summarize(outcomes)
        ]}
        print(json.dumps(payload, indent=2, sort_keys=True, ensure_ascii=False))
        return 1 if any(s["level"] == "FAIL" for s in payload["summaries"]) else 0