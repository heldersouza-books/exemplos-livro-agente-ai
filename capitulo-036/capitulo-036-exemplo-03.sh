# GitHub: https://github.com/heldersouza-books/exemplos-livro-agente-ai/blob/main/capitulo-036/capitulo-036-exemplo-03.sh
curl https://generativelanguage.googleapis.com/v1beta/models/${GEMINI_MODEL}:generateContent \
  -H "Content-Type: application/json" \
  -H "x-goog-api-key: $GEMINI_API_KEY" \
  -d '{
    "contents": [
      {"role": "user", "parts": [{"text": "Explique em uma frase o que é um agent de IA."}]}
    ]
  }'