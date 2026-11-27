# GitHub: https://github.com/heldersouza-books/exemplos-livro-agente-ai/blob/main/capitulo-019/capitulo-019-exemplo-09.py
    t0 = time.perf_counter()
    response = client.chat.completions.create(...)
    elapsed_ms = int((time.perf_counter() - t0) * 1000)
    usage = getattr(response, "usage", None)
    prompt_tokens = getattr(usage, "prompt_tokens", None) if usage else None
    completion_tokens = getattr(usage, "completion_tokens", None) if usage else None
    guard.steps += 1
    guard.record_llm(prompt_tokens, completion_tokens, elapsed_ms)