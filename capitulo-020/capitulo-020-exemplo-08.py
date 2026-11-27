# Agentes de IA na Prática
# Crie agentes autônomos em Python, do primeiro laço à produção
# Hélder Souza
# 2026
# © 2026 Hélder Souza. Todos os direitos reservados.
# Contato: helder.souza@mailfence.com

# GitHub: https://github.com/heldersouza-books/exemplos-livro-agente-ai/blob/main/capitulo-020/capitulo-020-exemplo-08.py
        # Wall-clock limit (batch mode).
        if self.limits.max_seconds and (
            time.monotonic() - self.started_at >= self.limits.max_seconds
        ):
            raise LimitReached(f"wall-clock >= {self.limits.max_seconds}s")

        # Policy decision when there is no human (batch mode).
        decision = self._policy_for(name) if self.policy is not None else "ask"
        if decision == "deny":
            self._log(name, args, "denied", "policy=deny")
            return "ERROR: the policy denies this action."
        if decision == "dry_run":
            self._log(name, args, "dry_run", "policy=dry_run")
            return f"SIMULATED: {name} not executed (dry_run)."
        # 'allow' falls through to normal handling; 'ask' keeps the Cap. 16 behavior.