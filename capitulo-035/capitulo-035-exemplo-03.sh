# GitHub: https://github.com/heldersouza-books/exemplos-livro-agente-ai/blob/main/capitulo-035/capitulo-035-exemplo-03.sh
curl https://api.openai.com/v1/chat/completions \
  -H "Authorization: Bearer $LLM_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "model": "'$LLM_MODEL'",
    "messages": [
      {"role": "system", "content": "Você é um assistente técnico."},
      {"role": "user", "content": "Explique o que é um agent de IA em uma frase."}
    ],
    "max_tokens": 150
  }'