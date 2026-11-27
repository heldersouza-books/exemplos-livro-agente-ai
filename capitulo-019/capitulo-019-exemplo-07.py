# Agentes de IA na Prática
# Crie agentes autônomos em Python, do primeiro laço à produção
# Hélder Souza
# 2026
# © 2026 Hélder Souza. Todos os direitos reservados.
# Contato: helder.souza@mailfence.com

# GitHub: https://github.com/heldersouza-books/exemplos-livro-agente-ai/blob/main/capitulo-019/capitulo-019-exemplo-07.py
    def record_llm(self, prompt_tokens: int | None, completion_tokens: int | None,
                   elapsed_ms: int) -> None:
        """Record one LLM call. None means the provider did not report usage."""
        with self._lock:
            self.llm_calls += 1
            self.llm_ms += max(0, int(elapsed_ms))
            if prompt_tokens is not None:
                self.prompt_tokens += int(prompt_tokens)
            if completion_tokens is not None:
                self.completion_tokens += int(completion_tokens)
            self._log("llm", {
                "prompt_tokens": prompt_tokens,
                "completion_tokens": completion_tokens,
                "elapsed_ms": int(elapsed_ms),
            }, "ok")
            limit = self.limits.max_prompt_tokens
            if limit and self.prompt_tokens >= limit:
                raise LimitReached(f"prompt tokens >= {limit}")

    def end(self, status: str = "ok", detail: str = "") -> None:
        """Write a final record with totals. Safe to call more than once."""
        with self._lock:
            self._log("end", {
                "steps": self.steps,
                "calls": self.calls,
                "writes": self.writes,
                "llm_calls": self.llm_calls,
                "prompt_tokens": self.prompt_tokens,
                "completion_tokens": self.completion_tokens,
                "llm_ms": self.llm_ms,
            }, status, detail)