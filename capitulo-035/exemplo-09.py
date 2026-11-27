response = client.chat.completions.create(
    model=os.environ.get("LLM_MODEL", "gpt-4o-mini"),
    messages=[
        {"role": "system", "content": "Você é um assistente técnico."},
        {"role": "user", "content": "O que é um agent de IA?"}
    ],
    max_tokens=500,
    temperature=0.7
)

usage = response.usage
print(f"Entrada: {usage.prompt_tokens} tokens")
print(f"Saída: {usage.completion_tokens} tokens")
print(f"Total: {usage.total_tokens} tokens")